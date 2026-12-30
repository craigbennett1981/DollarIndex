"""A visitor's own dates, worked out by dollarindex/dates.js. Pass marks: "Are the figures for a visitor's own dates right?" in the spec.

The script runs in Node, which GitHub's runners have. Python works the same figures out from the full-precision rates.
"""
import json
import os
import random
import re
import shutil
import subprocess
import tempfile
import unittest
from math import exp, fsum

from dollarindex import __main__ as cli
from dollarindex import calc, economies, groups, page
from tests.test_currencies import wrong

NODE = shutil.which("node")
PAIRS, SEED = 300, 20261228
RUN = """
const fs=require("fs"),[,,script,given]=process.argv,{X,files,ask}=JSON.parse(fs.readFileSync(given));
const own=new Function(fs.readFileSync(script.replace("dates.js","date-rules.js"),"utf8")+fs.readFileSync(script,"utf8")+"\\nreturn ownDates")()(X,files);
const trim=o=>{for(const k of["line","index","dates","at"])delete o[k];return o};
const answers=ask.map(q=>q.find?own.find(...q.find):(P=>({...(q.short?trim({...P}):P),each:Object.fromEntries((q.each||Object.keys(X.currencies)).map(c=>[c,(q.short?trim:x=>x)(own.currency(c,P))]))}))(own.period(...q.days)));
fs.writeFileSync(given,JSON.stringify(answers));
"""


def answers(files, ask, content=None):
    """What the script says for each question: {"days": [a, b]} by position, or {"find": [from, to]} by date."""
    with tempfile.TemporaryDirectory() as folder:
        given, run = os.path.join(folder, "given.json"), os.path.join(folder, "run.cjs")
        with open(given, "w", encoding="utf-8") as file:
            json.dump({"X": content or page.data(files), "ask": ask, "files": {n: files[f"data/{n}.csv"] for n in page.OWN_DATES}}, file)
        with open(run, "w", encoding="utf-8") as file:
            file.write(RUN)
        done = subprocess.run([NODE, run, os.path.join(cli.ROOT, "dollarindex", "dates.js"), given], capture_output=True, text=True)
        if done.returncode:
            raise AssertionError(done.stderr)
        with open(given, encoding="utf-8") as file:
            return json.load(file)


def compared(files):
    """{check: worst gap}, and the % of pairs whose breadth is within 1 point."""
    schedules = cli.load_schedules()
    schedule, rates = schedules["dollar"], cli.before(cli.load_rates(schedules), cli.BASE_DATE)
    contributions, last = calc.daily_contributions(rates, schedule), len(rates.dates) - 1
    stored = groups.by_review(cli.table(cli.path("inputs", "groups.csv")))
    kinds = groups.daily(rates, schedule, stored)
    parts = groups.daily(rates, schedule, economies.by_review(schedule), economies.PARTS)
    draw = random.Random(SEED)
    pairs = [sorted(draw.sample(range(last + 1), 2)) for _ in range(PAIRS)] + [[s, last] for s in calc.period_starts(rates.dates).values()]
    worst, close = dict.fromkeys(("changes", "contributions", "total", "currencies", "breadth"), 0.0), 0
    note = lambda check, gap: worst.__setitem__(check, max(worst[check], abs(gap)))
    for (a, b), got in zip(pairs, answers(files, [{"days": p, "short": True} for p in pairs])):
        added, change = calc.period_contributions(contributions[a:b], 0, b - a)
        note("changes", got["change"] - change)
        note("total", fsum(got["by"].values()) - got["change"])
        if set(got["by"]) != set(added):
            raise AssertionError(f"different currencies between {rates.dates[a]} and {rates.dates[b]}")
        for c, v in added.items():
            note("contributions", got["by"][c] - v)
        for shown, true in ((got["groups"], groups.period(kinds[:b], a)), (got["economies"], groups.period(parts[:b], a, economies.PARTS))):
            for g in shown:
                move, points = true.get(g["name"], (None, 0))
                note("contributions", g["points"] - points)
                if g["name"] != groups.NEITHER:
                    if (g["change"] is None) != (move is None):
                        raise AssertionError(f"{g['name']}: only one has a change")
                    note("changes", (g["change"] or 0) - (move or 0))
        breadth = calc.breadth(rates, schedule.on(rates.dates[b]), a, b)
        note("breadth", got["exact"] - breadth)
        close += abs(got["exact"] - breadth) <= 1
        for c, one in got["each"].items():
            values = rates.table[c]
            start = next((i for i in range(a, b) if values[i] is not None), None)
            if (start is None) != bool(one.get("none")):
                raise AssertionError(f"{c}: rate missing in only one, from {rates.dates[a]} to {rates.dates[b]}")
            if start is not None:
                note("currencies", 100 * ((1 + one["change"] / 100) / (values[b] / values[start]) - 1))
    return worst, 100 * close / len(pairs)


@unittest.skipUnless(NODE or os.environ.get("CI"), "needs Node")
class OwnDates(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.files = {**cli.outputs(), "data/revisions.csv": cli.to_csv(cli.REVISIONS, [])}
        cls.content = page.data(cls.files)
        cls.dates = [r["date"] for r in page.rows(cls.files["data/series.csv"])]

    def ask(self, *questions):
        return answers(self.files, questions, self.content)

    def days(self, start, end=None):
        return {"days": [self.dates.index(start), self.dates.index(end) if end else len(self.dates) - 1]}

    def test_any_two_dates_match_python(self):
        worst, close = compared(self.files)
        for check in ("changes", "contributions", "total", "currencies"):
            self.assertLessEqual(worst[check], 0.01, worst)
        self.assertGreaterEqual(close, 99, worst)

    def close(self, got, wanted, where):
        """Equal, allowing 0.01 on every number. Only the keys and places of `wanted` are looked at."""
        if isinstance(wanted, dict):
            for k, v in wanted.items():
                self.close(got[k], v, f"{where} {k}")
        elif isinstance(wanted, list):
            self.assertEqual(len(got), len(wanted), where)
            for i, v in enumerate(wanted):
                self.close(got[i], v, f"{where} {i}")
        elif isinstance(wanted, float) or (isinstance(wanted, int) and not isinstance(wanted, bool)):
            self.assertAlmostEqual(got, wanted, delta=0.0101, msg=where)
        else:
            self.assertEqual(got, wanted, where)

    def test_the_dates_of_a_set_period_give_what_it_shows(self):
        starts, last = calc.period_starts(self.dates), len(self.dates) - 1
        found = self.ask(*({"days": [starts[p], last]} for p in page.PERIODS))
        for period, got in zip(page.PERIODS, found):
            shown = self.content["periods"][period]
            self.close(got, {k: shown[k] for k in ("below", "from", "change", "breadth", "regrouped", "unrated", "bars", "moments", "economies")}, period)
            for g, wanted in zip(got["groups"], shown["groups"]):  # the page shows no change for "neither"
                self.close(g, {k: v for k, v in wanted.items() if k != "change" or g["name"] != groups.NEITHER}, period)
            self.close(got["line"], shown["line"], period)
            for code, one in self.content["currencies"].items():
                part = one["periods"][period]
                if page.day(got["each"][code]["dates"][0]) != part["from"]:  # "All" is drawn every four weeks, so it misses the dong's first days
                    self.assertEqual((period, code), ("All", "VND"))
                    continue
                # A currency's line is rounded to 0.1 on long periods.
                self.assertAlmostEqual(got["each"][code]["line"][-1], part["line"][-1], delta=0.0551 if period in page.WEEKLY else 0.0101)
                words = [re.fullmatch(r"(.*), and its move (?:(added|took) ([\d.]+) percentage points|made almost no difference to it).*", t)
                         for t in (got["each"][code]["below"], part["below"])]
                size = [float(w[3] or 0) * (-1 if w[2] == "took" else 1) for w in words]
                self.assertAlmostEqual(*size, delta=0.0101, msg=f"{period} {code}")  # a figure near 0.005 can round either way
                self.assertEqual(words[0][1], words[1][1])

    def test_the_comparisons_with_the_fed_give_what_a_set_period_shows(self):
        place = {page.day(d): i for i, d in enumerate(self.dates)}
        for name in ("compare", "beside"):
            wanted = [p[name] for p in self.content["periods"].values()]
            found = self.ask(*({"days": [place[w["from"]], place[w["to"]]]} for w in wanted))
            for got, shown in zip(found, wanted):
                self.close(got[name], shown, name)
                self.assertFalse(got[name]["short"])

    def test_dates_after_the_feds_latest_have_no_comparison(self):
        fed = max(r["date"] for r in page.rows(self.files["data/series.csv"]) if r["fed_broad"])
        i = self.dates.index(fed)
        if i < len(self.dates) - 1:
            got, longer = self.ask({"days": [i, len(self.dates) - 1]}, {"days": [i - 9, len(self.dates) - 1]})
            self.assertEqual((got["compare"], got["beside"], longer["compare"]["short"]), (None, None, True))

    def test_a_us_holiday_is_not_called_the_feds_latest_date(self):
        got = self.ask(self.days("2024-11-05", "2025-01-20"))[0]  # Martin Luther King Day
        self.assertEqual((got["holiday"], got["compare"]["to"], got["compare"]["short"], got["compare"]["gap"]), (True, "17 Jan 2025", False, True))

    def test_which_days_are_used(self):
        last = self.dates[-1]
        got = self.ask(*({"find": pair} for pair in (
            ("2024-11-05", "2025-01-20"), ("2024-11-09", "2025-01-19"), ("2025-01-20", "2024-11-05"), ("2024-11-05", "2024-11-05"),
            ("2024-11-09", "2024-11-10"), ("2011-01-30", last), ("2024-11-05", "2099-01-01"), ("", last), ("2024-13-45", last))))
        self.assertEqual((got[0]["from"], got[0]["to"], got[0]["note"]), ("2024-11-05", "2025-01-20", ""))
        self.assertEqual((got[1]["from"], got[1]["to"]), ("2024-11-08", "2025-01-17"))
        self.assertEqual(got[1]["note"], "There are no rates for 9 Nov 2024, so we used 8 Nov 2024. There are no rates for 19 Jan 2025, so we used 17 Jan 2025.")
        for answer, words in zip(got[2:], ("must be before", "must be before", "no new rates between", "starts on 31 Jan 2011",
                                           "latest figures are for", "Pick both", "Pick both")):
            self.assertIn(words, answer["wrong"])

    def test_words_for_dates_that_end_in_the_past(self):
        rise, still, since = self.ask(self.days("2021-06-01", "2022-09-27"), self.days("2011-01-31", "2012-01-31"), self.days("2021-06-01"))
        self.assertEqual(rise["head"], f"The dollar rose {rise['change']:.1f}% from 1 Jun 2021 to 27 Sep 2022")
        self.assertRegex(rise["below"], r"^The move was <b>broad</b>: it rose against <b>\d+% of the basket</b>\.$")
        self.assertRegex(since["head"], r"^The dollar is up [\d.]+% since 1 Jun 2021$")
        self.assertRegex(rise["each"]["EUR"]["head"], r"^The dollar rose [\d.]+% against the euro from 1 Jun 2021 to 27 Sep 2022$")
        self.assertRegex(rise["each"]["EUR"]["below"], r"^The index rose less, [\d.]+%, because .* It was [\d.]+% of the index then, and its move added [\d.]+ percentage points\. That was the largest")
        self.assertTrue(rise["weekly"] is False and since["weekly"] is True)
        self.assertEqual([self.content["moments"][k]["date"] for k in rise["moments"]], ["2022-09-27"])

    def test_the_dong_before_and_around_its_first_rate_and_its_joining(self):
        none, rated, late, joined = (g["each"]["VND"] for g in self.ask(
            self.days("2019-01-31", "2020-01-31"), self.days("2021-02-01", "2021-06-01"), self.days("2020-06-01", "2022-06-01"), self.days("2021-06-01", "2022-06-01")))
        self.assertEqual((none["none"], none["head"]), (True, "We have no rate for the Vietnamese dong for these dates"))
        self.assertEqual(none["below"], "Our rate for it begins on 4 Jan 2021.")
        self.assertEqual(rated["below"].split("currencies. ")[-1], "The Vietnamese dong was not in the index then. It joined in September 2021.")
        self.assertIn("from 4 Jan 2021, when our rate for it begins, to 1 Jun 2022", late["head"])
        self.assertTrue(late["below"].startswith("Over the same dates, the index rose "), late["below"])
        self.assertIn("joined the index in September 2021, so only moves since then count here.", joined["below"])
        zloty = self.ask(self.days("2013-01-31", "2014-01-31"))[0]
        self.assertIn("ZAR", zloty["by"])  # a currency that has since left still counts

    def test_the_sentences_about_each_currency_are_true(self):
        draw, last = random.Random(SEED), len(self.dates) - 1
        pairs = [sorted(draw.sample(range(last + 1), 2)) for _ in range(40)]
        each, series = page.rows(self.files["data/currencies.csv"]), page.rows(self.files["data/series.csv"])
        weights = [r for r in page.rows(self.files["data/weights.csv"]) if r["series"] == "dollar"]
        place, change = {page.day(d): i for i, d in enumerate(self.dates)}, lambda x, y: 100 * (float(y) / float(x) - 1) if x else None
        for (a, b), got in zip(pairs, self.ask(*({"days": p} for p in pairs))):
            newest = max(r["effective"] for r in weights if r["effective"] <= self.dates[b])
            held = {r["currency"]: float(r["weight_percent"]) for r in weights if r["effective"] == newest}
            for code, one in got["each"].items():
                if one.get("none"):
                    continue
                start = place[page.day(one["dates"][0])]
                moves = {c: change(each[start][c], each[b][c]) for c in {*held, code}}
                with self.subTest(currency=code, dates=(self.dates[a], self.dates[b])):
                    self.assertEqual(wrong(one["head"], one["below"], code, moves, change(series[start]["dollar"], series[b]["dollar"]), held), [])

    def test_a_page_and_files_that_do_not_match_are_refused(self):
        with self.assertRaisesRegex(AssertionError, "do not match the page"):
            answers(self.files, [], {**self.content, "date": "2030-01-01"})

    def test_the_page_says_which_files_it_needs(self):
        version = self.content["files"]
        self.assertNotEqual(page.version_of({**self.files, "data/weights.csv": "x"}), version)
        html = page.build(self.files)
        self.assertIn('fetch(`data/${n}.csv?v=${X.files}`)', html)
        self.assertIn(f'id="d1" min="{self.dates[0]}" max="{self.dates[-1]}"', html)


if __name__ == "__main__":
    gaps, near = compared(cli.outputs())
    print({k: round(v, 5) for k, v in gaps.items()}, f"breadth within 1 point for {near:.1f}% of pairs")
