"""Does the index show the Fed's broad index before the Fed publishes it? See "Does it get there sooner?" in
docs/index-spec.md, which fixed these rules before the first run.

python3 research/sooner.py simulate   could the test pass, and would it fail a bad index? Uses no Fed values
python3 research/sooner.py history    February 2019 to 18 December 2026, on the version named in VERSION
python3 research/sooner.py live       values published since launch, read from this repository's git history
"""
import csv
import datetime
import io
import os
import random
import subprocess
import sys
from bisect import bisect_left, bisect_right
from math import fsum, log, sqrt
from multiprocessing import Pool

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, ROOT)
from dollarindex import ecb, fred
from dollarindex.__main__ import to_csv

VERSION = "e2b273a"  # the commit whose published index and rates the history test uses: spec v1.6, 23 currencies
FIRST_RELEASE, LAST_DAY = "2019-02-05", "2026-12-18"
LAUNCH, LIVE_WEEKS = "2026-12-28", 26
REBASED, FACTOR = "2019-06-24", 1.014163  # the Fed moved its base period and gave this factor
DXY = {"EUR": 0.576, "JPY": 0.136, "GBP": 0.119, "CAD": 0.091, "SEK": 0.042, "CHF": 0.036}
CLEAR, BLOCK, SEED = 0.5, 4, 1
DAYS = ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday")
MARKS = {
    "error against no change, % lower": 50, "the same, lower bound": 40,
    "error against scaled DXY, % lower": 20, "the same, lower bound ": 10,
    "weekdays with a smaller error than both": 5,
    "right direction on clear moves, %": 90,
}
LIVE_MARKS = dict(zip(MARKS, (40, 25, 10, 0, 4, 85)))  # looser, because half a year is a small sample


def weekday(date):
    return datetime.date.fromisoformat(date).weekday()


def git(*arguments):
    return subprocess.run(["git", "-C", ROOT, *arguments], check=True, capture_output=True, encoding="utf-8").stdout


def published(commit):
    """Our index and a DXY recreated from the same ECB rates, as logs times 100, from the files in one commit."""
    rows = csv.DictReader(io.StringIO(git("show", f"{commit}:site/data/series.csv")))
    ours = {r["date"]: 100 * log(float(r["dollar"])) for r in rows if r["dollar"]}
    rates = ecb.per_dollar(ecb.parse(git("show", f"{commit}:data/ecb/eurofxref-hist.csv")), DXY).filled()
    dxy = {d: 100 * fsum(w * log(rates.table[c][i]) for c, w in DXY.items())
           for i, d in enumerate(rates.dates) if d in ours}
    return ours, dxy


def logs(series):
    return {d: 100 * log(v) for d, v in series.items()}


def slopes(dxy, fed):
    """{date: slope of the Fed's 5-day changes on the DXY's, using data up to that date only}."""
    days, out, xy, xx = sorted(set(dxy) & set(fed)), {}, 0.0, 0.0
    for a, b in zip(days, days[5:]):
        x, y = dxy[b] - dxy[a], fed[b] - fed[a]
        xy, xx = xy + x * y, xx + x * x
        out[b] = xy / xx
    return out


def row(day, anchor, week, actual, ours, dxy, slope):
    return {"day": day, "week": week, "actual": actual, "ours": ours[day] - ours[anchor],
            "none": 0.0, "dxy": slope * (dxy[day] - dxy[anchor]), "raw dxy": dxy[day] - dxy[anchor]}


def history(ours, dxy, fed, prints, as_printed):
    """One forecast per ECB working day: the Fed's move from its last public value to that day."""
    releases = sorted({r for r, _, _ in prints})
    last, first = {}, {}
    for release, date, value in prints:
        last[release] = max(date, last.get(release, ""))
        first.setdefault(date, (release, value))
    slope, common, out = slopes(dxy, fed), sorted(set(ours) & set(fed)), []
    for day in common:
        if not FIRST_RELEASE < day <= LAST_DAY or day not in first:
            continue
        release = releases[bisect_left(releases, day) - 1]  # published on an earlier day
        anchor = common[bisect_right(common, last[release]) - 1]
        actual = fed[day] - fed[anchor]
        if as_printed:
            _, known = max((r, v) for r, d, v in prints if d == anchor and r <= release)
            target, value = first[day]
            actual = 100 * log(value / (known * (FACTOR if release < REBASED <= target else 1)))
        out.append(row(day, anchor, first[day][0], actual, ours, dxy, slope[anchor]))
    return out


def live():
    """Forecasts as published: the first commit holding each new day, scored by the first holding the Fed's value."""
    out, waiting, newest = [], [], None
    for commit in git("log", "--reverse", "--format=%H", "--", "site/data/series.csv", "data/fed/broad-index.csv").split():
        try:
            fed = logs(fred.parse(git("show", f"{commit}:data/fed/broad-index.csv")))
        except subprocess.CalledProcessError:
            continue
        for item in [w for w in waiting if max(fed) >= w[0]]:
            waiting.remove(item)
            day, anchor, before, ours, dxy, slope = item
            if day in fed:
                out.append(row(day, anchor, max(fed), fed[day] - before, ours, dxy, slope))
        ours, dxy = published(commit)
        day = max(ours)
        if day >= LAUNCH and day != newest and day > max(fed):
            anchor = max(set(ours) & set(fed))
            waiting.append((day, anchor, fed[anchor], ours, dxy, slopes(dxy, fed)[anchor]))
        newest = day
    return sorted(out, key=lambda r: r["day"])


def rmse(rows, name):
    return sqrt(fsum((r["actual"] - r[name]) ** 2 for r in rows) / len(rows))


def lower_bound(rows, name, draws):
    """5th percentile of the reduction in error, drawing runs of four release weeks with replacement."""
    weeks = {}
    for r in rows:
        a, b = weeks.get(r["week"], (0, 0))
        weeks[r["week"]] = a + (r["actual"] - r["ours"]) ** 2, b + (r["actual"] - r[name]) ** 2
    sums = [weeks[w] for w in sorted(weeks)]
    n, rnd, found = len(sums), random.Random(SEED), []
    runs = [tuple(map(fsum, zip(*(sums[(i + k) % n] for k in range(BLOCK))))) for i in range(n)]
    for _ in range(draws):
        chosen = rnd.choices(runs, k=round(n / BLOCK))
        found.append(100 - 100 * sqrt(fsum(c[0] for c in chosen) / fsum(c[1] for c in chosen)))
    return sorted(found)[round(draws * 0.05)]


def score(rows, draws=2000):
    ours = rmse(rows, "ours")
    by_day = [[r for r in rows if weekday(r["day"]) == i] for i in range(5)]
    clear = [r for r in rows if abs(r["actual"]) >= CLEAR]
    values = (100 - 100 * ours / rmse(rows, "none"), lower_bound(rows, "none", draws),
              100 - 100 * ours / rmse(rows, "dxy"), lower_bound(rows, "dxy", draws),
              sum(bool(d) and rmse(d, "ours") < min(rmse(d, "none"), rmse(d, "dxy")) for d in by_day),
              100 * sum(r["actual"] * r["ours"] > 0 for r in clear) / max(len(clear), 1))
    return dict(zip(MARKS, values))


def passes(result, marks):
    return all(result[name] >= mark for name, mark in marks.items())


def report(rows, label, marks=MARKS):
    result = score(rows)
    print(f"\n{label}: {len(rows)} days, {len({r['week'] for r in rows})} Fed releases, "
          f"{rows[0]['day']} to {rows[-1]['day']}")
    for name, value in result.items():
        print(f"  {'pass' if value >= marks[name] else 'FAIL'}  {name.strip()}: {value:.1f} (at least {marks[name]})")
    print("  RMSE:", ", ".join(f"{n} {rmse(rows, n):.3f}" for n in ("ours", "none", "dxy", "raw dxy")))
    for i, name in enumerate(DAYS):
        some = [r for r in rows if weekday(r["day"]) == i]
        if some:
            print(f"  {name}: " + ", ".join(f"{n} {rmse(some, n):.3f}" for n in ("ours", "none", "dxy")))
    errors = sorted(abs(r["actual"] - r["ours"]) for r in rows)
    print(f"  our error: half within {errors[len(errors) // 2]:.2f}, nine in ten within "
          f"{errors[int(len(errors) * 0.9)]:.2f}, largest {errors[-1]:.2f}")
    print("  ", "PASS" if passes(result, marks) else "FAIL")
    return passes(result, marks)


def invent(days, truth, noise, rnd):
    """Fed values with daily gaps that do not build up (0.20 points on average between two days) and a slow drift."""
    fed, drift = {}, 0.0
    for day in days:
        drift += rnd.gauss(0, 0.0155)
        tail = sqrt(3 / 5) * rnd.gauss(0, 1) / sqrt(rnd.gammavariate(2.5, 0.4))  # t with 5 degrees of freedom
        fed[day] = truth[day] + drift + noise * 0.177 * tail
    return fed


CASES = {"the Fed follows our index": ("ours", 1), "the same, gaps 1.5 times as large": ("ours", 1.5),
         "the Fed follows a scaled DXY": ("dxy", 1), "the Fed moves on its own": ("alone", 1)}
TESTS = ((None, MARKS), (13, LIVE_MARKS), (26, LIVE_MARKS), (52, LIVE_MARKS))


def simulated(job):
    """Which marks one made-up history meets, over each length of test."""
    case, seed, prints, ours, dxy = job
    kind, noise = CASES[case]
    rnd, days = random.Random(seed), sorted(ours)
    truth, level = ours, 0.0
    if kind == "dxy":
        truth = {d: 0.7 * v for d, v in dxy.items()}
    elif kind == "alone":
        truth = {}
        for day in days:
            level += rnd.gauss(0, 0.33)
            truth[day] = level
    rows = history(ours, dxy, invent(days, truth, noise, rnd), prints, False)
    weeks, out = sorted({r["week"] for r in rows}), []
    for length, marks in TESTS:
        start = rnd.randrange(len(weeks) - length) if length else 0
        chosen = set(weeks[start:start + length] if length else weeks)
        result = score([r for r in rows if r["week"] in chosen], 300)
        out.append([result[name] >= mark for name, mark in marks.items()] + [passes(result, marks)])
    return out


def simulate(prints, runs=300):
    """Invent the Fed's values, with gaps of the size already published in the spec, and count the passes."""
    ours, dxy = published(VERSION)
    with Pool() as pool:
        for case in CASES:
            done = pool.map(simulated, [(case, seed, prints, ours, dxy) for seed in range(runs)], 10)
            print(case)
            for i, (length, _) in enumerate(TESTS):
                share = [100 * fsum(run[i][k] for run in done) / runs for k in range(len(MARKS) + 1)]
                print(f"  {f'{length} releases, live marks' if length else 'all releases, history marks'}: passes {share[-1]:.0f}%; each mark "
                      + ", ".join(f"{s:.0f}%" for s in share[:-1]), flush=True)


def main(command):
    with open(os.path.join(ROOT, "data", "fed", "h10-first-prints.csv"), newline="") as file:
        prints = [(r["release"], r["date"], float(r["value"])) for r in csv.DictReader(file)]
    if command == "simulate":
        return simulate(prints)
    if command == "live":
        rows = live()
        weeks = sorted({r["week"] for r in rows})[:LIVE_WEEKS]
        if len(weeks) < LIVE_WEEKS:
            return print(f"{len(weeks)} of {LIVE_WEEKS} Fed releases so far; no result until all are in")
        return report([r for r in rows if r["week"] in weeks], "Since launch", LIVE_MARKS)
    ours, dxy = published(VERSION)
    fed = logs(fred.parse(git("show", f"{VERSION}:data/fed/broad-index.csv")))
    results = [report(history(ours, dxy, fed, prints, printed), label) for printed, label in
               ((False, "The Fed's values as they stand today"), (True, "The Fed's values as first printed"))]
    rows = []
    for printed, label in ((False, "today"), (True, "first printed")):
        some = history(ours, dxy, fed, prints, printed)
        worst = max(some, key=lambda r: abs(r["actual"] - r["ours"]))
        errors = sorted(abs(r["actual"] - r["ours"]) for r in some)
        found = {**{f"rmse, {n}": rmse(some, n) for n in ("ours", "none", "dxy")}, "median error": errors[len(errors) // 2],
                 "largest error": errors[-1]}
        shared = [label, some[0]["day"], some[-1]["day"]]
        rows += [[*shared, n.strip() + (" against DXY" if n.endswith(" ") else ""), f"{v:.4f}", MARKS[n], v >= MARKS[n], ""]
                 for n, v in score(some).items()]
        rows += [[*shared, n, f"{v:.4f}", "", "", worst["day"] if n == "largest error" else ""] for n, v in found.items()]
    ecb.write_atomic(os.path.join(ROOT, "data", "validation", "sooner.csv"),
                     to_csv(["fed_values", "first", "last", "measure", "result", "at_least", "passes", "on"], rows))
    print("\nHistory test:", "PASS" if all(results) else "FAIL")


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in ("simulate", "history", "live"):
        sys.exit(__doc__)
    main(sys.argv[1])
