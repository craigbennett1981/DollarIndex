"""The New York comparison must treat both sources alike and never count a change of source as a move."""
import os
import sys
import unittest
from math import log

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "research"))
import new_york
from dollarindex.calc import Schedule

FILE = '''"NAME"
"Daily"

"OBSERVATIONS"
"date","FXEURCAD","FXTHBCAD","FXUSDCAD"
"2020-01-02","1.5000","","1.2500"
'''
DAYS = ["2020-01-01", "2020-01-02", "2020-01-03"]
HALF = Schedule([("2019-09-02", {"EUR": 0.5, "THB": 0.5})])


class NewYork(unittest.TestCase):
    def test_rates_are_crossed_through_the_canadian_dollar(self):
        self.assertEqual(new_york.parse(FILE), {"2020-01-02": {"EUR": 1.25 / 1.5, "CAD": 1.25}})

    def test_a_change_of_source_is_not_a_move(self):
        now = {d: {"EUR": 1.0, "THB": 30.0} for d in DAYS}
        bank = {DAYS[0]: {"EUR": 2.0, "THB": 60.0}, DAYS[1]: {"EUR": 2.0}, DAYS[2]: {"EUR": 2.2}}
        found = new_york.index(DAYS, HALF, now, bank)
        self.assertEqual(found[DAYS[1]], 0)
        self.assertAlmostEqual(found[DAYS[2]], 50 * log(1.1))
        self.assertAlmostEqual(new_york.index(DAYS, HALF, now, bank, {"EUR"})[DAYS[2]], 100 * log(1.1))

    def test_answers(self):
        perfect = {m: 100 if at_least else 0 for m, (_, at_least) in
                   {**new_york.DAILY, **new_york.LONGER, **new_york.SWITCH}.items()}
        self.assertEqual(new_york.verdict(perfect), "switch")
        self.assertEqual(new_york.verdict({**perfect, "21-day error, % lower": 9}), "second figure")
        self.assertEqual(new_york.verdict({**perfect, "daily correlation": 0.84}), "leave")

    def test_identical_series_show_no_gain(self):
        days = [f"{2018 + i // 300}-{i % 300:03d}" for i in range(900)]
        fed = {d: float((i * 7919) % 101) / 50 for i, d in enumerate(days)}
        now = {d: v + ((i * 31) % 17) / 40 for i, (d, v) in enumerate(fed.items())}
        found = new_york.score(days, now, now, fed, 50)
        self.assertAlmostEqual(found["gain in daily correlation"], 0)
        self.assertAlmostEqual(found["the same, lower bound"], 0)
        self.assertAlmostEqual(found["daily error, lower bound"], 0)


if __name__ == "__main__":
    unittest.main()
