"""Index arithmetic. Pure functions: no files, no network.

Rates are always units of foreign currency per US dollar, so a rise means a
stronger dollar. Weights are fractions that sum to 1.
"""
import calendar
import datetime
from bisect import bisect_right
from math import exp, fsum, log

TOLERANCE = 1e-9
PERIODS = {"1M": 1, "1Y": 12, "5Y": 60}  # calendar months
SIZED = ("1W", "1M", "1Y")  # compared with earlier moves; the history holds too few separate longer periods


class Rates:
    """Daily rates: `dates` in ascending ISO order, `table[currency]` aligned to it."""

    def __init__(self, dates, table):
        if any(a >= b for a, b in zip(dates, dates[1:])):
            raise ValueError("dates must be ascending and unique")
        for currency, values in table.items():
            if len(values) != len(dates):
                raise ValueError(f"{currency}: {len(values)} rates for {len(dates)} dates")
            if any(v is not None and not v > 0 for v in values):
                raise ValueError(f"{currency}: rates must be positive")
        self.dates = list(dates)
        self.table = {c: list(v) for c, v in table.items()}

    def filled(self):
        """Carry the last rate over gaps. Dates before a currency's first rate stay empty."""
        table = {}
        for currency, values in self.table.items():
            last, out = None, []
            for value in values:
                last = value if value is not None else last
                out.append(last)
            table[currency] = out
        return Rates(self.dates, table)

    def since(self, date):
        i = next((i for i, d in enumerate(self.dates) if d >= date), len(self.dates))
        return Rates(self.dates[i:], {c: v[i:] for c, v in self.table.items()})


class Schedule:
    """Weights by effective date. Weights in force on day t apply to the move from t-1 to t."""

    def __init__(self, steps):
        if not steps:
            raise ValueError("a schedule needs at least one set of weights")
        self.steps = sorted(((d, dict(w)) for d, w in steps), key=lambda s: s[0])
        self.starts = [d for d, _ in self.steps]
        if len(set(self.starts)) != len(self.starts):
            raise ValueError("two sets of weights share an effective date")
        for date, weights in self.steps:
            if any(w < 0 for w in weights.values()):
                raise ValueError(f"{date}: negative weight")
            if abs(fsum(weights.values()) - 1) > TOLERANCE:
                raise ValueError(f"{date}: weights sum to {fsum(weights.values())}, not 1")

    def on(self, date):
        i = bisect_right(self.starts, date) - 1
        if i < 0:
            raise ValueError(f"no weights in force on {date}")
        return self.steps[i][1]


def normalise(weights):
    total = fsum(weights.values())
    if not total > 0:
        raise ValueError("weights must have a positive total")
    return {c: w / total for c, w in weights.items()}


def daily_contributions(rates, schedule):
    """For each date after the first: {currency: 100 x weight x log move}."""
    out = []
    for t in range(1, len(rates.dates)):
        day = {}
        for currency, weight in schedule.on(rates.dates[t]).items():
            if weight == 0:
                continue
            if currency not in rates.table:
                raise ValueError(f"no rates for {currency}")
            before, now = rates.table[currency][t - 1], rates.table[currency][t]
            if before is None or now is None:
                raise ValueError(f"{currency}: no rate for {rates.dates[t - 1]} or {rates.dates[t]}")
            day[currency] = 100 * weight * log(now / before)
        out.append(day)
    return out


def levels(contributions, base=100.0):
    """Chain daily contributions into index levels, starting at `base`."""
    out, total = [base], 0.0
    for day in contributions:
        total += fsum(day.values())
        out.append(base * exp(total / 100))
    return out


def nominal_index(rates, schedule, base=100.0):
    return levels(daily_contributions(rates, schedule), base)


def period_contributions(contributions, start, end):
    """Contributions from date index `start` to `end`, scaled to add up to the % change."""
    totals = {}
    for day in contributions[start:end]:
        for currency, value in day.items():
            totals.setdefault(currency, []).append(value)
    totals = {c: fsum(v) for c, v in totals.items()}
    logged = fsum(totals.values())
    change = 100 * (exp(logged / 100) - 1)
    scale = change / logged if abs(logged) > 1e-12 else 1.0
    return {c: v * scale for c, v in totals.items()}, change


def breadth(rates, weights, start, end):
    """Share of weight, in %, against which the dollar rose. Unchanged counts half.

    A currency whose rate began after `start` is left out, and the other weights are rescaled.
    """
    score, unrated = [], unrated_at(rates, weights, start)
    for currency, weight in weights.items():
        if weight == 0 or currency in unrated:
            continue
        before, now = rates.table[currency][start], rates.table[currency][end]
        if now is None:
            raise ValueError(f"{currency}: no rate for {rates.dates[end]}")
        score.append(weight * (1 if now > before else 0.5 if now == before else 0))
    return 100 * fsum(score) / fsum(w for c, w in weights.items() if c not in unrated)


def unrated_at(rates, weights, i):
    """Weighted currencies with no rate yet on that date."""
    return sorted(c for c, w in weights.items() if w and rates.table[c][i] is None)


def months_before(date, months):
    """The same day `months` earlier, or that month's last day if it is shorter."""
    year, month, day = map(int, date.split("-"))
    year, month = divmod(year * 12 + month - 1 - months, 12)
    return f"{year}-{month + 1:02d}-{min(day, calendar.monthrange(year, month + 1)[1]):02d}"


def period_start(dates, end, period):
    """Index of the last rate on or before the start of the period ending at index `end`; -1 if there is none."""
    if period == "1W":
        begin = (datetime.date.fromisoformat(dates[end]) - datetime.timedelta(days=7)).isoformat()
    else:
        begin = months_before(dates[end], PERIODS[period])
    return bisect_right(dates, begin) - 1


def period_starts(dates):
    """Index of the last rate on or before the start of each period."""
    last = len(dates) - 1
    return {"1D": last - 1, **{name: max(0, period_start(dates, last, name)) for name in ("1W", *PERIODS)}, "All": 0}


def move_sizes(dates, index, period):
    """{position: size of the move over the period ending there}, as an absolute log change x 100."""
    starts = ((end, period_start(dates, end, period)) for end in range(len(dates)))
    return {end: 100 * abs(log(index[end] / index[start])) for end, start in starts if start >= 0}


def smaller_moves(dates, index, period):
    """(% of earlier moves over the same length of time that were smaller than the latest, how many there were)."""
    *earlier, latest = move_sizes(dates, index, period).values()
    return 100 * sum(size < latest for size in earlier) / len(earlier), len(earlier)
