"""Weights: the published inputs, the review rules, and a case worked by hand."""
import csv
import os
import unittest
from math import fsum

from dollarindex import sources, weights
from dollarindex.countries import EURO, OWN, SCOPE, canonical

DATA = os.path.join(os.path.dirname(__file__), "..", "data")


# Treasury's 2010 file leaves out a few small issuers that its own total includes.
OMITTED = {2010: 500}


def load(name):
    with open(os.path.join(DATA, "inputs", name + ".csv"), encoding="utf-8", newline="") as file:
        return sources.read_table(file.read())


INPUTS = {name: load(name) for name in sources.TABLES}


def fed_comparison():
    """{(year, currency): our trade share minus the Fed's weight, in points}"""
    fed, out = {}, {}
    with open(os.path.join(DATA, "weights", "fed-broad.csv"), newline="") as file:
        for row in csv.DictReader(file):
            if float(row["weight"]):
                fed.setdefault(int(row["effective"][:4]), {})[row["currency"]] = float(row["weight"])
    for year in range(2007, 2025):
        ours = {}
        for country, name in SCOPE.items():
            if name in fed[year] and EURO.get(country, 0) <= year:
                goods, services = INPUTS["goods"][year, country], INPUTS["services"][year, country]
                weights.add(ours, name, goods["imports"] + goods["exports"] - goods["imports_excluded"]
                            - goods["exports_excluded"] + services["imports"] + services["exports"])
        total = fsum(ours.values())
        out.update({(year, c): 100 * v / total - fed[year][c] for c, v in ours.items()})
    return out


class PublishedInputs(unittest.TestCase):
    def test_14_trade_shares_match_the_fed(self):
        gaps = fed_comparison()
        self.assertGreater(len(gaps), 18 * 25)
        self.assertLessEqual(fsum(map(abs, gaps.values())) / len(gaps), 0.10)
        self.assertLessEqual(max(map(abs, gaps.values())), 0.75)

    def test_13_debt_adds_up_to_the_published_total(self):
        debt = INPUTS["debt"]
        for year in sorted({y for y, _ in debt}):
            rows = [e for (y, c), e in debt.items() if y == year and not c.startswith(("total", "of which"))]
            for term in ("long", "short"):
                total = debt[year, "total"]
                with self.subTest(year=year, term=term):
                    # Each country's row, summed, against the published total (rounding only).
                    self.assertAlmostEqual(sum(e.get(term + "_total", 0) for e in rows), total[term + "_total"],
                                           delta=OMITTED.get(year, 15))
            counted = fsum(weights.debt_amounts(INPUTS, year, year + 2).values())
            whole = total["long_total"] + total["short_total"]
            unidentified = whole - counted - total["long_dollar"] - total["short_dollar"]
            with self.subTest(year=year):
                self.assertGreaterEqual(unidentified, 0)
                self.assertLess(unidentified / whole, 0.06)


class Reviews(unittest.TestCase):
    def test_dates(self):
        self.assertEqual(weights.effective_date(2026), "2026-09-01")
        self.assertEqual(weights.effective_date(2024), "2024-09-02")  # the 1st was a Sunday

    def test_membership_needs_two_reviews(self):
        step = lambda history, members: weights.choose([{"A": w} for w in history], members)
        self.assertEqual(step([0.005], set()), {"A"})
        self.assertEqual(step([0.004, 0.006], set()), set())
        self.assertEqual(step([0.005, 0.006], set()), {"A"})
        self.assertEqual(step([0.0045, 0.003], {"A"}), {"A"})
        self.assertEqual(step([0.0039, 0.003], {"A"}), set())


class ByHand(unittest.TestCase):
    """Canada and Germany only, with round numbers."""

    def setUp(self):
        self.inputs = {name: {} for name in sources.TABLES}
        zero = {f"{t}_{c}": 0 for t in ("long", "short") for c in sources.DEBT}
        self.inputs["debt"].update({
            (2024, "total"): {**zero, "long_euro": 30, "short_euro": 10},
            (2024, "canada"): {**zero, "long_total": 90, "long_own": 15, "short_own": 5},
            (2024, "germany"): {**zero, "long_total": 50, "long_own": 25},  # already in the euro total
        })
        self.inputs["equity"].update({(2024, "canada"): {"nationality": 100, "residence": 70},
                                      (2024, "germany"): {"nationality": 60, "residence": 90}})
        self.inputs["holdings"].update({(2024, "canada"): {"holdings": 200}, (2024, "germany"): {"holdings": 300}})
        self.inputs["banks"].update({(2024, "canada"): {"liabilities": 7, "claims": 13, "claims_foreign_currency": 3}})

    def totals(self, *options):
        parts = weights.financial_amounts(self.inputs, 2024, 2026, options)
        return {c: v for c, v in weights.financial_total(parts).items() if v}

    def test_financial(self):
        # Canada: 20 debt + 100 shares + 200 holdings + 20 banks. Euro: 40 + 60 + 300.
        self.assertEqual(self.totals(), {"CAD": 340, "EUR": 400})
        self.assertEqual(self.totals("no dollar claims"), {"CAD": 330, "EUR": 400})
        self.assertEqual(self.totals("equity by location"), {"CAD": 310, "EUR": 430})
        self.assertEqual(self.totals("debt by location"), {"CAD": 410, "EUR": 410})


class Names(unittest.TestCase):
    def test_spellings(self):
        for text in ("China, mainland1", "China, Mainland (1)", "CHINA, MAINLAND", "    China"):
            self.assertEqual(canonical(text), "china")
        self.assertFalse(set(EURO) & set(OWN))

    def test_exclusions_follow_the_fed(self):
        for code, flow, want in (("10000", "imports", True), ("10110", "imports", False), ("14270", "imports", True),
                                 ("50040", "imports", False), ("11110", "exports", True), ("11200", "exports", False),
                                 ("12260", "exports", True), ("50070", "exports", True)):
            self.assertEqual(sources.excluded(code, flow), want, (code, flow))


if __name__ == "__main__":
    gaps = fed_comparison()
    worst = max(gaps, key=lambda k: abs(gaps[k]))
    print(f"average {fsum(map(abs, gaps.values())) / len(gaps):.4f}, largest {gaps[worst]:+.3f} {worst}")
