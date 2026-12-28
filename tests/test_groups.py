"""Currency groups: the rule on made-up data, and the stored table against the published inputs."""
import datetime
import random
import unittest
from math import exp, fsum, log

from dollarindex import __main__ as cli
from dollarindex import calc, fred, groups, headline


def report(year, published, **regimes):
    return [{"edition": str(year), "published": published, "currency": c, "regime": r} for c, r in regimes.items()]


class Rule(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rng, day = random.Random(3), datetime.date(2010, 1, 4)
        cls.dates, cls.vix, rates = [], {}, {c: [] for c in ("CAD", "JPY", "CHF", "CNY", "TWD")}
        fear, levels = 0.0, dict.fromkeys(rates, 0.0)
        while day < datetime.date(2022, 1, 1):
            if day.weekday() < 5:
                shock = rng.gauss(0, 0.05)
                fear += shock
                for c, link in (("CAD", 0.1), ("JPY", -0.1), ("CHF", 0), ("CNY", 0.1), ("TWD", 0.1)):
                    levels[c] += link * shock + rng.gauss(0, 0.004)
                    rates[c].append(exp(levels[c]))
                cls.dates.append(day.isoformat())
                cls.vix[day.isoformat()] = 20 * exp(fear)
            day += datetime.timedelta(days=1)
        cls.rates = calc.Rates(cls.dates, rates)
        cls.schedule = calc.Schedule([("2021-09-01", dict.fromkeys(rates, 0.2))])
        cls.regimes = report(2020, "2021-07-30", CAD="floating", JPY="free floating", CHF="floating", CNY="crawl-like")

    def assign(self, rates=None, vix=None, regimes=None):
        rows = groups.assign(self.schedule, rates or self.rates, vix or self.vix, regimes or self.regimes)
        return {c: g for _, c, g, _, _ in rows}, {c: t for _, c, _, t, _ in rows}

    def test_each_group(self):
        found, t = self.assign()
        self.assertEqual({c: found[c] for c in ("CAD", "JPY", "CNY", "TWD")},
                         {"CAD": groups.RISK, "JPY": groups.HAVEN, "CNY": groups.MANAGED, "TWD": groups.MANAGED})
        self.assertEqual(found["CHF"], groups.NEITHER if abs(t["CHF"]) < 2 else None)
        self.assertGreater(t["CAD"], 2)
        self.assertLess(t["JPY"], -2)

    def test_7_nothing_after_31_july_counts(self):
        late = {d: v * (5 if d > "2021-07-31" else 1) for d, v in self.vix.items()}
        rates = calc.Rates(self.dates, {c: [v * (3 if d > "2021-07-31" else 1) for d, v in zip(self.dates, values)]
                                        for c, values in self.rates.table.items()})
        later = self.regimes + report(2021, "2021-08-01", CAD="crawl-like", JPY="crawl-like", CHF="crawl-like", CNY="floating")
        self.assertEqual(self.assign(rates, late, later), self.assign())

    def test_too_little_data_is_neither(self):
        short = calc.Rates(self.dates, {c: [v if d > "2020-01-01" else None for d, v in zip(self.dates, values)]
                                        for c, values in self.rates.table.items()})
        found, t = self.assign(short)
        self.assertEqual((found["CAD"], t["CAD"]), (groups.NEITHER, None))

    def test_a_missing_classification_is_an_error(self):
        with self.assertRaisesRegex(ValueError, "CHF"):
            self.assign(regimes=[r for r in self.regimes if r["currency"] != "CHF"])

    def test_first_review_uses_the_first_report(self):
        rows = report(2010, "2010-10-08", CAD="floating") + report(2011, "2011-12-31", CAD="crawl-like")
        self.assertEqual([groups.regimes_known(rows, y)["CAD"] for y in (2010, 2011, 2012)],
                         ["floating", "floating", "crawl-like"])


class Weeks(unittest.TestCase):
    def test_part_weeks_are_dropped(self):
        daily = {"2024-01-03": 9, "2024-01-08": 1, "2024-01-12": 3, "2024-01-15": 5, "2024-01-18": 9}
        self.assertEqual(fred.weekly_average(daily), {"2024-01-08": 2})


class ByHand(unittest.TestCase):
    def test_levels_and_an_empty_group(self):
        rates = calc.Rates(["2020-09-01", "2020-09-02", "2021-09-01"], {"A": [1, 1.1, 1.1], "B": [1, 1, 0.8], "C": [1, 1.2, 1.2]})
        schedule = calc.Schedule([("2020-09-01", {"A": 0.5, "B": 0.3, "C": 0.2}), ("2021-09-01", {"A": 0.6, "B": 0.4})])
        stored = {2020: {"A": groups.RISK, "B": groups.HAVEN, "C": groups.RISK}, 2021: {"A": groups.HAVEN, "B": groups.HAVEN}}
        days = groups.daily(rates, schedule, stored)
        want = 100 * exp((0.5 * log(1.1) + 0.2 * log(1.2)) / 0.7)
        got = groups.levels(days, groups.RISK)
        self.assertAlmostEqual(got[1], want)
        self.assertIsNone(got[2])
        self.assertAlmostEqual(groups.levels(days, groups.HAVEN)[2], 100 * 0.8 ** 0.4)
        whole = groups.period(days, 0)
        self.assertIsNone(whole[groups.RISK][0])
        index = calc.nominal_index(rates, schedule)
        self.assertAlmostEqual(fsum(points for _, points in whole.values()), index[-1] - 100)

    def test_out_of_date_table_is_an_error(self):
        schedule = calc.Schedule([("2020-09-01", {"A": 1.0})])
        for stored in ({}, {2020: {"B": groups.RISK}}, {2020: {"A": "typo"}}):
            with self.assertRaises(ValueError):
                groups.check_members(schedule, stored)


class Published(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.schedule = headline.schedule(cli.load_inputs())
        cls.rows = cli.table(cli.path("inputs", "groups.csv"))
        cls.stored = groups.by_review(cls.rows)
        cls.rates = cli.before(cli.load_rates({"dollar": cls.schedule}), cli.BASE_DATE)

    def test_8_every_member_has_one_group(self):
        groups.check_members(self.schedule, self.stored)
        self.assertEqual(len(self.rows), sum(len(w) for _, w in self.schedule.steps))

    def test_stored_groups_follow_from_the_stored_numbers(self):
        regimes = cli.table(cli.path("inputs", "regimes.csv"))
        for r in self.rows:
            floats = groups.regimes_known(regimes, int(r["review"])).get(r["currency"]) in groups.FLOATING
            t = float(r["t"]) if r["t"] else 0
            want = (groups.MANAGED if not floats else groups.RISK if t >= 2 else groups.HAVEN if t <= -2 else groups.NEITHER)
            self.assertEqual(r["group"], want, r)

    def test_9_groups_add_up_to_the_headline_every_day(self):
        days = groups.daily(self.rates, self.schedule, self.stored)
        whole = calc.daily_contributions(self.rates, self.schedule)
        for got, want in zip(days, whole):
            self.assertAlmostEqual(fsum(v for v, _ in got.values()), fsum(want.values()))
            self.assertAlmostEqual(fsum(w for _, w in got.values()), 1)


if __name__ == "__main__":
    unittest.main()
