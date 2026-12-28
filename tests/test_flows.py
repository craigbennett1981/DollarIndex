"""The capital-flow comparison: same members as the headline, weighted by holdings two years earlier."""
import copy
import unittest
from math import fsum

from dollarindex import __main__ as cli
from dollarindex import headline, sources


class ByHand(unittest.TestCase):
    def test_weights(self):
        zero = {f"{t}_{c}": 0 for t in ("long", "short") for c in sources.DEBT}
        inputs = {
            "debt": {(2024, "total"): {**zero, "long_euro": 30, "short_euro": 10},
                     (2024, "taiwan"): {**zero, "long_dollar": 99, "long_own": 5},
                     (2024, "germany"): {**zero, "long_own": 25}},  # already in the euro total
            "equity": {(2024, "taiwan"): {"nationality": 45, "residence": 1}, (2024, "germany"): {"nationality": 60}},
            "holdings": {(2024, "taiwan"): {"holdings": 40}, (2024, "belgium"): {"holdings": 100}, (2024, "canada"): {"holdings": 999}},
            "banks": {(2024, "taiwan"): {"liabilities": 7, "claims": 3}},
        }
        # Taiwan: 5 + 45 + 40 + 10 = 100. Euro: 40 + 60 + 100 = 200, or 100 without Belgium. Canada is not a member.
        got = headline.flow_shares(inputs, {"EUR", "TWD"}, 2026)
        self.assertAlmostEqual(got["TWD"], 1 / 3)
        self.assertAlmostEqual(got["EUR"], 2 / 3)
        self.assertAlmostEqual(headline.flow_shares(inputs, {"EUR", "TWD"}, 2026, ("no custody centres",))["EUR"], 1 / 2)


class Published(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.inputs = cli.load_inputs()
        cls.flows, cls.main = headline.capital_flows(cls.inputs), headline.schedule(cls.inputs)

    def test_3_same_dates_and_members_as_the_headline(self):
        self.assertEqual(self.flows.starts, self.main.starts)
        for (_, flows), (_, main) in zip(self.flows.steps, self.main.steps):
            self.assertEqual(set(flows), set(main))
            self.assertAlmostEqual(fsum(flows.values()), 1)
            self.assertGreater(min(flows.values()), 0)

    def test_7_later_data_cannot_change_a_review(self):
        changed = copy.deepcopy(self.inputs)
        for name in ("debt", "equity", "holdings", "banks"):
            for (year, _), row in changed[name].items():
                if year >= 2018:
                    row.update({c: v * 3 + 1000 for c, v in row.items()})
        for (date, old), (_, new) in zip(self.flows.steps, headline.capital_flows(changed).steps):
            (self.assertEqual if date < "2020" else self.assertNotEqual)(old, new)

    def test_a_missing_year_keeps_the_last_weights(self):
        short = {**self.inputs, "debt": {k: v for k, v in self.inputs["debt"].items() if k[0] < 2024}}
        got = headline.capital_flows(short)
        self.assertEqual(got.steps, self.flows.steps[:-1])
        self.assertEqual(got.on("2026-12-24"), self.flows.steps[-2][1])


if __name__ == "__main__":
    unittest.main()
