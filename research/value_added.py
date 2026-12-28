"""How different would the index be if US trade were counted where value is made? See "What if trade were counted
where value is made?" in docs/index-spec.md, which fixed these rules before the data was downloaded.

python3 research/value_added.py fetch     get the OECD's figures and store a small table of them
python3 research/value_added.py compare   the comparison
"""
import csv
import io
import os
import sys
import urllib.request
from math import fsum, log

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, ROOT)
from dollarindex import __main__ as cli
from dollarindex import calc, headline
from dollarindex.countries import EURO, OWN, currency

TABLE = os.path.join(ROOT, "data", "value-added", "oecd-tiva-2026.csv")
URL = ("https://sdmx.oecd.org/sti-public/rest/data/OECD.STI.PIE,DSD_TIVA_MAINLV@DF_MAINLV,1.2/"
       "IMGR+EXGR+DFD_FVA+FFD_DVA.USA._T+B05_06+C19..USD.A?startPeriod=2009&endPeriod=2024&format=csvfile")
ISO = {
    "austria": "AUT", "belgium": "BEL", "finland": "FIN", "france": "FRA", "germany": "DEU", "greece": "GRC",
    "ireland": "IRL", "italy": "ITA", "luxembourg": "LUX", "netherlands": "NLD", "portugal": "PRT", "spain": "ESP",
    "slovenia": "SVN", "cyprus": "CYP", "malta": "MLT", "slovakia": "SVK", "estonia": "EST", "latvia": "LVA",
    "lithuania": "LTU", "croatia": "HRV", "bulgaria": "BGR", "australia": "AUS", "brazil": "BRA", "canada": "CAN",
    "china": "CHN", "czech republic": "CZE", "denmark": "DNK", "hong kong": "HKG", "hungary": "HUN",
    "iceland": "ISL", "india": "IND", "indonesia": "IDN", "israel": "ISR", "japan": "JPN", "malaysia": "MYS",
    "mexico": "MEX", "new zealand": "NZL", "norway": "NOR", "philippines": "PHL", "poland": "POL", "romania": "ROU",
    "singapore": "SGP", "south africa": "ZAF", "south korea": "KOR", "sweden": "SWE", "switzerland": "CHE",
    "thailand": "THA", "turkey": "TUR", "united kingdom": "GBR", "taiwan": "TWN", "vietnam": "VNM",
}
COLUMNS = ["gross_imports", "gross_exports", "foreign_value_in_us_demand", "us_value_in_foreign_demand"]
# column: (the OECD's measure, activities left out as energy)
PARTS = dict(zip(COLUMNS, [("IMGR", ("B05_06", "C19")), ("EXGR", ("B05_06", "C19")),
                           ("DFD_FVA", ("B05_06",)), ("FFD_DVA", ("B05_06",))]))


def reduce(text):
    """The OECD's file as rows of year, country and the four parts, in millions of dollars without energy."""
    found = {}
    for row in csv.DictReader(io.StringIO(text)):
        if row["UNIT_MULT"] != "6":
            raise ValueError("expected millions")
        key = row["MEASURE"], row["ACTIVITY"], row["COUNTERPART_AREA"], int(row["TIME_PERIOD"])
        if key in found:
            raise ValueError(f"two figures for {key}")
        found[key] = float(row["OBS_VALUE"])
    years = sorted({k[3] for k in found})
    return [[year, country] + [round(found[m, "_T", iso, year] - fsum(found[m, a, iso, year] for a in out), 3)
                               for m, out in PARTS.values()]
            for year in years for country, iso in sorted(ISO.items())]


def fetch():
    request = urllib.request.Request(URL, headers={"User-Agent": "dollarindex"})
    with urllib.request.urlopen(request, timeout=100) as response:
        rows = reduce(response.read().decode("utf-8-sig"))
    os.makedirs(os.path.dirname(TABLE), exist_ok=True)
    with open(TABLE, "w", newline="") as out:
        csv.writer(out, lineterminator="\n").writerows([["year", "country"] + COLUMNS] + rows)
    print(len(rows), "rows")


def load():
    with open(TABLE, newline="") as f:
        return {(int(r["year"]), r["country"]): {c: float(r[c]) for c in COLUMNS} for r in csv.DictReader(f)}


def gross(row):
    return row["gross_imports"] + row["gross_exports"]


def value(row):
    return row["foreign_value_in_us_demand"] + row["us_value_in_foreign_demand"]


def amounts(held, tiva, year, review, version="main", ratio_year=None):
    """{currency: trade counted where value is made}, or the gross figures behind it."""
    last = max(y for y, _ in tiva)
    ratio_year = min(ratio_year or year, last)
    totals = {}
    for country in {**EURO, **OWN}:
        name = currency(country, review)
        if not name:
            continue
        row = tiva[ratio_year, country]
        amount = {"main": lambda: headline.traded(held, year, country) * value(row) / gross(row),
                  "check": lambda: value(row), "gross": lambda: gross(row)}[version]()
        totals[name] = totals.get(name, 0) + amount
    return totals


def weights(held, tiva, members, year, review, version="main", ratio_year=None):
    totals = amounts(held, tiva, year, review, version, ratio_year)
    return calc.normalise({c: totals[c] for c in members})


def schedule(held, tiva, version="main"):
    """The headline's members and dates, with other weights."""
    return calc.Schedule([(d, weights(held, tiva, w, int(d[:4]) - 1, int(d[:4]), version))
                          for d, w in headline.schedule(held).steps])


def moved(a, b):
    """Points of weight that differ."""
    return 50 * fsum(abs(a[c] - b[c]) for c in a)


def gaps(a, b):
    return [x - y for x, y in zip(headline.changes(a, 250), headline.changes(b, 250))]


def average(values):
    return fsum(map(abs, values)) / len(values)


def compare():
    held, tiva = cli.load_inputs(), load()
    last = max(y for y, _ in tiva)
    trade = headline.schedule(held)
    lines = {"headline": trade, **{v: schedule(held, tiva, v) for v in ("main", "check", "gross")}}
    now = {n: s.steps[-1][1] for n, s in lines.items()}
    print(f"Weights at the {trade.steps[-1][0]} review, %; ratios from {last}")
    print("     headline  main  diff  check  OECD gross")
    for c in sorted(now["headline"], key=lambda c: now["headline"][c] - now["main"][c]):
        h, m = 100 * now["headline"][c], 100 * now["main"][c]
        print(f"{c} {h:8.2f} {m:6.2f} {m - h:+5.2f} {100 * now['check'][c]:6.2f} {100 * now['gross'][c]:6.2f}")
    print("points moved at each review:", ", ".join(
        f"{d[:4]} {moved(w, m):.1f}" for (d, w), (_, m) in zip(trade.steps, lines["main"].steps)))
    print(f"headline against the OECD's gross shares now: {moved(now['headline'], now['gross']):.1f} points")
    for c in ("CNY", "MXN", "VND"):
        print(c, " ".join(f"{d[:4]} {100 * w.get(c, 0):.1f}/{100 * m.get(c, 0):.1f}"
                          for (d, w), (_, m) in zip(trade.steps, lines["main"].steps)))

    print("\nCarrying old ratios forward to", last)
    members = now["headline"]
    own = weights(held, tiva, members, last, last + 1)
    plain = calc.normalise({c: headline.trade_amounts(held, last, last + 1)[c] for c in members})
    for back in range(1, 5):
        old = weights(held, tiva, members, last, last + 1, ratio_year=last - back)
        print(f"  {back} years old: {moved(old, own):.2f} points misplaced, against {moved(plain, own):.2f} moved")

    rates = cli.before(cli.load_rates(lines), cli.BASE_DATE)
    levels = {n: calc.nominal_index(rates, s) for n, s in lines.items()}
    base = levels["headline"]
    print(f"\n{'':10}{'level':>8}{'avg gap':>9}{'largest':>9}  day")
    for name, line in levels.items():
        yearly = gaps(line, base)
        i = max(range(len(yearly)), key=lambda k: abs(yearly[k]))
        print(f"{name:10}{line[-1]:8.1f}{average(yearly):9.2f}{yearly[i]:+9.2f}  {rates.dates[i + 250]}")
    print(f"check against main, average gap {average(gaps(levels['check'], levels['main'])):.2f}")
    apart = [100 * log(a / b) for a, b in zip(levels["main"], base)]
    i = max(range(len(apart)), key=lambda k: abs(apart[k]))
    print(f"levels furthest apart: {apart[i]:+.2f} on {rates.dates[i]}")
    a, b = levels["main"], base
    print("21-day correlation", round(headline.correlation(headline.changes(a, 21), headline.changes(b, 21)), 4))
    for label, day in calc.period_starts(rates.dates).items():
        print(f"  {label}: main {100 * (a[-1] / a[day] - 1):+.2f}%, headline {100 * (b[-1] / b[day] - 1):+.2f}%")
    fed = cli.load_fed()
    for name in ("headline", "main"):
        print(name, "and the Fed:", {k: round(v, 3) for k, v in
              headline.tracking(dict(zip(rates.dates, levels[name])), fed).items()})


if __name__ == "__main__":
    {"fetch": fetch, "compare": compare}[sys.argv[1]]()
