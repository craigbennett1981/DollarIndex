"""Acceptance tests for the calculator. Numbers refer to docs/index-spec.md."""
import random
import unittest
from math import exp, fsum, log

from dollarindex.calc import (Rates, Schedule, breadth, daily_contributions, levels, nominal_index,
                              period_contributions, smaller_moves)

D = ["2026-01-01", "2026-01-02", "2026-01-05", "2026-01-06", "2026-01-07"]


def random_case(days=60, seed=1):
    rng = random.Random(seed)
    dates = [f"2026-{1 + i // 28:02d}-{1 + i % 28:02d}" for i in range(days)]
    table = {}
    for currency in "ABCDE":
        value, out = rng.uniform(0.5, 200), []
        for _ in dates:
            value *= 1 + rng.gauss(0, 0.01)
            out.append(value)
        table[currency] = out
    first = {"A": 0.4, "B": 0.3, "C": 0.2, "D": 0.1}
    second = {"A": 0.1, "C": 0.3, "D": 0.35, "E": 0.25}  # B leaves, E joins
    return Rates(dates, table), Schedule([(dates[0], first), (dates[30], second)])


class Acceptance(unittest.TestCase):
    def test_1_worked_example(self):
        rates = Rates(D[:2], {"A": [1, 1.01], "B": [1, 0.98], "C": [1, 1]})
        weights = {"A": 0.5, "B": 0.3, "C": 0.2}
        schedule = Schedule([(D[0], weights)])
        self.assertEqual(round(nominal_index(rates, schedule)[-1], 3), 99.891)
        day = daily_contributions(rates, schedule)[0]
        self.assertEqual([round(day[c], 3) for c in "ABC"], [0.498, -0.606, 0.0])
        self.assertAlmostEqual(breadth(rates, weights, 0, 1), 60)

    def test_1_longer_case_by_hand(self):
        # Moves are perfect powers, so each step can be checked on paper:
        # day 1: 1.21^0.5 = 1.1 -> 110. Day 2: 0.81^0.5 = 0.9 -> 99.
        # Day 3, new weights and C joins: 1.4641^0.25 x 1.21^0.5 = 1.1 x 1.1 -> 119.79. Day 4: flat.
        rates = Rates(D, {
            "A": [2, 2.42, 2.42, 2.42 * 1.4641, 2.42 * 1.4641],
            "B": [100, 100, 81, 81, 81],
            "C": [None, None, 10, 12.1, 12.1],
        })
        schedule = Schedule([(D[0], {"A": 0.5, "B": 0.5}), (D[3], {"A": 0.25, "B": 0.25, "C": 0.5})])
        for got, want in zip(nominal_index(rates, schedule), [100, 110, 99, 119.79, 119.79]):
            self.assertAlmostEqual(got, want, places=9)

    def test_4_reweighting_alone_changes_nothing(self):
        rates = Rates(D, {"A": [3] * 5, "B": [7] * 5})
        schedule = Schedule([(D[0], {"A": 0.9, "B": 0.1}), (D[2], {"A": 0.2, "B": 0.8})])
        self.assertEqual(nominal_index(rates, schedule), [100] * 5)

    def test_5_reversal_returns_to_start(self):
        rates, _ = random_case()
        there_and_back = {c: v + v[-2::-1] for c, v in rates.table.items()}
        dates = [f"{i:05d}" for i in range(len(there_and_back["A"]))]
        schedule = Schedule([(dates[0], {"A": 0.2, "B": 0.3, "C": 0.5})])
        self.assertAlmostEqual(nominal_index(Rates(dates, there_and_back), schedule)[-1], 100, places=9)

    def test_6_quote_convention(self):
        from dollarindex.ecb import per_dollar
        rows = {"2026-01-01": {"USD": "1.25", "GBP": "0.8"}}
        got = per_dollar(rows, ["EUR", "GBP"]).table
        self.assertAlmostEqual(got["EUR"][0], 1 / 1.25)    # 1.25 dollars per euro, inverted
        self.assertAlmostEqual(got["GBP"][0], 0.8 / 1.25)  # pounds per dollar

    def test_10_contributions_add_up(self):
        rates, schedule = random_case()
        days = daily_contributions(rates, schedule)
        index = levels(days)
        for t, day in enumerate(days, 1):
            self.assertAlmostEqual(fsum(day.values()), 100 * log(index[t] / index[t - 1]), places=9)
        for start, end in ((0, 59), (20, 40), (29, 30), (5, 5)):  # across the change of members
            parts, change = period_contributions(days, start, end)
            self.assertAlmostEqual(fsum(parts.values()), change, places=9)
            self.assertAlmostEqual(change, 100 * (index[end] / index[start] - 1), places=9)

    def test_11_breadth(self):
        weights = {"A": 0.7, "B": 0.3}
        for now, want in (([2, 2], 100), ([0.5, 0.5], 0), ([1, 1], 50), ([2, 0.5], 70)):
            rates = Rates(D[:2], {"A": [1, now[0]], "B": [1, now[1]]})
            self.assertAlmostEqual(breadth(rates, weights, 0, 1), want)

    def test_15_how_unusual(self):
        # Weekly moves by hand: 10, 20 and 10 up, then 15 down as a log change. Only one of the three was larger.
        dates, logs = ["2026-01-01", "2026-01-08", "2026-01-15", "2026-01-22", "2026-01-29"], [0, 10, 30, 40, 25]
        index = [100 * exp(v / 100) for v in logs]
        share, count = smaller_moves(dates, index, "1W")
        self.assertAlmostEqual(share, 100 * 2 / 3)
        self.assertEqual(count, 3)
        # With no value a week back, the last one before it is used: 2026-01-30 is measured from the 22nd.
        dates.append("2026-01-30")
        self.assertEqual(smaller_moves(dates, index + [index[3] * exp(0.3)], "1W"), (100, 4))
        # A month needs a full month behind it, so the only earlier one ends on 1 February.
        months = ["2026-01-01", "2026-01-31", "2026-02-01", "2026-02-28"]
        self.assertEqual(smaller_moves(months, [100, 150, 101, 160], "1M"), (100, 1))

    def test_breadth_leaves_out_a_currency_with_no_rate_yet(self):
        rates = Rates(D[:2], {"A": [1, 2], "B": [1, 0.5], "C": [None, 1]})
        self.assertAlmostEqual(breadth(rates, {"A": 0.6, "B": 0.2, "C": 0.2}, 0, 1), 75)
        with self.assertRaisesRegex(ValueError, "no rate"):
            breadth(Rates(D[:2], {"A": [1, None]}), {"A": 1.0}, 0, 1)


class Guards(unittest.TestCase):
    def test_holiday_carries_the_last_rate(self):
        rates = Rates(D[:4], {"A": [None, 1, None, 2]}).filled()
        self.assertEqual(rates.table["A"], [None, 1, 1, 2])

    def test_missing_rate_is_an_error(self):
        rates = Rates(D[:2], {"A": [None, 1]})
        with self.assertRaisesRegex(ValueError, "no rate"):
            nominal_index(rates, Schedule([(D[0], {"A": 1})]))

    def test_bad_inputs(self):
        for make in (lambda: Schedule([(D[0], {"A": 0.5})]), lambda: Rates(D[:2], {"A": [1, 0]}),
                     lambda: Rates([D[1], D[0]], {}), lambda: Schedule([(D[1], {"A": 1})]).on(D[0])):
            with self.assertRaises(ValueError):
                make()


if __name__ == "__main__":
    unittest.main()
