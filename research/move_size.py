"""Would the Fed's index call the same moves unusual? See "Is the size comparison sound?" in docs/index-spec.md, which
fixed these rules before the first run.

python3 research/move_size.py
"""
import os
import sys
from bisect import bisect_left, bisect_right
from math import fsum

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, ROOT)
from dollarindex import calc
from dollarindex.__main__ import BASE_DATE, before, load_fed, load_rates, load_schedules

MARKS = {"1W": (10, 5), "1M": (5, 21), "1Y": (5, 250)}  # largest average difference allowed; working days in the period
SPLIT = "2017-05-02"


def shares(sizes):
    """{position: % of all the other moves that were smaller}"""
    ordered = sorted(sizes.values())
    return {i: 100 * bisect_left(ordered, v) / (len(ordered) - 1) for i, v in sizes.items()}


def mean(values):
    values = list(values)
    return fsum(values) / len(values)


def separate(sizes, step):
    """Average gap between a move's share among all days and its share among separate periods, over every starting day."""
    keys, full, gaps = list(sizes), shares(sizes), []
    for first in range(step):
        ordered = sorted(sizes[k] for k in keys[first::step])
        gaps += [abs(full[k] - 50 * (bisect_left(ordered, sizes[k]) + bisect_right(ordered, sizes[k])) / len(ordered)) for k in keys]
    return mean(gaps)


def main():
    schedule = load_schedules()["dollar"]
    rates = before(load_rates({"dollar": schedule}), BASE_DATE)
    ours, fed = dict(zip(rates.dates, calc.nominal_index(rates, schedule))), load_fed()
    dates = [d for d in rates.dates if d in fed]
    print(f"{len(dates)} days, {dates[0]} to {dates[-1]}")
    for period, (mark, step) in MARKS.items():
        sizes = calc.move_sizes(dates, [ours[d] for d in dates], period)
        a, b = shares(sizes), shares(calc.move_sizes(dates, [fed[d] for d in dates], period))
        gap = {dates[i]: abs(a[i] - b[i]) for i in a}
        average = mean(gap.values())
        print(f"{period}: average difference {average:.1f} points, at most {mark}: {'pass' if average <= mark else 'FAIL'}\n"
              f"    before May 2017 {mean(v for d, v in gap.items() if d < SPLIT):.1f}, since {mean(v for d, v in gap.items() if d >= SPLIT):.1f}; "
              f"within 10 points on {100 * mean(v <= 10 for v in gap.values()):.0f}% of {len(gap)} days; "
              f"separate periods only: {separate(sizes, step):.1f}")


if __name__ == "__main__":
    main()
