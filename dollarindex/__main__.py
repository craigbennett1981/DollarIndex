"""Commands: fetch, inputs, groups, build, check, track. Run `python3 -m dollarindex <command>`."""
import csv
import datetime
import io
import json
import os
import sys
from bisect import bisect_right
from math import isclose

from . import NAME, VERSION, calc, canada, ecb, economies, fred, groups, headline, norway, page, sources, taiwan, tradingview, weights

ROOT = os.environ.get("DOLLARINDEX_ROOT", os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BASE_DATE = "2011-02-01"
JUMP = 10.0  # percent; larger daily moves need a line in reviewed-moves.csv
NOTE = "Beta: experimental, not for decisions. It follows the Federal Reserve's method closely but is not official. Past values may change."


def path(*parts):
    return os.path.join(ROOT, "data", *parts)


def published(name):
    return os.path.join(ROOT, "site", *name.split("/"))


def read(name):
    with open(name, encoding="utf-8", newline="") as file:
        return file.read()


def table(name):
    return list(csv.DictReader(io.StringIO(read(name))))


def to_csv(header, rows):
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(header)
    writer.writerows(rows)
    return out.getvalue()


# Rates the ECB does not quote: {currency: (module, stored file, name in messages, name in revisions)}
OTHERS = {"TWD": (taiwan, "taiwan/ntd-usd.csv", "Taiwan", "Taiwan's central bank"),
          "VND": (norway, "norway/vnd-usd.csv", "Norwegian", "Norway's central bank")}
BANK = "Bank of Canada"  # not a currency: rates for most members, over the New York day, from May 2017
STORES = {**OTHERS, BANK: (canada, "canada/cad-rates.csv", "Canadian", "The Bank of Canada")}


def fetch_other(key, download, today):
    """Save new rates from another central bank. If its site cannot be reached, carry on with the stored ones."""
    module, store, name, _ = STORES[key]
    try:
        text = download()
    except OSError as error:
        print(f"warning: no new {name} rates ({error}); the last one is carried forward", file=sys.stderr)
        return False
    new, old = module.parse(text), load_other(key)
    if max(new) > today:
        raise ValueError(f"the {name} file is dated {max(new)}, in the future")
    changed = ecb.compare(old, new, name)
    # A rate that arrives after its day was published replaces the one carried forward, so log it too.
    late = [(d, c, "", v) for d in new if old and d not in old and d <= last_published() for c, v in new[d].items() if v]
    if changed or late:
        save_revisions(path(os.path.dirname(store), "revisions.csv"), today, changed + late)
    if new != old:
        columns = list(new[max(new)])
        ecb.write_atomic(path(*store.split("/")), to_csv(["date", *columns], [(d, *(r[c] for c in columns)) for d, r in new.items()]))
    print(f"{name} rates to {max(new)}; {len(changed)} revised values", file=sys.stderr)
    return new != old


def load_other(key):
    name = path(*STORES[key][1].split("/"))
    return {r.pop("date"): r for r in table(name)} if os.path.exists(name) else {}


def last_published():
    """The last date in the published series, or nothing before the first build."""
    name = published("data/series.csv")
    return table(name)[-1]["date"] if os.path.exists(name) else ""


# The Fed's index and its two parts: {name: (FRED series, stored file, name in messages)}
FED = {"broad": (fred.BROAD, "broad-index.csv", "Fed index"),
       economies.ADVANCED: (fred.ADVANCED, "advanced-index.csv", "Fed advanced index"),
       economies.EMERGING: (fred.EMERGING, "emerging-index.csv", "Fed emerging index")}


def fetch_fed(download, which="broad"):
    """Save one of the Fed's indexes. They are only comparisons, so a bad or missing file never stops an update."""
    series, file, name = FED[which]
    store = path("fed", file)
    try:
        text = download(series)
        new, old = fred.parse(text), load_fed(which)
        if len(new) < len(old) or max(new) < max(old, default=""):
            raise ValueError("it has less data than the stored one")
        if min(new.values()) <= 0:
            raise ValueError("it has values that are not positive")
    except (OSError, ValueError, IndexError) as error:
        print(f"warning: no new {name} ({error}); the stored one is still in use", file=sys.stderr)
        return False
    if new != old:
        ecb.write_atomic(store, text)
    print(f"{name} to {max(new)}", file=sys.stderr)
    return new != old


def load_fed(which="broad"):
    name = path("fed", FED[which][1])
    return fred.parse(read(name)) if os.path.exists(name) else {}


def save_revisions(log, today, revised):
    earlier = [list(r.values()) for r in table(log)] if os.path.exists(log) else []
    ecb.write_atomic(log, to_csv(["found", "date", "currency", "old", "new"],
                                 earlier + [[today, *r] for r in revised]))


def fetch(download=ecb.download, today=None, download_taiwan=taiwan.download,
          download_fed=lambda series: fred.download(fred.URL + series).decode(), download_norway=norway.download, download_canada=canada.download):
    """Save new ECB, Canadian, Taiwan and Norwegian rates, and the Fed's indexes. Prints changed=true or changed=false for GitHub Actions."""
    today = today or datetime.date.today().isoformat()
    text = download()
    new, store = ecb.parse(text), path("ecb", "eurofxref-hist.csv")
    if max(new) > today:
        raise ValueError(f"the ECB file is dated {max(new)}, in the future")
    old = ecb.parse(read(store)) if os.path.exists(store) else {}
    revised = ecb.compare(old, new)
    needed = {c for schedule in load_schedules().values() for c in schedule.steps[-1][1]} - {"EUR", *OTHERS} | {"USD"}
    missing = sorted(needed - set(new[max(new)]))
    if missing:
        raise ValueError(f"no {max(new)} rate for {', '.join(missing)}")
    changed = bool(revised) or not old or max(new) > max(old)
    if changed:
        if revised:
            save_revisions(path("ecb", "revisions.csv"), today, revised)
        ecb.write_atomic(store, text)
    changed = fetch_other(BANK, download_canada, today) or changed
    changed = fetch_other("TWD", download_taiwan, today) or changed
    changed = fetch_other("VND", download_norway, today) or changed
    for which in FED:
        changed = fetch_fed(download_fed, which) or changed
    print(f"changed={'true' if changed else 'false'}")
    print(f"ECB rates to {max(new)}; {len(revised)} revised values", file=sys.stderr)
    return changed


def cached(files, download):
    """Read files from data/raw/, downloading any that are missing. Returns (contents, listing)."""
    raw, listing = {}, []
    for name, url in files.items():
        store = path("raw", name)
        if not os.path.exists(store):
            data = download(url)
            os.makedirs(os.path.dirname(store), exist_ok=True)
            with open(store + ".tmp", "wb") as file:
                file.write(data)
            os.replace(store + ".tmp", store)
        with open(store, "rb") as file:
            raw[name] = file.read()
        fetched = datetime.date.fromtimestamp(os.path.getmtime(store)).isoformat()
        listing.append([name, url, fetched, sources.checksum(raw[name])])
    return raw, listing


def inputs(download=sources.download):
    """Download any missing yearly files to data/raw/ and rebuild data/inputs/."""
    raw, listing = cached(sources.FILES, download)
    built = {name: sources.table_csv(parse(raw)) for name, parse in sources.TABLES.items()}
    for name, text in built.items():
        ecb.write_atomic(path("inputs", name + ".csv"), text)
    ecb.write_atomic(path("inputs", "files.csv"), to_csv(["file", "url", "downloaded", "sha256"], listing))
    print(f"built {path('inputs')}", file=sys.stderr)


def load_inputs():
    return {name: sources.read_table(read(path("inputs", name + ".csv"))) for name in sources.TABLES}


def fed_weights():
    """The Fed's broad weights for currencies the ECB covers, rescaled to 1. A benchmark for tracking."""
    steps = {}
    for row in table(path("weights", "fed-broad.csv")):
        if row["currency"] not in NOT_IN_ECB:
            steps.setdefault(row["effective"], {})[row["currency"]] = float(row["weight"])
    return calc.Schedule([(date, calc.normalise(held)) for date, held in steps.items()])


NOT_IN_ECB = {"ARS", "CLP", "COP", "RUB", "SAR", "TWD", "VND"}


def load_fred(name, download):
    raw, _ = cached({name + ".csv": fred.URL + name}, download)
    return fred.parse(raw[name + ".csv"].decode())


def load_schedules():
    """Weights for the headline index and the capital-flow comparison."""
    held = load_inputs()
    return {"dollar": headline.schedule(held), "dollar_capital_flows": headline.capital_flows(held)}


def load_rates(schedules, new_york=True):
    """Units per dollar on ECB days. From May 2017 the Bank of Canada's rates are used where it has them, and the
    dates stop at its last one: a later day waits until the Bank has published. `new_york=False` leaves them out."""
    currencies = sorted({c for s in schedules.values() for _, w in s.steps for c in w})
    rates = ecb.per_dollar(ecb.parse(read(path("ecb", "eurofxref-hist.csv"))), currencies)
    for currency in set(OTHERS) & set(rates.table):
        rates.table[currency] = ecb.align(load_other(currency), rates.dates, OTHERS[currency][0].per_dollar)
    rates = rates.filled()
    if not new_york:
        return rates
    bank = load_other(BANK)
    if not bank:
        raise ValueError("there are no stored rates from the Bank of Canada; run fetch")
    table = {c: canada.splice(rates.dates, values, bank, c) for c, values in rates.table.items()}
    end = bisect_right(rates.dates, max(bank))
    return calc.Rates(rates.dates[:end], {c: values[:end] for c, values in table.items()})


def before(rates, date):
    """Rates from the last day before `date`, so that day's weights apply to its first move."""
    return rates.since(max(d for d in rates.dates if d < date))


def unreviewed_jumps(rates, schedules):
    name = path("reviewed-moves.csv")
    seen = {(r["date"], r["currency"]) for r in table(name)} if os.path.exists(name) else set()
    out = []
    for currency, values in sorted(rates.table.items()):
        for date, earlier, now in zip(rates.dates[1:], values, values[1:]):
            move = 100 * (now / earlier - 1) if earlier else 0
            held = any(s.on(date).get(currency) for s in schedules.values())
            if abs(move) > JUMP and held and (date, currency) not in seen:
                out.append((date, currency, move))
    return out


def assign_groups(download=fred.download):
    """Yearly: put every member in a group and write data/inputs/groups.csv."""
    vix = load_fred(fred.VIX, download)
    schedule = headline.schedule(load_inputs())
    if max(vix) < f"{schedule.starts[-1][:4]}-07-31":
        raise ValueError(f"the stored VIX file ends on {max(vix)}; delete data/raw/VIXCLS.csv and run again")
    rows = groups.assign(schedule, load_rates({"dollar": schedule}), vix, table(path("inputs", "regimes.csv")))
    ecb.write_atomic(path("inputs", "groups.csv"),
                     to_csv(["review", "currency", "group", "t", "weeks"],
                            [(y, c, g, "" if t is None else f"{t:.2f}", n) for y, c, g, t, n in rows]))
    print(f"built {path('inputs', 'groups.csv')}", file=sys.stderr)


def summarise_groups(rates, schedule, stored):
    """(section for summary.json, {series name: levels})"""
    days = groups.daily(rates, schedule, stored)
    reviews = [int(d[:4]) for d in schedule.starts if d <= rates.dates[-1]]
    now, earlier = stored[reviews[-1]], stored[reviews[-2]]
    held, starts = schedule.on(rates.dates[-1]), calc.period_starts(rates.dates)
    found = {name: groups.period(days, start) for name, start in starts.items()}
    section = {"review": reviews[-1], "groups": {}, "moved": [
        {"currency": c, "from": earlier[c], "to": now[c]} for c in sorted(now) if earlier.get(c, now[c]) != now[c]]}
    for g in groups.GROUPS:
        members = sorted((c for c in now if now[c] == g), key=lambda c: -held[c])
        section["groups"][g] = {
            "members": members, "weight": round(100 * sum(held[c] for c in members), 2),
            "periods": {name: {"change": None if p[g][0] is None else round(p[g][0], 4),
                               "contribution": round(p[g][1], 4)} for name, p in found.items() if g in p}}
    lines = {"dollar_" + g.replace(" or unclassified", "").replace("-", "_").replace(" ", "_"): groups.levels(days, g)
             for g in groups.GROUPS if g != groups.NEITHER}
    return section, lines


def summarise_economies(rates, schedule):
    """(section for summary.json, {series name: levels}) for advanced and emerging economies."""
    days = groups.daily(rates, schedule, economies.by_review(schedule), economies.PARTS)
    held, section = schedule.on(rates.dates[-1]), {}
    found = {name: groups.period(days, start, economies.PARTS) for name, start in calc.period_starts(rates.dates).items()}
    for p in economies.PARTS:
        members = sorted((c for c in held if economies.part(c) == p), key=lambda c: -held[c])
        section[p] = {"members": members, "weight": round(100 * sum(held[c] for c in members), 2),
                      "periods": {name: {"change": round(f[p][0], 4), "contribution": round(f[p][1], 4)} for name, f in found.items()}}
    return section, {"dollar_" + p: groups.levels(days, p) for p in economies.PARTS}


def summarise(rates, schedule, contributions, index):
    """({level, change and breadth by period}, {period: contributions}) for one series."""
    last, now = len(index) - 1, schedule.on(rates.dates[-1])
    periods, added = {}, {}
    for name, start in calc.period_starts(rates.dates).items():
        parts, change = calc.period_contributions(contributions, start, last)
        periods[name] = {
            "from": rates.dates[start],
            "change": round(change, 4),
            "breadth": round(calc.breadth(rates, now, start, last), 2),
            "breadth_leaves_out": calc.unrated_at(rates, now, start),
        }
        added[name] = {c: round(v, 4) for c, v in sorted(parts.items(), key=lambda p: -abs(p[1]))}
    return {"level": round(index[-1], 4), "periods": periods}, added


def against_each(rates, schedule):
    """{currency: the dollar's level against it, 100 on the first day it has a rate}, for every member so far."""
    members = sorted({c for d, held in schedule.steps if d <= rates.dates[-1] for c in held})
    first = {c: next(v for v in rates.table[c] if v is not None) for c in members}
    return {c: [None if v is None else 100 * v / first[c] for v in rates.table[c]] for c in members}


def outputs():
    """The published files that can be worked out from stored data alone: {name in site/: text}."""
    held, schedules = load_inputs(), load_schedules()
    rates = before(load_rates(schedules), BASE_DATE)
    levels, summaries, added = {}, {}, {}
    for name, schedule in schedules.items():
        contributions = calc.daily_contributions(rates, schedule)
        levels[name] = calc.levels(contributions)
        summaries[name], added[name] = summarise(rates, schedule, contributions, levels[name])
    for period in calc.SIZED:
        share, count = calc.smaller_moves(rates.dates, levels["dollar"], period)
        summaries["dollar"]["periods"][period]["smaller_moves"] = {"percent": round(share, 2), "of": count}
    stored, today = groups.by_review(table(path("inputs", "groups.csv"))), rates.dates[-1]
    section, lines = summarise_groups(rates, schedules["dollar"], stored)
    section["imf_report"] = groups.edition_known(table(path("inputs", "regimes.csv")), section["review"])
    levels.update(lines)
    split, parts = summarise_economies(rates, schedules["dollar"])
    for which in FED:
        fed = load_fed(which)
        if rates.dates[0] in fed:
            levels["fed_" + which] = [100 * fed[d] / fed[rates.dates[0]] if d in fed else None for d in rates.dates]
        if which == "broad":
            levels.update(parts)  # after the older columns, whose order is kept
    flows, review = schedules["dollar_capital_flows"], headline.last_flow_review(held)
    trade = {d: headline.trade_amounts(held, int(d[:4]) - 1, int(d[:4])) for d in schedules["dollar"].starts}
    each = against_each(rates, schedules["dollar"])
    summary = {
        "name": NAME,
        "status": "beta",
        "version": VERSION,
        "note": NOTE,
        "source": "Sources: Bank of Canada, from May 2017, converted by us to rates against the US dollar; ECB statistics. "
                  "Dollar rates and indices are our own calculations. "
                  "Taiwan dollar: Central Bank of the Republic of China (Taiwan). Vietnamese dong: Norges Bank.",
        "data_date": today,
        "base_date": rates.dates[0],
        "weights_overdue": overdue(headline.last_review(held), today),
        "series": summaries,
        "currency_groups": section,
        "economies": split,
        "missing": headline.missing(held),
        "capital_flows": {
            "holdings_year": review - headline.FLOW_LAG,
            "weights_overdue": overdue(review, today),
            "euro_weight": round(100 * flows.steps[-1][1]["EUR"], 2),
            "euro_weight_without_custody_centres": round(100 * headline.flow_shares(
                held, flows.steps[-1][1], review, ("no custody centres",))["EUR"], 2)},
    }
    return {
        "data/series.csv": to_csv(["date", *levels],
                             [(d, *("" if v is None else f"{v:.4f}" for v in row)) for d, row in zip(rates.dates, zip(*levels.values()))]),
        "data/currencies.csv": to_csv(["date", *each],
                             [(d, *("" if v is None else f"{v:.3f}" for v in row)) for d, row in zip(rates.dates, zip(*each.values()))]),
        "data/weights.csv": to_csv(["series", "effective", "currency", "weight_percent", "group", "trade_usd_millions"],
                              [(n, d, c, f"{100 * w:.4f}", *((stored[int(d[:4])][c], f"{trade[d][c]:.1f}") if n == "dollar" else ("", "")))
                               for n, s in schedules.items()
                               for d, ws in s.steps for c, w in sorted(ws.items())]),
        "data/summary.json": json.dumps(summary, indent=2) + "\n",
        "data/contributions.json": json.dumps(added, indent=2) + "\n",
        "data/tracking.csv": read(path("validation", "tracking.csv")),
        "data/sooner.csv": read(path("validation", "sooner.csv")),
        tradingview.FILE: tradingview.script(schedules["dollar"], rates.dates, levels["dollar"]),
    }


def overdue(newest, date):
    """True if the review after `newest` has passed without new weights."""
    return date >= weights.effective_date(newest + 1)


REVISIONS = ["found", "series", "first_date", "last_date", "days", "largest_on", "old", "new", "reason"]


def find_revisions(old, new):
    """Published values of ours that would change: [series, first, last, days, date of largest, old, new]."""
    old, new = ({r["date"]: r for r in csv.DictReader(io.StringIO(text))} for text in (old, new))
    found, series = [], [c for c in next(iter(old.values())) if c != "date" and not c.startswith("fed_")]
    for name in series:
        gaps = {}
        for date, row in old.items():
            before, now = row[name], new.get(date, {}).get(name, "")
            if before != now and not (before and now and abs(float(before) - float(now)) < 1.5e-4):
                gaps[date] = abs(float(now) / float(before) - 1) if before and now else float("inf")
        if gaps:
            worst = max(gaps, key=gaps.get)
            found.append([name, min(gaps), max(gaps), len(gaps), worst, old[worst][name], new.get(worst, {}).get(name, "")])
    return found


def source_revised(today):
    """Why past values changed, if a source's own revision was found today."""
    for folder, name in (("ecb", "The ECB"), *((os.path.dirname(store), name) for _, store, _, name in STORES.values())):
        log = path(folder, "revisions.csv")
        found = [r for r in table(log) if r["found"] == today] if os.path.exists(log) else []
        if found:
            return f"{name} revised a past rate" if any(r["old"] for r in found) else f"{name} published a rate late"
    return None


def build(reason=None, today=None):
    """Write site/. If published values change, the reason is recorded, and must be known."""
    today, files = today or datetime.date.today().isoformat(), outputs()
    log = published("data/revisions.csv")
    rows = [list(r.values()) for r in table(log)] if os.path.exists(log) else []
    earlier, each = published("data/series.csv"), published("data/currencies.csv")
    if os.path.exists(earlier) and json.loads(files["data/summary.json"])["data_date"] < last_published():
        raise ValueError(f"the data would go back from {last_published()}")
    revised = [r for name in (earlier, each) if os.path.exists(name)
               for r in find_revisions(read(name), files["data/" + os.path.basename(name)])]
    if revised:
        reason = reason or source_revised(today)
        if not reason:
            raise ValueError(f"published values would change in {', '.join(r[0] for r in revised)}, "
                             'and no source was revised today; if that is right, run: build "the reason"')
        rows += [[today, *r, reason] for r in revised]
    files["data/revisions.csv"] = to_csv(REVISIONS, rows)
    files["index.html"], files[page.EMBED], files[page.TERMS] = page.build(files), page.embed(files), page.terms()
    files.update({**page.embed_dates(files), **page.for_crawlers(files)})
    for moment in page.data(files)["moments"]:
        if not moment["text"]:
            print(f"warning: the chart marks {moment['date']} without a note; write one in dollarindex/moments.py", file=sys.stderr)
    for name, text in files.items():
        ecb.write_atomic(published(name), text)
    print(f"built {published('index.html')}; {len(revised)} series revised", file=sys.stderr)


def check():
    """Publishing checks on the built files. Raises if any fails."""
    schedules = load_schedules()
    rates = before(load_rates(schedules), BASE_DATE)
    jumps = unreviewed_jumps(rates, schedules)
    if jumps:
        raise ValueError("daily moves over 10% need a line in data/reviewed-moves.csv: "
                         + "; ".join(f"{d} {c} {m:+.1f}%" for d, c, m in jumps))
    built = outputs()
    built["data/revisions.csv"] = read(published("data/revisions.csv"))
    built["index.html"], built[page.EMBED], built[page.TERMS] = page.build(built), page.embed(built), page.terms()
    built.update({**page.embed_dates(built), **page.for_crawlers(built)})
    for name, text in built.items():
        if read(published(name)) != text:
            raise ValueError(f"{name} is out of date; run build")
    summary, added = (json.loads(built[f"data/{name}.json"]) for name in ("summary", "contributions"))
    for name, series in summary["series"].items():
        whole = series["periods"]["All"]
        if not isclose(whole["change"], series["level"] - 100, abs_tol=2e-4):
            raise ValueError(f"{name}: the change since the start does not match the level")
        if not isclose(sum(added[name]["All"].values()), whole["change"], abs_tol=5e-3):
            raise ValueError(f"{name}: contributions do not add up to the index change")
    parts = summary["currency_groups"]["groups"].values()
    if not isclose(sum(g["weight"] for g in parts), 100, abs_tol=0.05):
        raise ValueError("the group weights do not add up to 100%")
    for name, whole in summary["series"]["dollar"]["periods"].items():
        total = sum(g["periods"].get(name, {"contribution": 0})["contribution"] for g in parts)
        if not isclose(total, whole["change"], abs_tol=1e-3):
            raise ValueError(f"{name}: the groups do not add up to the index change")
    split = summary["economies"].values()
    if not isclose(sum(p["weight"] for p in split), 100, abs_tol=0.05):
        raise ValueError("the weights of advanced and emerging economies do not add up to 100%")
    for name, whole in summary["series"]["dollar"]["periods"].items():
        if not isclose(sum(p["periods"][name]["contribution"] for p in split), whole["change"], abs_tol=1e-3):
            raise ValueError(f"{name}: advanced and emerging economies do not add up to the index change")
    if summary["capital_flows"]["weights_overdue"]:
        print("warning: the capital-flow weights are overdue; the last ones are still in use", file=sys.stderr)
    if summary["weights_overdue"]:
        print("warning: this year's weights are overdue; last year's are still in use", file=sys.stderr)
    print("all checks passed", file=sys.stderr)


def track():
    """Do the headline and its two parts track the Fed's indexes? Writes data/validation/tracking.csv."""
    fed = load_fed()
    schedules = {"dollar": load_schedules()["dollar"], "fed_weights": fed_weights()}
    rates, rows, passed = before(load_rates(schedules), BASE_DATE), [], True
    for name, schedule in schedules.items():
        found = headline.tracking(dict(zip(rates.dates, calc.nominal_index(rates, schedule))), fed)
        for measure, value in found.items():
            limit, at_least = headline.PASS_MARKS[measure]
            good = headline.passes(measure, value)
            passed = passed and (good or name != "dollar")
            rows.append([name, rates.dates[0], min(max(fed), rates.dates[-1]), measure, f"{value:.4f}",
                         "at least" if at_least else "at most", limit, good])
            if name == "dollar":
                print(f"{'pass' if good else 'FAIL'}  {measure}: {value:.4f} ({rows[-1][5]} {limit})")
    split = summarise_economies(rates, schedules["dollar"])[1]
    ours = {p: dict(zip(rates.dates, split["dollar_" + p])) for p in economies.PARTS}
    theirs = {p: load_fed(p) for p in economies.PARTS}
    matched = True
    for name, measure, value, limit, at_least, good in economies.results(ours, theirs):
        matched, rule = matched and good, "at least" if at_least else "at most"
        rows.append([name, rates.dates[0], min(rates.dates[-1], *(max(f) for f in theirs.values())), measure, f"{value:.4f}", rule, limit, good])
        print(f"{'pass' if good else 'FAIL'}  {name}: {measure}: {value:.4f} ({rule} {limit})")
    ecb.write_atomic(path("validation", "tracking.csv"),
                     to_csv(["index", "first", "last", "measure", "result", "rule", "limit", "passes"], rows))
    print("Tracks the Fed:", "PASS" if passed else "FAIL")
    print("Split matches the Fed's:", "PASS" if matched else "FAIL")


def main(arguments):
    commands = {"fetch": fetch, "inputs": inputs, "groups": assign_groups, "build": build, "check": check,
                "track": track}
    if not arguments or arguments[0] not in commands or len(arguments) > (2 if arguments[0] == "build" else 1):
        print(__doc__, file=sys.stderr)
        return 2
    try:
        commands[arguments[0]](*arguments[1:])
    except (OSError, ValueError, KeyError) as error:
        print(f"{arguments[0]} failed: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
