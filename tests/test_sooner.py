"""The "sooner" test may use only what was public at the time."""
import os
import sys
import unittest
from math import log
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "research"))
import sooner

DAYS = ["2019-05-24", "2019-05-27", "2019-05-28", "2019-05-29", "2019-05-30", "2019-05-31",
        "2019-06-03", "2019-06-04", "2019-06-05", "2019-06-06", "2019-06-07",
        "2019-06-10", "2019-06-11", "2019-06-12", "2019-06-13", "2019-06-14",
        "2019-06-17", "2019-06-18", "2019-06-19", "2019-06-20", "2019-06-21"]
RELEASES = ["2019-06-03", "2019-06-10", "2019-06-17", "2019-06-24"]
PRINTS = [(min(r for r in RELEASES if r > d or r == RELEASES[-1]), d,
           100.0 if d < "2019-06-15" else 100.0 * sooner.FACTOR) for d in DAYS]


def forecasts(fed=None, as_printed=False):
    ours = {d: float(i) for i, d in enumerate(DAYS)}
    dxy = {d: 2.0 * i for i, d in enumerate(DAYS)}
    with mock.patch.object(sooner, "FIRST_RELEASE", RELEASES[0]):
        return {r["day"]: r for r in sooner.history(ours, dxy, fed or ours, PRINTS, as_printed)}


class Sooner(unittest.TestCase):
    def test_a_release_counts_only_from_the_next_day(self):
        found = forecasts()
        self.assertEqual(found["2019-06-17"]["ours"], 6)   # Monday: published that evening, so from Friday 7 June
        self.assertEqual(found["2019-06-18"]["ours"], 2)   # Tuesday: from Friday 14 June
        self.assertEqual(found["2019-06-21"]["ours"], 5)

    def test_the_dxy_is_scaled_from_earlier_data_only(self):
        fed = {d: float(i) for i, d in enumerate(DAYS)}
        changed = {**fed, "2019-06-18": 50.0, "2019-06-19": -50.0}
        self.assertEqual(forecasts(fed)["2019-06-20"]["dxy"], forecasts(changed)["2019-06-20"]["dxy"])
        self.assertAlmostEqual(forecasts(fed)["2019-06-20"]["dxy"], 4)

    def test_the_feds_change_of_base_is_not_a_move(self):
        for row in forecasts(as_printed=True).values():
            self.assertAlmostEqual(row["actual"], 0)

    def test_marks(self):
        self.assertAlmostEqual(100 * log(sooner.FACTOR), 1.406, 3)
        perfect = [{"day": d, "week": d, "actual": a, "ours": 0.9 * a, "none": 0.0, "dxy": 0.5 * a}
                   for d, a in zip(DAYS[1:], [1, -1, 2, -2, 1] * 4)]
        result = sooner.score(perfect, 100)
        self.assertAlmostEqual(result["error against no change, % lower"], 90)
        self.assertAlmostEqual(result["error against scaled DXY, % lower"], 80)
        self.assertTrue(sooner.passes(result, sooner.MARKS))


if __name__ == "__main__":
    unittest.main()
