"""How the dollar moved against each group when the VIX moved. See "Currency groups" in docs/index-spec.md.

Each week uses the groups and weights then in force, which were set from earlier data only.
Needs data/raw/VIXCLS.csv, from `python3 -m dollarindex groups`. Run: python3 research/group_record.py
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from dollarindex import __main__ as cli
from dollarindex import calc, fred, groups, headline

schedule = headline.schedule(cli.load_inputs())
stored = groups.by_review(cli.table(cli.path("inputs", "groups.csv")))
rates = cli.before(cli.load_rates({"dollar": schedule}), cli.BASE_DATE)
days = groups.daily(rates, schedule, stored)
vix = groups.weekly_changes(fred.parse(cli.read(cli.path("raw", "VIXCLS.csv"))))
lines = {"headline": calc.nominal_index(rates, schedule),
         **{g: groups.levels(days, g) for g in groups.GROUPS if g != groups.NEITHER}}
moves = {n: groups.weekly_changes(dict(zip(rates.dates, line))) for n, line in lines.items()}
weeks = sorted(set(vix) & set(moves["headline"]))
print(f"{len(weeks)} weeks, {weeks[0]} to {weeks[-1]}")
for label, chosen in (("all", weeks), ("to 2018", [w for w in weeks if w < "2019"]), ("from 2019", [w for w in weeks if w >= "2019"])):
    worst = sorted(chosen, key=vix.get)[-(len(chosen) // 10):]
    print(f"{label}: worst tenth is {len(worst)} weeks")
    for name, series in moves.items():
        r = headline.correlation([series[w] for w in chosen], [vix[w] for w in chosen])
        print(f"  {name:25} correlation {r:+.2f}, average move in the worst tenth {sum(series[w] for w in worst) / len(worst):+.2f}%")
    risk, haven = moves[groups.RISK], moves[groups.HAVEN]
    print(f"  opposite directions: {100 * sum(risk[w] * haven[w] < 0 for w in chosen) / len(chosen):.0f}% of all weeks, "
          f"{100 * sum(risk[w] * haven[w] < 0 for w in worst) / len(worst):.0f}% of the worst tenth")
