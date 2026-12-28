"""The headline split into advanced and emerging economies, as the Fed splits its broad index.

Rule and pass marks: docs/index-spec.md, "Does the split into advanced and emerging economies match the Fed's?"
"""
from .headline import CLEAR, changes, tracking

ADVANCED, EMERGING = "advanced", "emerging"
PARTS = (ADVANCED, EMERGING)
# The Fed's list, plus the Danish krone, which the Fed leaves out and the IMF counts as advanced.
IN_ADVANCED = {"EUR", "CAD", "JPY", "GBP", "CHF", "AUD", "SEK", "DKK"}

# Fixed in the spec on 2026-12-28, before either part was compared with the Fed's. All but the
# correlations are upper limits.
PASS_MARKS = {
    "correlation of 5-day changes": {ADVANCED: 0.90, EMERGING: 0.90},
    "correlation of 21-day changes": {ADVANCED: 0.98, EMERGING: 0.98},
    "opposite 21-day changes, %": {ADVANCED: 2.0, EMERGING: 2.0},
    "average 250-day difference": {ADVANCED: 0.75, EMERGING: 1.25},
    "largest 250-day difference": {ADVANCED: 2.5, EMERGING: 4.0},
}
WRONG_PART, WRONG_LIMIT = "wrong part named as rising more, 21 days, %", 3.0


def part(currency):
    return ADVANCED if currency in IN_ADVANCED else EMERGING


def by_review(schedule):
    """{review: {currency: part}}, in the form the currency groups use."""
    return {int(date[:4]): {c: part(c) for c in held} for date, held in schedule.steps}


def wrong_part(ours, fed):
    """How often, in %, ours name the wrong part as rising more over 21 days, when the Fed's differ clearly.

    Both are {part: {date: level}}.
    """
    dates = sorted(set.intersection(*(set(s[p]) for s in (ours, fed) for p in PARTS)))
    gaps = [[a - b for a, b in zip(*(changes([s[p][d] for d in dates], 21) for p in PARTS))] for s in (ours, fed)]
    clear = [(x, y) for x, y in zip(*gaps) if abs(y) >= CLEAR]
    return 100 * sum(x * y < 0 for x, y in clear) / len(clear)


def results(ours, fed):
    """[(index, measure, value, limit, whether the limit is a minimum, passes)]"""
    out = []
    for p in PARTS:
        for measure, value in tracking(ours[p], fed[p]).items():
            limit, at_least = PASS_MARKS[measure][p], measure.startswith("correlation")
            out.append((p, measure, value, limit, at_least, value >= limit if at_least else value <= limit))
    value = wrong_part(ours, fed)
    return out + [("split", WRONG_PART, value, WRONG_LIMIT, False, value <= WRONG_LIMIT)]
