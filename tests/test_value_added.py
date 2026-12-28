"""The value-added study: trade scaled by the OECD's ratio of value added to gross trade."""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "research"))
import value_added
from dollarindex.countries import EURO, OWN


def row(gross, value):
    return dict(zip(value_added.COLUMNS, (gross, 0, value, 0)))


class ByHand(unittest.TestCase):
    def setUp(self):
        countries = {**EURO, **OWN}
        self.tiva = {(2024, c): row(10, 10) for c in countries}
        self.tiva[2024, "mexico"] = row(100, 50)
        goods = {"imports": 80, "imports_excluded": 20, "exports": 40, "exports_excluded": 0}
        self.held = {"goods": {(2025, "mexico"): goods, (2025, "china"): goods}, "services": {}}

    def test_scales_our_trade_and_carries_the_last_ratio(self):
        got = value_added.weights(self.held, self.tiva, {"MXN", "CNY"}, 2025, 2026)
        self.assertAlmostEqual(got["MXN"], 50 / 150)  # 100 of trade halved, beside China's 100
        self.assertAlmostEqual(got["CNY"], 100 / 150)

    def test_points_moved(self):
        self.assertAlmostEqual(value_added.moved({"A": .6, "B": .4}, {"A": .5, "B": .5}), 10)

    def test_every_country_has_a_code_and_stored_figures(self):
        self.assertEqual(set(value_added.ISO), set({**EURO, **OWN}))
        self.assertTrue(all(value_added.gross(r) > 0 for r in value_added.load().values()))


if __name__ == "__main__":
    unittest.main()
