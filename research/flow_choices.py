"""How much the capital-flow line depends on choices about the data. Run: python3 research/flow_choices.py"""
import os
import sys
from math import log

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from dollarindex import __main__ as cli
from dollarindex import calc, headline

held = cli.load_inputs()
options = ("no custody centres", "no dollar claims", "debt by location", "equity by location")
cases = {"main version": headline.capital_flows(held), **{o: headline.capital_flows(held, (o,)) for o in options},
         "trade weights": headline.schedule(held)}
rates = cli.before(cli.load_rates(cases), cli.BASE_DATE)
levels = {n: calc.nominal_index(rates, s) for n, s in cases.items()}
main = levels["main version"]
for name, line in levels.items():
    gaps = [abs(100 * log(a / b)) for a, b in zip(line, main)]
    worst = max(range(len(gaps)), key=gaps.__getitem__)
    print(f"{name:20} level {line[-1]:.1f}, largest gap {gaps[worst]:.1f} on {rates.dates[worst]}, "
          f"euro {100 * cases[name].steps[-1][1]['EUR']:.1f}%")
now, trade = cases["main version"].steps[-1][1], cases["trade weights"].steps[-1][1]
print("weights, capital flows then trade:",
      ", ".join(f"{c} {100 * now[c]:.1f}/{100 * trade[c]:.1f}" for c in sorted(now, key=lambda c: -now[c])))
a, b = levels["main version"], levels["trade weights"]
yearly = [x - y for x, y in zip(headline.changes(a, 250), headline.changes(b, 250))]
print(f"250-day changes against the headline: average difference {sum(map(abs, yearly)) / len(yearly):.2f}, "
      f"from {min(yearly):+.2f} to {max(yearly):+.2f}")
print(f"correlation with the headline: 21-day {headline.correlation(headline.changes(a, 21), headline.changes(b, 21)):.3f}")
for label, days in cli.calc.period_starts(rates.dates).items():
    print(f"  {label}: capital flows {100 * (a[-1] / a[days] - 1):+.2f}%, headline {100 * (b[-1] / b[days] - 1):+.2f}%")
