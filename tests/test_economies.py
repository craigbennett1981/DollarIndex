"""Advanced and emerging economies: the split, and its tests against the Fed's two indexes."""
import unittest
from math import exp, fsum, log

from dollarindex import __main__ as cli
from dollarindex import calc, economies, groups, headline
from dollarindex.economies import ADVANCED, EMERGING


class Split(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.schedule = headline.schedule(cli.load_inputs())
        cls.rates = cli.before(cli.load_rates({"dollar": cls.schedule}), cli.BASE_DATE)

    def test_by_hand(self):
        rates = calc.Rates(["2020-09-01", "2020-09-02"], {"EUR": [1, 1.1], "DKK": [1, 1.2], "MXN": [1, 0.9]})
        schedule = calc.Schedule([("2020-09-01", {"EUR": 0.3, "DKK": 0.1, "MXN": 0.6})])
        section, lines = cli.summarise_economies(rates, calc.Schedule([("2019-09-02", schedule.steps[0][1]), *schedule.steps]))
        self.assertAlmostEqual(lines["dollar_advanced"][1], 100 * exp((0.3 * log(1.1) + 0.1 * log(1.2)) / 0.4))
        self.assertAlmostEqual(lines["dollar_emerging"][1], 90)
        self.assertEqual(section[ADVANCED]["members"], ["EUR", "DKK"])
        self.assertEqual((section[ADVANCED]["weight"], section[EMERGING]["weight"]), (40, 60))

    def test_16_the_parts_add_up_to_the_headline_every_day(self):
        days = groups.daily(self.rates, self.schedule, economies.by_review(self.schedule), economies.PARTS)
        for got, want in zip(days, calc.daily_contributions(self.rates, self.schedule)):
            self.assertAlmostEqual(fsum(v for v, _ in got.values()), fsum(want.values()))
            self.assertAlmostEqual(fsum(w for _, w in got.values()), 1)

    def test_the_lists_match_the_feds(self):
        fed = {r["currency"] for r in cli.table(cli.path("weights", "fed-broad.csv"))}
        self.assertEqual(fed & economies.IN_ADVANCED, {"EUR", "CAD", "JPY", "GBP", "CHF", "AUD", "SEK"})
        ever = {c for _, held in self.schedule.steps for c in held}
        self.assertEqual(ever - fed, {"DKK", "PLN", "TRY", "ZAR"})  # placed by the IMF's list instead


class Marks(unittest.TestCase):
    def test_the_right_split_passes_and_a_swapped_one_fails(self):
        days = [f"{d:04d}" for d in range(600)]
        wave = lambda size, length: {d: 100 * exp(size * ((i * 7919) % 13 - 6) / 600 + 0.0004 * (i % length)) for i, d in enumerate(days)}
        fed = {ADVANCED: wave(1, 150), EMERGING: wave(3, 97)}
        self.assertEqual(len(economies.results(fed, fed)), 11)
        self.assertTrue(all(r[-1] for r in economies.results(fed, fed)))
        swapped = {ADVANCED: fed[EMERGING], EMERGING: fed[ADVANCED]}
        self.assertEqual(economies.wrong_part(swapped, fed), 100)
        self.assertFalse(economies.results(swapped, fed)[-1][-1])


if __name__ == "__main__":
    unittest.main()
