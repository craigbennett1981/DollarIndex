"""The headline dollar index: trade weights, reviewed each September. Design: docs/index-spec.md.

A review in year Y uses calendar year Y-1. No cap, no averaging over years.
The capital-flow comparison has the same members, weighted by holdings at the end of year Y-2.
"""
from math import fsum, log, sqrt

from .calc import Schedule, normalise
from .countries import EURO, OWN, UNCOVERED, currency
from .weights import add, choose, effective_date, financial_amounts, financial_total

FIRST_REVIEW = 2010
FLOW_LAG = 2  # Treasury's debt-by-currency tables come out too late for last year's to be used

# Pass marks for tracking the Fed, fixed in the spec on 2026-12-28 before this index was built.
# measure: (limit, whether the result must be at least the limit rather than at most)
PASS_MARKS = {
    "correlation of 5-day changes": (0.90, True),
    "correlation of 21-day changes": (0.98, True),
    "opposite 21-day changes, %": (2.0, False),
    "average 250-day difference": (0.75, False),
    "largest 250-day difference": (2.0, False),
}
CLEAR = 0.5  # the Fed's 21-day change must be at least this big to count as having a direction


def traded(inputs, year, country):
    """Goods and services trade, without oil, gold and military goods."""
    goods = inputs["goods"].get((year, country), {})
    services = inputs["services"].get((year, country), {})
    return (goods.get("imports", 0) - goods.get("imports_excluded", 0)
            + goods.get("exports", 0) - goods.get("exports_excluded", 0)
            + services.get("imports", 0) + services.get("exports", 0))


def trade_amounts(inputs, year, review):
    """Trade in `year` by currency, in millions of dollars, for currencies with an approved daily rate."""
    totals = {}
    for country in {**EURO, **OWN}:
        add(totals, currency(country, review), traded(inputs, year, country))
    return totals


def trade_shares(inputs, year, review):
    """Each currency's share of that trade."""
    return normalise(trade_amounts(inputs, year, review))


def missing(inputs):
    """The Fed's currencies we cannot include, largest first, and their share of trade beside those we could."""
    year = last_review(inputs) - 1
    left_out = {c: traded(inputs, year, c) for c in UNCOVERED}
    covered = fsum(traded(inputs, year, c) for c in {**EURO, **OWN})
    total = fsum(left_out.values())
    return {"year": year, "share": round(100 * total / (total + covered), 1),
            "countries": [c.title() for c in sorted(left_out, key=lambda c: -left_out[c])]}


def last_review(inputs):
    return 1 + min(max(year for year, _ in inputs[name]) for name in ("goods", "services"))


def schedule(inputs):
    members, steps = set(), []
    for review in range(FIRST_REVIEW, last_review(inputs) + 1):
        # Both years are measured among the currencies eligible at this review.
        years = [review - 1] if review == FIRST_REVIEW else [review - 2, review - 1]
        history = [trade_shares(inputs, year, review) for year in years]
        members = choose(history, members)
        steps.append((effective_date(review), normalise({c: history[-1][c] for c in members})))
    return Schedule(steps)


def flow_shares(inputs, members, review, options=()):
    """Members' shares of cross-border holdings and bank positions, two years before the review."""
    totals = financial_total(financial_amounts(inputs, review - FLOW_LAG, review, options))
    return normalise({c: totals.get(c, 0) for c in members})


def last_flow_review(inputs):
    return FLOW_LAG + min(max(year for year, _ in inputs[name]) for name in ("debt", "equity", "holdings", "banks"))


def capital_flows(inputs, options=()):
    """The comparison line. A review without holdings data keeps the last weights."""
    last = last_flow_review(inputs)
    return Schedule([(date, flow_shares(inputs, held, int(date[:4]), options))
                     for date, held in schedule(inputs).steps if int(date[:4]) <= last])


def changes(levels, days):
    return [100 * log(b / a) for a, b in zip(levels, levels[days:])]


def correlation(a, b):
    ma, mb = fsum(a) / len(a), fsum(b) / len(b)
    return (fsum((x - ma) * (y - mb) for x, y in zip(a, b))
            / sqrt(fsum((x - ma) ** 2 for x in a) * fsum((y - mb) ** 2 for y in b)))


def tracking(ours, fed):
    """Compare two {date: level} series on the days both have. Returns {measure: value}."""
    dates = sorted(set(ours) & set(fed))
    a, b = [ours[d] for d in dates], [fed[d] for d in dates]
    month = list(zip(changes(a, 21), changes(b, 21)))
    clear = [(x, y) for x, y in month if abs(y) >= CLEAR]
    year = [abs(x - y) for x, y in zip(changes(a, 250), changes(b, 250))]
    return {
        "correlation of 5-day changes": correlation(changes(a, 5), changes(b, 5)),
        "correlation of 21-day changes": correlation(*zip(*month)),
        "opposite 21-day changes, %": 100 * sum(x * y < 0 for x, y in clear) / len(clear),
        "average 250-day difference": fsum(year) / len(year),
        "largest 250-day difference": max(year),
    }


def passes(measure, value):
    limit, at_least = PASS_MARKS[measure]
    return value >= limit if at_least else value <= limit
