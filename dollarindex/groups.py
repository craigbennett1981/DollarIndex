"""Risk-sensitive, safe-haven and managed currencies. Rule: docs/index-spec.md, "Currency groups".

The groups are worked out once a year and stored in data/inputs/groups.csv, because the VIX is not
republished here. The daily build only reads that file.
"""
from bisect import bisect_right
from math import exp, fsum, log, sqrt

from .calc import daily_contributions
from .fred import differences, weekly_average, weeks
from .headline import correlation

FLOATING = ("floating", "free floating")  # as the IMF names them
RISK, HAVEN, NEITHER, MANAGED = "risk-sensitive", "safe haven", "neither", "managed or unclassified"
GROUPS = (RISK, HAVEN, NEITHER, MANAGED)
UNCLASSIFIED = {"TWD"}  # Taiwan is not an IMF member, so the IMF's reports do not cover it
YEARS, LIMIT, FEWEST = 10, 2.0, 100


def edition_known(rows, review):
    """The newest IMF report published by 31 July of the review year.

    The first report we hold came out on 8 October 2010, after the first review but before the
    index's first day, so the 2010 review uses it.
    """
    known = [r for r in rows if r["published"] <= f"{review}-07-31"]
    return max(int(r["edition"]) for r in known) if known else min(int(r["edition"]) for r in rows)


def regimes_known(rows, review):
    """{currency: regime} from that report."""
    newest = edition_known(rows, review)
    return {r["currency"]: r["regime"] for r in rows if int(r["edition"]) == newest}


def window(daily, review):
    """The ten years to 31 July of the review year."""
    return {d: v for d, v in daily.items() if f"{review - YEARS}-08-01" <= d <= f"{review}-07-31"}


def weekly_changes(daily):
    """Changes in the log of weekly averages, in percent. Empty without two full weeks."""
    if not daily:
        return {}
    return differences({d: 100 * log(v) for d, v in weekly_average(daily).items()}, weeks)


def link(rate, vix, review):
    """(t statistic, weeks) for the dollar's weekly moves against a currency and the VIX's."""
    a, b = (weekly_changes(window(x, review)) for x in (rate, vix))
    common = sorted(set(a) & set(b))
    if len(common) < FEWEST:
        return None, len(common)
    r = correlation([a[d] for d in common], [b[d] for d in common])
    return r * sqrt((len(common) - 2) / (1 - r * r)), len(common)


def assign(schedule, rates, vix, regimes):
    """[(review, currency, group, t or None, weeks)] for every member at every review."""
    out = []
    series = {c: {d: v for d, v in zip(rates.dates, values) if v is not None} for c, values in rates.table.items()}
    for date, held in schedule.steps:
        review = int(date[:4])
        known = regimes_known(regimes, review)
        missing = sorted(set(held) - set(known) - UNCLASSIFIED)
        if missing:
            raise ValueError(f"no IMF classification for {', '.join(missing)} at the {review} review")
        for currency in sorted(held):
            t, count = link(series[currency], vix, review)
            if known.get(currency) not in FLOATING:
                group = MANAGED
            elif t is None or abs(t) < LIMIT:
                group = NEITHER
            else:
                group = RISK if t > 0 else HAVEN
            out.append((review, currency, group, t, count))
    return out


def by_review(rows):
    """{review: {currency: group}} from the stored table."""
    out = {}
    for r in rows:
        out.setdefault(int(r["review"]), {})[r["currency"]] = r["group"]
    return out


def check_members(schedule, stored, names=GROUPS):
    for date, held in schedule.steps:
        found = stored.get(int(date[:4]), {})
        if set(found) != set(held) or not set(found.values()) <= set(names):
            raise ValueError(f"the groups for {date[:4]} do not match the members; run the groups command")


def daily(rates, schedule, stored, names=GROUPS):
    """For each date after the first: {group: (contribution to the headline, group weight)}.

    Dividing the first by the second gives the dollar's log move against the group.
    """
    check_members(schedule, stored, names)
    out = []
    for date, parts in zip(rates.dates[1:], daily_contributions(rates, schedule)):
        start = schedule.starts[bisect_right(schedule.starts, date) - 1]
        group, held = stored[int(start[:4])], schedule.on(date)
        out.append({g: (fsum(v for c, v in parts.items() if group[c] == g),
                        fsum(w for c, w in held.items() if group[c] == g))
                    for g in names if g in group.values()})
    return out


def levels(days, group, base=100.0):
    """The group's index. None on days it has no members; it resumes from its last level."""
    out, total = [base], 0.0
    for day in days:
        if group in day:
            total += day[group][0] / day[group][1]
            out.append(base * exp(total / 100))
        else:
            out.append(None)
    return out


def period(days, start, names=GROUPS):
    """{group: (dollar's % change against it, points added to the headline's % change)} since `start`.

    The change is None if the group was empty on any day of the period.
    """
    logged = {g: [d[g][0] for d in days[start:] if g in d] for g in names}
    whole = fsum(v for values in logged.values() for v in values)
    scale = 100 * (exp(whole / 100) - 1) / whole if abs(whole) > 1e-12 else 1.0
    out = {}
    for g, values in logged.items():
        if values:
            move = fsum(d[g][0] / d[g][1] for d in days[start:] if g in d)
            out[g] = (100 * (exp(move / 100) - 1) if len(values) == len(days) - start else None, scale * fsum(values))
    return out
