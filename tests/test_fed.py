"""Acceptance test 2: with the Fed's weights, track the Fed's own broad index.

The fixture holds H.10 noon rates and the broad index (both via FRED), per US dollar.
Nine of the Fed's 26 currencies are not in H.10. Pass marks were set before the first run.
"""
import csv
import os
import unittest
from math import sqrt

from dollarindex.calc import Rates, Schedule, nominal_index, normalise

HERE = os.path.dirname(__file__)


def rows(*parts):
    with open(os.path.join(HERE, *parts), newline="") as file:
        return list(csv.DictReader(file))


def compare():
    data = [r for r in rows("fixtures", "fed-h10.csv") if r["date"] >= "2019-02-04"]
    currencies = [c for c in data[0] if c not in ("date", "FED_BROAD")]
    rates = Rates([r["date"] for r in data],
                  {c: [float(r[c]) if r[c] else None for r in data] for c in currencies}).filled()
    steps = {}
    for r in rows("..", "data", "weights", "fed-broad.csv"):
        if r["currency"] in currencies:
            steps.setdefault(r["effective"], {})[r["currency"]] = float(r["weight"])
    ours = nominal_index(rates, Schedule([(d, normalise(w)) for d, w in steps.items()]))
    fed = [float(r["FED_BROAD"]) for r in data]

    def moves(series, days):
        return [100 * (b / a - 1) for a, b in zip(series, series[days:])]
    a, b = moves(ours, 1), moves(fed, 1)
    ma, mb = sum(a) / len(a), sum(b) / len(b)
    correlation = (sum((x - ma) * (y - mb) for x, y in zip(a, b))
                   / sqrt(sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b)))
    daily = sum(abs(x - y) for x, y in zip(a, b)) / len(a)
    yearly = max(abs(x - y) for x, y in zip(moves(ours, 250), moves(fed, 250)))
    return {"days": len(a), "correlation": correlation, "daily": daily, "yearly": yearly}


class FedBroadIndex(unittest.TestCase):
    def test_2_tracks_the_fed(self):
        got = compare()
        self.assertGreater(got["days"], 1500, got)
        self.assertGreaterEqual(got["correlation"], 0.98, got)
        self.assertLessEqual(got["daily"], 0.05, got)
        self.assertLessEqual(got["yearly"], 1.0, got)


if __name__ == "__main__":
    print(compare())
