"""The dollar against one currency at a time. Rules and pass marks: "Do the single-currency figures add up?" in the spec."""
import csv
import json
import os
import unittest
from math import exp, fsum, log

from dollarindex import __main__ as cli
from dollarindex import page
from dollarindex.calc import Rates, Schedule

HERE = os.path.dirname(__file__)


def rebuilt(files):
    """Largest gap, in index points, between the headline and one made from currencies.csv and weights.csv alone."""
    each, series = page.rows(files["data/currencies.csv"]), page.rows(files["data/series.csv"])
    steps = {}
    for r in page.rows(files["data/weights.csv"]):
        if r["series"] == "dollar":
            steps.setdefault(r["effective"], {})[r["currency"]] = float(r["weight_percent"]) / 100
    level, worst = 100.0, 0.0
    for before, now, published in zip(each, each[1:], series[1:]):
        held = steps[max(d for d in steps if d <= now["date"])]
        level *= exp(fsum(w * log(float(now[c]) / float(before[c])) for c, w in held.items()))
        worst = max(worst, abs(level - float(published["dollar"])))
    return worst


def beside_the_fed(files):
    """{currency: average difference in %, ignoring sign, from the Fed's H.10 rates since 4 February 2019}."""
    ours = {r["date"]: r for r in page.rows(files["data/currencies.csv"])}
    with open(os.path.join(HERE, "fixtures", "fed-h10.csv"), newline="") as file:
        fed = [r for r in csv.DictReader(file) if r["date"] >= "2019-02-04"]
    out = {}
    for c in (c for c in fed[0] if c not in ("date", "FED_BROAD")):
        both = [(float(ours[r["date"]][c]), float(r[c])) for r in fed if r[c] and r["date"] in ours]
        a, b = both[0]
        out[c] = fsum(abs(100 * (x / a) / (y / b) - 100) for x, y in both) / len(both)
    return out


class Currencies(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.files = {**cli.outputs(), "data/revisions.csv": cli.to_csv(cli.REVISIONS, [])}

    def test_they_rebuild_the_index(self):
        self.assertLessEqual(rebuilt(self.files), 0.01)

    def test_they_match_the_feds_rates(self):
        found = beside_the_fed(self.files)
        self.assertEqual(len(found), 17)
        self.assertLessEqual(max(found.values()), 0.5, found)

    def test_words_for_each_case(self):
        added = {"EUR": 0.531, "MXN": 0.386, "JPY": -0.2, "HKD": 0.004}
        for given, head, below in (
                (("EUR", 2.46, "1M", "2026-11-24", False, added, 1.36, None),
                 "The dollar is up 2.5% against the euro over the past month",
                 "This added 0.53 percentage points to the index, which rose 1.4%. That was the largest effect of any currency."),
                (("JPY", -4, "1Y", "2025-12-24", False, added, -0.01, None),
                 "The dollar is down 4.0% against the Japanese yen over the past year",
                 "This took 0.20 percentage points from the index, which hardly moved. That was the third-largest effect of any currency."),
                (("HKD", 0.04, "1W", "2026-12-17", False, added, -0.3, None),
                 "The dollar has hardly moved against the Hong Kong dollar over the past week",
                 "This made almost no difference to the index, which fell 0.3%."),
                (("MXN", -1, "5Y", "2021-12-24", False, added, 9, None),
                 "The dollar is down 1.0% against the Mexican peso over the past five years",
                 "This added 0.39 percentage points to the index, which rose 9.0%. That was the second-largest effect of any currency. "
                 "The two differ in direction because its weight changed along the way."),
                (("MXN", 3114.2, "All", "2021-01-04", True, added, 39.1, "September 2021"),
                 "The dollar is up 3,114.2% against the Mexican peso since January 2021, when our rate for it begins",
                 "This added 0.39 percentage points to the index, which rose 39.1% since it began. That was the second-largest effect of any currency. "
                 "The Mexican peso joined the index in September 2021, so only moves since then count here.")):
            with self.subTest(given=given):
                self.assertEqual(page.against(*given), (head, below))

    def test_the_section_agrees_with_the_published_files(self):
        content, added = page.data(self.files), json.loads(self.files["data/contributions.json"])["dollar"]
        each = {r["date"]: r for r in page.rows(self.files["data/currencies.csv"])}
        self.assertEqual({c["name"] for c in content["currencies"].values()}, {w[0] for w in content["weights"]})
        for code, shown in content["currencies"].items():
            self.assertAlmostEqual(shown["weights"][-1], next(w[1] for w in content["weights"] if w[0] == shown["name"]), delta=0.06)
            self.assertEqual(len(shown["weights"]), len(content["reviews"]))
            for period, part in shown["periods"].items():
                dates = content["periods"][period]["line"]["dates"]
                drawn = [dates[i] for i in content["drawn"].get(period, range(len(dates)))][part.get("skip", 0):]
                self.assertEqual((len(drawn), drawn[-1], part["line"][0]), (len(part["line"]), content["date"], 0))
                self.assertAlmostEqual(part["line"][-1], 100 * (float(each[drawn[-1]][code]) / float(each[drawn[0]][code]) - 1), delta=0.051)
                points = added[period].get(code, 0)
                if abs(points) >= 0.005:
                    self.assertIn(f" {abs(points):.2f} percentage points", part["below"])
        self.assertEqual([c for c, v in content["currencies"].items() if "skip" in v["periods"]["All"]], ["VND"])
        self.assertEqual(content["gone"], [("South African rand", 2012, 2018)])

    def test_every_source_of_rates_is_named(self):
        content = page.data(self.files)
        self.assertEqual({c for c, v in content["currencies"].items() if v["rate"] == "ecb"}, {"DKK", "IDR", "ILS", "PHP"})
        self.assertEqual({v["rate"] for v in content["currencies"].values()}, set(content["rate_sources"]))

    def test_a_revised_rate_is_found_even_before_the_currency_joined(self):
        old = self.files["data/currencies.csv"]
        line = next(x for x in old.splitlines() if x.startswith("2015-06-01,"))
        zloty = next(r["PLN"] for r in page.rows(old) if r["date"] == "2015-06-01")
        found = cli.find_revisions(old, old.replace(line, line.replace(zloty, "150.000")))
        self.assertEqual([r[:4] for r in found], [["PLN", "2015-06-01", "2015-06-01", 1]])


if __name__ == "__main__":
    files = cli.outputs()
    print(f"rebuilt index: largest gap {rebuilt(files):.4f} points")
    print("beside the Fed's rates, average gap in %:", {c: round(v, 3) for c, v in sorted(beside_the_fed(files).items(), key=lambda p: -p[1])})
