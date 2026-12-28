"""Do rates averaged over the New York day follow the Fed's daily moves better than the ECB's? See "Would New York
rates match daily moves better?" in docs/index-spec.md, which fixed these rules before the first run.

python3 research/new_york.py simulate   could the test pass, and would it fail rates that are no better? Made-up data
python3 research/new_york.py compare    the comparison, 1 May 2017 to 18 December 2026

The published index has used these rates since. This keeps the comparison as it was run.
"""
import csv
import io
import os
import random
import sys
import urllib.request
from math import exp, fsum, log, sqrt
from multiprocessing import Pool

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "research"))
import sooner
from dollarindex import ecb, headline
from dollarindex.__main__ import before, cached, fed_weights, load_fed, load_rates, load_schedules, path, to_csv

FIRST, LAST = "2017-05-01", "2026-12-18"
FILE = "bank-of-canada.csv"
URL = f"https://www.bankofcanada.ca/valet/observations/group/FX_RATES_DAILY/csv?start_date={FIRST}&end_date={LAST}"
TOO_COARSE = {"IDR"}  # published as 0.000078: two figures, so one step is over 1%
CLEAR, BLOCK, DRAWS, SEED = 0.25, 21, 2000, 1
# measure: (limit, whether the result must be at least the limit rather than at most)
DAILY = {
    "daily correlation": (0.85, True),
    "gain in daily correlation": (0.10, True),
    "the same, lower bound": (0.05, True),
    "daily error, % lower": (25, True),
    "daily error, lower bound": (15, True),
    "opposite direction on clear days, %": (10, False),
    "years with a higher daily correlation, %": (100, True),
}
LONGER = {"gain in 5-day correlation": (0, True), "gain in 21-day correlation": (0, True), **headline.PASS_MARKS}
SWITCH = {"21-day error, % lower": (10, True), "21-day error, lower bound": (0, True)}


def download(url):
    request = urllib.request.Request(url, headers={"User-Agent": "dollarindex"})
    with urllib.request.urlopen(request, timeout=60) as response:
        return response.read()


def parse(text):
    """{date: {currency: units per US dollar}}. The Bank quotes Canadian dollars per unit."""
    out = {}
    for row in csv.DictReader(io.StringIO(text[text.index('"OBSERVATIONS"') + len('"OBSERVATIONS"'):].lstrip())):
        cad = float(row["FXUSDCAD"])
        rates = {k[2:5]: cad / float(v) for k, v in row.items() if k.startswith("FX") and v and k != "FXUSDCAD"}
        out[row["date"]] = {**rates, "CAD": cad}
    return out


def index(dates, schedule, now, bank=None, only=None):
    """Log index times 100 on `dates`. A move uses the Bank's rates only if it has both of them, so a change
    of source is never counted as a move. `only` keeps those currencies and rescales their weights."""
    out, level = {dates[0]: 0.0}, 0.0
    for a, b in zip(dates, dates[1:]):
        held = {c: w for c, w in schedule.on(b).items() if only is None or c in only}
        total = fsum(held.values())
        for c, w in held.items():
            source = now
            if bank and c not in TOO_COARSE and c in bank[a] and c in bank[b]:
                source = bank
            level += 100 * w / total * log(source[b][c] / source[a][c])
        out[b] = level
    return out


def moves(series, days=1):
    return [b - a for a, b in zip(series, series[days:])]


def rmse(a, b):
    return sqrt(fsum((x - y) ** 2 for x, y in zip(a, b)) / len(a))


def lower_bounds(now, bank, fed, days, draws):
    """5th percentiles of the gain in correlation and the cut in error (%), redrawing runs of 21 days in pairs."""
    n, rnd = len(fed), random.Random(SEED)
    rows = [(1, x, y, z, x * x, y * y, z * z, x * z, y * z, (x - z) ** 2, (y - z) ** 2) for x, y, z in zip(now, bank, fed)]
    length = max(BLOCK, 2 * days)
    runs, window = [], [fsum(r[k] for r in rows[:length]) for k in range(11)]
    for i in range(n):
        runs.append(tuple(window))
        window = [w - o + e for w, o, e in zip(window, rows[i], rows[(i + length) % n])]
    gains, cuts = [], []
    for _ in range(draws):
        m, x, y, z, xx, yy, zz, xz, yz, ex, ey = map(sum, zip(*rnd.choices(runs, k=round(n / length))))
        spread = m * zz - z * z
        gains.append((m * yz - y * z) / sqrt((m * yy - y * y) * spread) - (m * xz - x * z) / sqrt((m * xx - x * x) * spread))
        cuts.append(100 - 100 * sqrt(ey / ex))
    return sorted(gains)[round(draws * 0.05)], sorted(cuts)[round(draws * 0.05)]


def score(dates, now, bank, fed, draws=DRAWS):
    """All measures for one pair of series against the Fed's, each {date: log times 100}."""
    lines = [[s[d] for d in dates] for s in (now, bank, fed)]
    n1, b1, f1 = (moves(s) for s in lines)
    n5, b5, f5 = (moves(s, 5) for s in lines)
    n21, b21, f21 = (moves(s, 21) for s in lines)
    r = headline.correlation
    gain, cut = lower_bounds(n1, b1, f1, 1, draws)
    clear = [(x, y) for x, y in zip(b1, f1) if abs(y) >= CLEAR]
    years, better = sorted({d[:4] for d in dates[1:]}), 0
    for year in years:
        at = [i for i, d in enumerate(dates[1:]) if d[:4] == year]
        a, b, f = ([s[i] for i in at] for s in (n1, b1, f1))
        better += r(b, f) > r(a, f)
    return {
        "daily correlation": r(b1, f1), "gain in daily correlation": r(b1, f1) - r(n1, f1), "the same, lower bound": gain,
        "daily error, % lower": 100 - 100 * rmse(b1, f1) / rmse(n1, f1), "daily error, lower bound": cut,
        "opposite direction on clear days, %": 100 * sum(x * y < 0 for x, y in clear) / len(clear),
        "years with a higher daily correlation, %": 100 * better / len(years),
        "gain in 5-day correlation": r(b5, f5) - r(n5, f5), "gain in 21-day correlation": r(b21, f21) - r(n21, f21),
        **headline.tracking({d: exp(v / 100) for d, v in bank.items()}, {d: exp(v / 100) for d, v in fed.items()}),
        "21-day error, % lower": 100 - 100 * rmse(b21, f21) / rmse(n21, f21),
        "21-day error, lower bound": lower_bounds(n21, b21, f21, 21, draws)[1],
    }


def good(measure, value):
    limit, at_least = {**DAILY, **LONGER, **SWITCH}[measure]
    return value >= limit if at_least else value <= limit


def verdict(found):
    """The three possible answers, fixed in the spec."""
    if not all(good(m, found[m]) for m in {**DAILY, **LONGER}):
        return "leave"
    return "switch" if all(good(m, found[m]) for m in SWITCH) else "second figure"


# Made-up worlds, each giving the ECB's rates the daily correlation of 0.69 already measured: share of a day's variance
# from 8 am to noon and from noon to 4 pm in New York; size of a passing daily gap that has nothing to do with
# the hour, against a day's move; whether the Bank's rate is an average of the day, or one reading at 4 pm.
CASES = {
    "the hour explains all of the gap": (0.31, 0.15, 0.0, True),
    "the same, with busier afternoons": (0.31, 0.31, 0.0, True),
    "the hour explains about half of the gap": (0.15, 0.10, 0.51, True),
    "the Bank's rates are as far from noon as the ECB's": (0.31, 0.31, 0.0, False),
}


def simulated(job):
    """One made-up history. The ECB's rate is read at 8 am, the Fed's at noon; the Bank's is the mean of 8 am to 4 pm."""
    case, seed, dates = job
    morning, afternoon, other, average = CASES[case]
    rnd, step, size = random.Random(f"{case} {seed}"), 8, 0.3
    now, bank, fed, level, volatility = {}, {}, {}, 0.0, 0.0
    for d in dates:
        volatility = 0.98 * volatility + rnd.gauss(0, 0.07)
        day = size * exp(volatility)
        level += rnd.gauss(0, day * sqrt(1 - morning - afternoon))
        start, seen = level, [level]
        for i in range(2 * step):
            level += rnd.gauss(0, day * sqrt((morning if i < step else afternoon) / step))
            seen.append(level)
        gap = rnd.gauss(0, other * day)
        reading = fsum(seen) / len(seen) if average else level
        now[d], fed[d] = start + gap, seen[step]
        bank[d] = 0.92 * reading + 0.08 * start + gap  # about 8% of the weight has no rate from the Bank
    found = score(dates, now, bank, fed, 200)
    return verdict(found), {m: good(m, found[m]) for m in found}, found


def simulate(dates, runs=300):
    with Pool() as pool:
        for case in CASES:
            done = pool.map(simulated, [(case, seed, dates) for seed in range(runs)], 5)
            share = {v: 100 * sum(d[0] == v for d in done) / runs for v in ("switch", "second figure", "leave")}
            ecb_r = fsum(d[2]["daily correlation"] - d[2]["gain in daily correlation"] for d in done) / runs
            print(f"{case}: " + ", ".join(f"{k} {v:.0f}%" for k, v in share.items())
                  + f"; mean daily correlation, ECB {ecb_r:.2f}")
            for m in done[0][1]:
                print(f"    {100 * sum(d[1][m] for d in done) / runs:4.0f}%  {m} (mean {fsum(d[2][m] for d in done) / runs:.3f})", flush=True)


def shared_dates(bank, rates, fed):
    return [d for d in rates.dates if FIRST <= d <= LAST and d in bank and d in fed]


def load():
    raw, _ = cached({FILE: URL}, download)
    return parse(raw[FILE].decode("utf-8-sig"))


def compare(dates, bank, rates, fed):
    now = {d: {c: v[i] for c, v in rates.table.items()} for i, d in enumerate(rates.dates)}
    schedule, theirs = load_schedules()["dollar"], fed_weights()
    held = {c for d in dates[1:] for c in schedule.on(d)}
    always = {c for c in held if c not in TOO_COARSE and all(c in bank[d] for d in dates)}
    target = {d: 100 * log(fed[d]) for d in dates}
    pairs = {"our index": (schedule, None), "same currencies only": (schedule, always), "Fed's weights": (theirs, None)}
    rows = []
    for name, (weights, only) in pairs.items():
        a, b = (index(dates, weights, now, source, only) for source in (None, bank))
        ours, new = score(dates, a, a, target, 10), score(dates, a, b, target)
        judged = name == "our index"
        print(f"\n{name}, {dates[0]} to {dates[-1]}, {len(dates)} days" + ("" if judged else " (not judged)"))
        for m, value in new.items():
            shown = "" if any(w in m for w in ("gain", "lower")) else f"{ours[m]:.4f}"
            limit, at_least = {**DAILY, **LONGER, **SWITCH}[m]
            rows.append([name, dates[0], dates[-1], m, shown, f"{value:.4f}",
                         *(("at least" if at_least else "at most", limit, good(m, value)) if judged else ("", "", ""))])
            print(f"  {m:42} ECB {shown or '-':8} Bank of Canada {value:9.4f}  " + " ".join(map(str, rows[-1][6:])))
        if judged:
            print("  ANSWER:", verdict(new))
            rows.append([name, dates[0], dates[-1], "answer", "", verdict(new), "", "", ""])
    rows += early(dates, *(index(dates, schedule, now, source) for source in (None, bank)), target)
    ecb.write_atomic(path("validation", "new-york.csv"),
                     to_csv(["index", "first", "last", "measure", "ecb", "bank_of_canada", "rule", "limit", "passes"], rows))


def early(dates, now, bank, fed):
    """Not judged: error in predicting the Fed's unpublished value for the same day, by the rules of sooner.py."""
    with open(path("fed", "h10-first-prints.csv"), newline="") as file:
        prints = [(r["release"], r["date"], float(r["value"])) for r in csv.DictReader(file)]
    _, dxy = sooner.published(sooner.VERSION)
    found = [sooner.rmse(sooner.history(s, {d: dxy[d] for d in dates}, fed, prints, False), "ours") for s in (now, bank)]
    print(f"\nerror predicting the Fed's unpublished value (not judged): ECB {found[0]:.3f}, Bank of Canada {found[1]:.3f}")
    return [["our index", sooner.FIRST_RELEASE, dates[-1], "error predicting the Fed's unpublished value",
             *(f"{v:.4f}" for v in found), "", "", ""]]


def main(command):
    bank, fed = load(), load_fed()
    rates = before(load_rates({"dollar": load_schedules()["dollar"], "fed": fed_weights()}, new_york=False), FIRST)
    dates = shared_dates(bank, rates, fed)
    if command == "simulate":
        return simulate(dates)
    compare(dates, bank, rates, fed)


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in ("simulate", "compare"):
        sys.exit(__doc__)
    main(sys.argv[1])
