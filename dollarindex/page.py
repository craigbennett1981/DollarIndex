"""The page, built from the published files so the two cannot disagree. Design: docs/index-spec.md.

Every figure and sentence for the set periods is worked out here, and the browser only draws them. For a visitor's
own dates the browser works them out, in dates.js.
"""
import csv
import datetime
import hashlib
import io
import json
import os
import re
from bisect import bisect_right
from html import escape
from math import fsum

from . import NAME
from .calc import period_starts
from .canada import CURRENCIES as BANK_QUOTES
from .countries import NAMES
from .economies import IN_ADVANCED, PARTS
from .moments import NOTES, TURN, turns

PERIODS = ("1W", "1M", "1Y", "5Y", "All")
DEFAULT = "1M"
WEEKLY = ("5Y", "All")  # long periods are drawn from one point a week
OVER = {"1W": "over the past week", "1M": "over the past month", "1Y": "over the past year",
        "5Y": "over the past five years"}
SINCE = "since it began"
EACH = {"1W": "weekly", "1M": "monthly", "1Y": "yearly"}
LITTLE, LITTLE_WEEK = 0.5, 0.3
BROAD, HALF = 67, 50
REPO = "https://github.com/craigbennett1981/DollarIndex"
ADDRESS = "https://opendollarindex.com/"  # the page itself
EMBED = "embed.html"  # the small chart other websites show; sites rely on this address and its options, so keep both working
TERMS = "terms.html"  # the terms of use; the page and the small chart link to it, so keep its address
TERMS_CHANGED = "2026-12-28"  # change this whenever the wording of terms.html changes
PICTURE = "share.png"  # shown with shared links; 1200 by 630, drawn from docs/share-picture.html
DXY_CHART = "https://www.tradingview.com/symbols/TVC-DXY/"
DXY = {"EUR": 57.6, "JPY": 13.6, "GBP": 11.9, "CAD": 9.1, "SEK": 4.2, "CHF": 3.6}  # ICE's fixed weights, in %
SHOWN_AT = REPO + "/blob/main/site/"  # GitHub shows the data files as tables or text, with a download button
LINKS = {  # where each source is published: key: (name, address)
    "bank": ("Bank of Canada", "https://www.bankofcanada.ca/rates/exchange/daily-exchange-rates/"),
    "ecb": ("European Central Bank", "https://www.ecb.europa.eu/stats/policy_and_exchange_rates/euro_reference_exchange_rates/html/index.en.html"),
    "taiwan": ("Central Bank of the Republic of China (Taiwan)", "https://data.gov.tw/en/datasets/7232"),
    "norway": ("Norges Bank (Norway's central bank)", "https://www.norges-bank.no/en/topics/statistics/exchange_rates/?id=VND"),
    "taiwan_licence": ("Open Government Data License, version 1.0", "https://data.gov.tw/license"),
    "norway_licence": ("Norwegian Licence for Open Government Data 2.0", "https://data.norge.no/nlod/en/2.0"),
    "fed": ("Federal Reserve Board, via FRED", "https://fred.stlouisfed.org/series/DTWEXBGS"),
    "fed_advanced": ("Fed's advanced index", "https://fred.stlouisfed.org/series/DTWEXAFEGS"),
    "fed_emerging": ("emerging index", "https://fred.stlouisfed.org/series/DTWEXEMEGS"),
    "fed_list": ("its list of advanced economies", "https://www.federalreserve.gov/releases/h10/weights/"),
    "h10": ("Federal Reserve Board, H.10 release dates", "https://www.federalreserve.gov/releases/h10/default.htm"),
    "goods": ("US Census Bureau, End-use Data Page", "https://www.census.gov/foreign-trade/statistics/historical/enduse.html"),
    "services": ("US Bureau of Economic Analysis, International Data", "https://www.bea.gov/itable/international-transactions-services-and-investment-position"),
    "held_abroad": ("US Treasury: US holdings of foreign securities", "https://home.treasury.gov/data/treasury-international-capital-tic-system/tic-forms-instructions/us-claims-on-foreigners-from-holdings-of-foreign-securities"),
    "held_here": ("foreign holdings of US securities", "https://home.treasury.gov/data/treasury-international-capital-tic-system/us-liabilities-to-foreigners-from-holdings-of-us-securities"),
    "bank_claims": ("bank claims", "https://home.treasury.gov/data/treasury-international-capital-tic-system/help-files/us-financial-firms-claims-on-foreign-residents/"),
    "bank_debts": ("bank liabilities", "https://home.treasury.gov/data/treasury-international-capital-tic-system-home-page/tic-forms-instructions/us-financial-firms-liabilities-to-foreign-residents"),
    "equity": ("Bertaut, Bressler and Curcuru, Federal Reserve Board", "https://www.federalreserve.gov/econres/notes/feds-notes/globalization-and-the-geography-of-capital-flows-20190906.html"),
    "imf": ("IMF, Annual Report on Exchange Arrangements and Exchange Restrictions", "https://www.imf.org/en/publications/annual-report-on-exchange-arrangements-and-exchange-restrictions/issues/2024/12/19/annual-report-on-exchange-arrangements-and-exchange-restrictions-2023-541890"),
    "vix": ("Cboe VIX, via FRED", "https://fred.stlouisfed.org/series/VIXCLS"),
    "oecd": ("OECD (2026), Trade in Value Added (TiVA) 2026 edition: Principal Indicators, levels", "https://www.oecd.org/en/tiva.html"),
    "ice": ("ICE, FX Indexes Methodology", "https://www.ice.com/publicdocs/data/ICE_FX_Indexes_Methodology.pdf"),
    "files": ("Every trade and holdings file used, with its address and checksum", REPO + "/blob/main/data/inputs/files.csv"),
}
IMF_LINKED = 2023  # the report the IMF link above goes to
LATE_AFTER = 5  # days without new data before the page says so
PLACES = ("", "second-", "third-", "fourth-", "fifth-", "sixth-", "seventh-", "eighth-", "ninth-", "tenth-")  # smaller effects get no place
EVERY = 4  # a single currency's line since the start uses every fourth of the main chart's points, to keep the page small
SHOWN = 8  # contributions listed before the rest are combined


def day(date, weekday=False):
    d = datetime.date.fromisoformat(date)
    return f"{d:%A}, {d.day} {d:%B %Y}" if weekday else f"{d.day} {d:%b %Y}"


KEY_TERMS = re.compile(r"(?<=The move is )[^:]+|\d+% of the basket|\d in 10 \w+ moves|\d+% of \w+ moves|biggest \w+ move"
                       r"|(?<=It is )(?:up|down) [\d.]+%|less than 0\.1%")


def bold(text):
    """The sentence as HTML, with its key terms in bold."""
    return KEY_TERMS.sub(r"<b>\g<0></b>", escape(text))


def sentence(change, breadth, period, start=None):
    """(headline, line below it). Judged on the figures as shown, so the words never contradict them.

    `breadth` is the share of the basket, by weight, against which the dollar rose.
    """
    over = OVER.get(period) or f"since {datetime.date.fromisoformat(start):%B %Y}"
    size, up = round(abs(change), 1), change > 0
    way, moved = ("up", "rose") if up else ("down", "fell")
    share = round(breadth if up else 100 - breadth)
    if size < (LITTLE_WEEK if period == "1W" else LITTLE):
        by = f"It is {way} {size:.1f}%" if size else "It has moved less than 0.1%"
        return f"The dollar is little changed {over}", f"{by}, and {moved} against {share}% of the basket."
    head = f"The dollar is {way} {size:.1f}% {over}"
    if share >= BROAD:
        return head, f"The move is broad: it {moved} against {share}% of the basket."
    if share >= HALF:
        return head, f"The move is uneven: it {moved} against {share}% of the basket."
    return head + ", driven by a few currencies", f"It {moved} against only {share}% of the basket."


def unusual(share, period, since):
    """How large the move is, from the share of earlier moves that were smaller, in %. Empty if it is not known."""
    if share is None:
        return ""
    moves, tenths = f"{EACH[period]} moves since {since[:4]}", min(9, max(1, round(share / 10)))
    if share == 100:
        return f"It is the biggest {EACH[period]} move since {since[:4]}."
    if share >= 95:
        return f"The move is unusually large: bigger than at least 95% of {moves}."
    if share < 5:
        return f"The move is unusually small: at least 95% of {moves} were bigger."
    size = ("unusually large" if tenths == 9 else "larger than usual" if tenths >= 7 else
            "ordinary in size" if tenths >= 4 else "smaller than usual")
    return f"The move is {size}: bigger than {'only ' if tenths < 4 else ''}about {tenths} in 10 {moves}."


def on_or_before(dates, date):
    return bisect_right(dates, date) - 1


def percent(series, start, end):
    return 100 * (series[end] / series[start] - 1)


def thin(first, last):
    """Indices drawn for a long period: every fifth value back from the last, and the first."""
    return sorted({first, *range(last, first, -5)})


def line(dates, ours, fed, start, period, marked=()):
    """Change since the period began, for our index and the Fed's. The Fed's stops at its last date.

    Weekly lines also include the `marked` days, so a high or low is drawn where it was.
    """
    last, fed_dates = len(dates) - 1, sorted(fed)
    values = [fed[d] for d in fed_dates]
    begin = on_or_before(fed_dates, dates[start])
    points = sorted({*thin(start, last), *(i for i in marked if i > start)}) if period in WEEKLY else range(start, last + 1)
    return {"dates": [dates[i] for i in points], "ours": [round(percent(ours, start, i), 2) for i in points],
            "fed": [round(percent(values, begin, on_or_before(fed_dates, dates[i])), 2)
                    if fed_dates and dates[i] <= fed_dates[-1] else None for i in points]}


def big_moments(dates, ours):
    """Every turning point: [(position, what the page shows)]. One with no note yet is shown without it."""
    out, before = [], 0
    for i, high in turns(ours):
        text, where = NOTES.get(dates[i], ("", []))
        change, since = percent(ours, before, i), f"{datetime.date.fromisoformat(dates[before]):%B %Y}"
        extreme = (max if high else min)(ours) == ours[i]
        out.append((i, {
            "date": dates[i], "high": high,
            "move": f"The dollar had {'risen' if change > 0 else 'fallen'} {abs(change):.1f}% since {since}"
                    + (f". This is still the {'highest' if high else 'lowest'} point since the index began in {dates[0][:4]}." if extreme else "."),
            "text": text, "sources": [list(source) for source in where]}))
        before = i
    return out


def comparison(dates, ours, flows, fed):
    """Changes in the three indices over identical dates: each period, ending on the Fed's latest date."""
    common = [i for i, d in enumerate(dates) if d in fed]
    held = [dates[i] for i in common]
    out = {}
    for period, begin in period_starts(held).items():
        if period in PERIODS:
            a, b = common[begin], common[-1]
            out[period] = {"from": day(dates[a]), "to": day(dates[b]),
                           "ours": round(percent(ours, a, b), 2), "flows": round(percent(flows, a, b), 2),
                           "fed": round(100 * (fed[dates[b]] / fed[dates[a]] - 1), 2)}
    return out


def beside(dates, ours, fed):
    """Both parts of our index and of the Fed's over identical dates: each period, ending on the Fed's latest date.

    `ours` and `fed` are lists of levels aligned to `dates`, one for each of PARTS.
    """
    common = [i for i in range(len(dates)) if all(series[i] is not None for series in fed)]
    out = {}
    for period, begin in period_starts([dates[i] for i in common]).items() if common else ():
        if period in PERIODS:
            a, b = common[begin], common[-1]
            out[period] = {"from": day(dates[a]), "to": day(dates[b]), "ours": [round(percent(s, a, b), 2) for s in ours],
                           "fed": [round(percent(s, a, b), 2) for s in fed]}
    return out


def split_tested(text):
    """What the results let the page claim about the split into advanced and emerging economies."""
    found = [r for r in rows(text) if r["index"] in (*PARTS, "split")]
    if not found or any(r["passes"] != "True" for r in found):
        raise ValueError("the split into advanced and emerging economies missed a test; take it off the page")
    return f"The split passed all {len(found)} tests, set in advance, against the Fed's own two indexes."


def bars(contributions, change):
    """The largest contributions, the rest combined, and a total equal to the change shown."""
    ordered = sorted(contributions.items(), key=lambda p: -abs(p[1]))
    shown = [[NAMES[c], round(v, 2)] for c, v in ordered[:SHOWN]]
    rest = ordered[SHOWN:]
    if rest:
        shown.append([f"{len(rest)} others", round(fsum(v for _, v in rest), 2)])
    return {"rows": shown, "total": round(change, 2)}


def the(currency):
    """The currency's name inside a sentence."""
    return "the " + (NAMES[currency] if currency != "EUR" else "euro")


def moved_by(change):
    size = f"{abs(change):.1f}"
    return ("rose " if change > 0 else "fell ") + size + "%" if float(size) else "hardly moved"


def beside_index(currency, change, index, late, others):
    """Why the index moved by a different amount from the dollar against one currency, over the same dates.

    `others` is the dollar's change against each other currency in the index, None where we had no rate at the start.
    dates.js has the same rules, for a visitor's own dates.
    """
    mine, whole = float(f"{change:.1f}"), float(f"{index:.1f}")
    if mine * whole > 0 and mine != whole:
        moved = f"{'rose' if whole > 0 else 'fell'} {'more' if abs(whole) > abs(mine) else 'less'}, {abs(whole):.1f}%"
    else:
        moved = moved_by(index)
    said = f"{'Over the same dates, the' if late else 'The'} index {moved}"
    if mine == whole:
        said += " too." if whole else " either."
    else:
        said += ", because it averages the dollar's moves against all its currencies."
    rated = [v for v in others if v is not None]
    better, worse = sum(v > change for v in rated), sum(v < change for v in rated)
    count = "all" if max(better, worse) == len(rated) else max(better, worse)
    among = f"the other {len(rated)}" if len(rated) == len(others) else f"the {len(rated)} others we have rates for"
    return (f"{said} T{the(currency)[1:]} did {'better' if better >= worse else 'worse'} than "
            f"{count} {'' if count == 'all' else 'of '}{among}.")


def against(currency, change, period, start, late, contributions, index, others, weight, joined):
    """(headline, lines below it) for the dollar against one currency.

    `late` says our rate for it began after the period did, `index` is the index's change over the same dates, `weight`
    is in %, and `joined` is the month it entered the index, if that was later.
    """
    over = OVER.get(period) if not late else None
    over = over or f"since {datetime.date.fromisoformat(start):%B %Y}" + (", when our rate for it begins" if late else "")
    size = f"{abs(change):,.1f}"
    moved = float(size.replace(",", ""))
    head = (f"The dollar is {'up' if change > 0 else 'down'} {size}% against {the(currency)} {over}" if moved
            else f"The dollar has hardly moved against {the(currency)} {over}")
    points = contributions.get(currency, 0)
    below = f"{beside_index(currency, change, index, late, others)} It is {weight:.1f}% of the index now, and its move "
    if round(abs(points), 2):
        rank = 1 + sum(abs(v) > abs(points) for v in contributions.values())
        below += f"{'added' if points > 0 else 'took'} {abs(points):.2f} percentage points{'' if points > 0 else ' away'}."
        if rank <= len(PLACES):
            below += f" That was the {PLACES[rank - 1]}largest effect of any currency."
        if not joined and moved and change * points < 0:
            below += " Its effect went the other way from the dollar's move because its weight changed along the way."
    else:
        below += "made almost no difference to it."
    return head, below + (f" T{the(currency)[1:]} joined the index in {joined}, so only moves since then count here." if joined else "")


def rate_from(currency):
    """Which of RATES says where the currency's rate comes from."""
    return {"VND": "norway", "TWD": "taiwan"}.get(currency) or ("bank" if currency in ("CAD", *BANK_QUOTES) else "ecb")


def one_by_one(dates, levels, held, added, main, lines, ours):
    """Everything the page shows about each of today's currencies: {code: ...}, in order of name.

    `levels` is {currency: the dollar's level against it}, `held` is {effective date: {currency: weight in %}}, and
    `lines` is {period: dates to draw}.
    """
    at, now, out = {d: i for i, d in enumerate(dates)}, held[max(held)], {}
    month = lambda date: f"{datetime.date.fromisoformat(date):%B %Y}"
    for c in sorted(now, key=NAMES.get):
        entered = min(d for d in held if c in held[d])
        if entered == max(held):
            weight = f"It joined in {month(entered)}, and is {now[c]:.1f}% of the index."
        else:
            then = "when the index began" if entered <= dates[0] else f"when it joined in {month(entered)}"
            weight = f"It is {now[c]:.1f}% of the index now, against {held[entered][c]:.1f}% {then}."
        periods = {}
        for period in PERIODS:
            grid = [at[d] for d in lines[period]]
            points = [i for i in grid if levels[c][i] is not None]
            start, digits = points[0], 1 if period in WEEKLY else 2
            late, change = start != grid[0], lambda values: percent(values, start, points[-1])
            others = [None if levels[o][start] is None else change(levels[o]) for o in now if o != c]
            head, below = against(c, change(levels[c]), period, dates[start], late, added[period],
                                  change(ours) if late else main["periods"][period]["change"], others, now[c],
                                  month(entered) if entered > dates[grid[0]] else None)
            periods[period] = {"head": head, "below": below, "from": day(dates[start]),
                               "line": [round(percent(levels[c], start, i), digits) + 0.0 for i in points]}
            if late:  # it begins later, so the index beside it must too
                periods[period]["skip"] = grid.index(start)
                periods[period]["index"] = [round(percent(ours, start, i), 2) + 0.0 for i in points]
        out[c] = {"name": NAMES[c], "the": the(c), "rate": rate_from(c), "weight": weight, "periods": periods,
                  "weights": [round(held[d][c], 2) if c in held[d] else None for d in sorted(held)]}
    return out


def rows(text):
    return list(csv.DictReader(io.StringIO(text)))


def column(table, name):
    return [float(r[name]) if r.get(name) else None for r in table]


def tested(text):
    """What the tracking results let the page claim: (heading, sentence)."""
    found = {r["measure"]: r for r in rows(text) if r["index"] == "dollar"}
    first, last = (f"{datetime.date.fromisoformat(next(iter(found.values()))[k]):%B %Y}" for k in ("first", "last"))
    failed = [m for m, r in found.items() if r["passes"] != "True"]
    count = {5: "five"}.get(len(found), str(len(found)))
    if failed:
        return ("It does not track the Fed's index closely enough.",
                f"From {first} to {last}, it missed {len(failed)} of the {count} tests set in advance: {'; '.join(failed)}.")
    month, year = (float(found[m]["result"]) for m in ("correlation of 21-day changes", "largest 250-day difference"))
    return ("It tracks the Fed's index closely.",
            f"From {first} to {last}, it passed all {count} tests set in advance. Its 21-day changes have a correlation "
            f"of {month:.3f} with the Fed's, and the largest gap between the two over 250 days was {year:.1f} points.")


def sooner(text):
    """Whether we get to the Fed's figure first: (result, size of the misses, bars as HTML)."""
    found = {r["measure"]: r for r in rows(text) if r["fed_values"] == "today"}
    value = lambda name: float(found[name]["result"])
    if any(r["passes"] == "False" for r in rows(text)):
        raise ValueError("the sooner test failed; rewrite its section of the page")
    ours, none, worst = value("rmse, ours"), value("rmse, none"), found["largest error"]
    spans = " to ".join(f"{datetime.date.fromisoformat(worst[k]):%B %Y}" for k in ("first", "last"))
    first = (f"From {spans}, our typical error was {value('error against no change, % lower'):.0f}% smaller than assuming the "
             f"Fed's index had not moved. When it moved by 0.5% or more, we had the direction right "
             f"{value('right direction on clear moves, %'):.1f}% of the time.")
    misses = (f"Half our estimates were within {value('median error'):.2f} points of the Fed's figure. The worst missed by "
              f"{value('largest error'):.2f}, in {datetime.date.fromisoformat(worst['on']):%B %Y}.")
    drawn = "".join(f'<div class="row"><span>{name}</span><div class="track" style="--z:0%" aria-hidden="true"><em style="left:0;'
                    f'width:{100 * v / none:.0f}%;background:var(--{colour});border-radius:0 4px 4px 0"></em></div>'
                    f"<output>{v:.2f}</output></div>"
                    for name, v, colour in (("Our estimate", ours, "ours"), ("Assuming no change", none, "soft")))
    return first, misses, drawn


def beside_dxy(summary, weights, year):
    """Why ours differs from the DXY, without any DXY values: (example from our own figures, table rows as HTML).

    `weights` is {currency: % of the index}, as now in force, from trade in `year`.
    """
    whole = summary["series"]["dollar"]["periods"]["1Y"]["change"]
    advanced, emerging = (summary["economies"][p]["periods"]["1Y"]["change"] for p in PARTS)
    example = (f"Over the year to {day(summary['data_date'])}, the dollar {moved_by(advanced)} against advanced economies and "
               f"{moved_by(emerging)} against emerging ones. Our index covers both, and {moved_by(whole)}.")
    table = [("Currencies", len(weights), len(DXY)), ("Euro's weight", f"{weights['EUR']:.1f}%", f"{DXY['EUR']:.1f}%"),
             ("China and Mexico together", f"{weights['CNY'] + weights['MXN']:.1f}%", "Left out"),
             ("Weights based on", f"US trade in {year}", "Main US trading partners in 1973"),
             ("Weights change", "Every September", "Fixed"), ("Updated", "Every working day", "Through the trading day")]
    return example, "".join(f"<tr><td>{escape(a)}</td><td>{b}</td><td>{c}</td></tr>" for a, b, c in table)


def notices(summary, has_fed):
    """Anything unusual about today's figures. Revisions are not mentioned here, only under "Data and method"."""
    out = []
    if summary["weights_overdue"]:
        out.append("This year's trade weights are not ready yet, so last year's are still in use.")
    if summary["capital_flows"]["weights_overdue"]:
        out.append("This year's capital-flow weights are not ready yet, so last year's are still in use.")
    if not has_fed:
        out.append("The Fed's index is not available today, so the page shows ours without it.")
    return out


def link(key):
    name, address = LINKS[key]
    return f'<a href="{escape(address)}">{escape(name)}</a>'


def sources(summary, fed_to):
    """Where every figure on the page comes from: [(figures, source as HTML, what it covers)]."""
    review, to = summary["currency_groups"]["review"], day(summary["data_date"])
    trade, flows = summary["missing"]["year"], summary["capital_flows"]["holdings_year"]
    imf = summary["currency_groups"]["imf_report"]
    if imf != IMF_LINKED:
        raise ValueError(f"the groups use the IMF's {imf} report; update its link in page.py")
    return [
        ("Exchange rates, for most currencies", link("bank") + " (converted by us to rates against the US dollar)", f"Daily, from May 2017 to {to}"),
        ("Exchange rates before May 2017, on Canadian holidays, and for currencies the Bank of Canada does not quote or rounds too heavily",
         link("ecb"), f"Daily, from January 2011 to {to}"),
        ("Taiwan dollar rate", link("taiwan") + ", under the " + link("taiwan_licence"), f"Daily, from January 2011 to {to}. Since May 2017, used only when the Bank of Canada has no rate"),
        ("Vietnamese dong rate", link("norway") + ", under the " + link("norway_licence"), f"Daily, from January 2021 to {to}, or the last one before it"),
        ("Fed's broad index, and our test results against it", link("fed"),
         f"Daily, to {fed_to}" if fed_to else "Not available today"),
        ("Fed's indexes for advanced and emerging economies, and which currencies count as advanced",
         "Federal Reserve Board, via FRED: " + "; ".join(link(k) for k in ("fed_advanced", "fed_emerging", "fed_list"))
         + ". The Danish krone is not in the Fed's list; the IMF counts Denmark as advanced", f"Daily, to {fed_to}" if fed_to else "Not available today"),
        ("What was happening at each of the big moments on the chart", "Linked beside each one: the Federal Reserve, US Treasury, US Bureau "
         "of Labor Statistics, Bank of England and IMF", "2011 onwards"),
        ("When the Fed published each week's values, for our test of whether we get there sooner", link("h10"),
         "February 2019 to December 2026"),
        ("Trade in goods, without oil, gold and military goods", link("goods") + " (annual imports and exports by country)", str(trade)),
        ("Trade in services", link("services") + " (International Services, table 2.2)", str(trade)),
        ("Capital-flow weights: securities and bank positions",
         "; ".join(link(k) for k in ("held_abroad", "held_here", "bank_claims", "bank_debts")), f"End of {flows}"),
        ("Capital-flow weights: shares by company nationality", link("equity") + " (the authors' estimates)", f"End of {flows}"),
        ("Currency groups: which currencies are managed", link("imf"), f"{imf} report, the newest we hold"),
        ("Currency groups: links with nervous markets", link("vix"), f"Ten years to July {review}"),
        ("What if trade were counted where value is made: share of trade that is value added in each country",
         link("oecd") + " (accessed on 28 December 2026)", "2009 to 2024"),
        ("What the DXY holds and how it is weighted. No DXY values are used on this page", link("ice"), "Version 3.1, April 2021"),
    ]


OWN_DATES = ("series", "currencies", "weights")  # files in site/data/ that the browser reads for a visitor's own dates


def version_of(files):
    """Changes whenever one of those files does, so a browser never mixes an old copy with a new page."""
    return hashlib.sha256("".join(files[f"data/{name}.csv"] for name in OWN_DATES).encode()).hexdigest()[:10]


def members_gone(steps):
    """Currencies that were in the index and have left: [(name, review it joined at, review it left at)]."""
    reviews = sorted(steps)
    held = {c: [d for d in reviews if c in steps[d]] for c in {c for s in steps.values() for c in s} - set(steps[reviews[-1]])}
    return [(NAMES[c], int(d[0][:4]), int(reviews[reviews.index(d[-1]) + 1][:4])) for c, d in sorted(held.items())]


def rate_sources():
    """Where a currency's rate comes from, as HTML, by the key rate_from() gives."""
    return {"bank": f"{link('bank')} where it has one, from May 2017, converted by us to a rate against the US dollar; otherwise {link('ecb')}",
            "taiwan": f"{link('bank')} from May 2017, converted by us to a rate against the US dollar; otherwise {link('taiwan')}",
            "norway": link("norway"), "ecb": link("ecb")}


def data(files):
    """Everything the page draws, read from the published files."""
    summary, added = (json.loads(files[f"data/{name}.json"]) for name in ("summary", "contributions"))
    table, held = rows(files["data/series.csv"]), rows(files["data/weights.csv"])
    dates, ours, flows = [r["date"] for r in table], column(table, "dollar"), column(table, "dollar_capital_flows")
    fed = {d: v for d, v in zip(dates, column(table, "fed_broad")) if v is not None}
    main, groups, starts = summary["series"]["dollar"], summary["currency_groups"], period_starts(dates)
    if dates[-1] != summary["data_date"]:
        raise ValueError("series.csv and summary.json end on different dates")
    compared = comparison(dates, ours, flows, fed) if fed else {}
    split = beside(dates, *([column(table, f"{whose}_{p}") for p in PARTS] for whose in ("dollar", "fed")))
    newest, now = {}, {}
    for series in ("dollar", "dollar_capital_flows"):
        newest[series] = max(r["effective"] for r in held if r["series"] == series and r["effective"] <= dates[-1])
        now[series] = {r["currency"]: r for r in held if (r["series"], r["effective"]) == (series, newest[series])}
    periods, moments = {}, big_moments(dates, ours)
    for period in PERIODS:
        found = main["periods"][period]
        head, below = sentence(found["change"], found["breadth"], period, found["from"])
        periods[period] = {
            "head": head, "below": bold(below),
            "size": bold(unusual(found.get("smaller_moves", {}).get("percent"), period, summary["base_date"])),
            "from": day(found["from"]), "change": round(found["change"], 2),
            "breadth": round(found["breadth"]), "regrouped": found["from"] < newest["dollar"],
            "unrated": [NAMES[c] for c in found["breadth_leaves_out"]],
            "bars": bars(added["dollar"][period], found["change"]),
            "line": line(dates, ours, fed, starts[period], period, [i for i, _ in moments]),
            "moments": [k for k, (i, _) in enumerate(moments) if i > starts[period]], "compare": compared.get(period),
            "economies": [{"name": name, "members": [NAMES[c] for c in e["members"]], "change": e["periods"][period]["change"],
                           "points": e["periods"][period]["contribution"]} for name, e in summary["economies"].items()],
            "beside": split.get(period),
            "groups": [{"name": name, "members": [NAMES[c] for c in g["members"]],
                        "change": g["periods"][period]["change"], "points": g["periods"][period]["contribution"]}
                       for name, g in groups["groups"].items() if g["members"]]}
    each, steps = rows(files["data/currencies.csv"]), {}
    if [r["date"] for r in each] != dates:
        raise ValueError("series.csv and currencies.csv have different dates")
    for r in held:
        if r["series"] == "dollar" and r["effective"] <= dates[-1]:
            steps.setdefault(r["effective"], {})[r["currency"]] = float(r["weight_percent"])
    drawn = {}  # which of the main chart's points a single currency's line uses
    for period, shown in periods.items():
        count = len(shown["line"]["dates"])
        drawn[period] = sorted({0, *range(count - 1, 0, -EVERY)}) if period == "All" else list(range(count))
    return {
        "currencies": one_by_one(dates, {c: column(each, c) for c in now["dollar"]}, steps, added["dollar"], main,
                                 {k: [periods[k]["line"]["dates"][i] for i in v] for k, v in drawn.items()}, ours),
        "drawn": {"All": drawn["All"]}, "rate_sources": rate_sources(), "gone": members_gone(steps),
        "left": {c: NAMES[c] for c in sorted({c for s in steps.values() for c in s} - set(now["dollar"]))},
        "advanced": sorted(IN_ADVANCED), "files": version_of(files),
        "reviews": [int(d[:4]) for d in sorted(steps)], "largest": max(now["dollar"], key=lambda c: steps[max(steps)][c]),
        "date": dates[-1], "default": DEFAULT, "late_after": LATE_AFTER, "fed_to": day(max(fed)) if fed else None, "fed_day": max(fed) if fed else None,
        "since": f"{datetime.date.fromisoformat(dates[0]):%B %Y}", "years": int(dates[-1][:4]) - int(dates[0][:4]),
        "moments": [m for _, m in moments], "turn": f"{TURN:g}", "periods": periods, "review": groups["review"],
        "moved": [{"name": NAMES[m["currency"]], "from": m["from"], "to": m["to"]} for m in groups["moved"]],
        "weights": [[NAMES[c], round(float(r["weight_percent"]), 1),
                     round(float(now["dollar_capital_flows"].get(c, {"weight_percent": 0})["weight_percent"]), 1), r["group"],
                     round(float(r["trade_usd_millions"]) / 1000, 1)]
                    for c, r in sorted(now["dollar"].items(), key=lambda p: -float(p[1]["weight_percent"]))],
        "trade": round(fsum(float(r["trade_usd_millions"]) for r in now["dollar"].values()) / 1000, 1),
        "flows": summary["capital_flows"], "missing": summary["missing"]}


def signed(value, digits=1):
    size = f"{abs(value):.{digits}f}"
    return ("" if not float(size) else "+" if value > 0 else "\u2212") + size


def described(summary, about):
    """What the page holds, in the form search engines read (schema.org). Only facts the page also shows."""
    return {"@context": "https://schema.org", "@graph": [
        {"@type": "WebSite", "name": summary["name"], "url": ADDRESS},
        {"@type": "Dataset", "name": f"{summary['name']} (beta)", "url": ADDRESS, "sameAs": REPO,
         "description": f"{about} {summary['note']} It is not connected to any stablecoin or other crypto token.",
         "keywords": ["US dollar index", "trade-weighted dollar", "dollar strength", "exchange rates"],
         "variableMeasured": f"Strength of the US dollar, {day(summary['base_date'])} = 100",
         "temporalCoverage": f"{summary['base_date']}/{summary['data_date']}", "dateModified": summary["data_date"],
         "version": summary["version"], "isAccessibleForFree": True}]}


def read_beside(name):
    with open(os.path.join(os.path.dirname(__file__), name), encoding="utf-8") as file:
        return file.read()


def scripts(*names):
    """Scripts to put in a page, without their comments."""
    return "".join(re.sub(r"^//.*\n", "", read_beside(name), flags=re.M) for name in names)


def build(files):
    """The finished page, from the published files: {name in site/: text}."""
    content, summary = data(files), json.loads(files["data/summary.json"])
    periods = summary["series"]["dollar"]["periods"]
    change = lambda period, digits=1: signed(periods[period]["change"], digits) + "%"
    boxes = [("level", f"{summary['series']['dollar']['level']:.1f}", f"Index, {day(summary['base_date'])} = 100"),
             ("", change("1M"), "Month"), ("", change("1W"), "Week"), ("", change("1Y"), "Year"),
             ("day", change("1D", 2), "Day")]
    shown, told = content["periods"][DEFAULT], tested(files["data/tracking.csv"])
    revisions, early = rows(files["data/revisions.csv"]), sooner(files["data/sooner.csv"])
    count = len(content["weights"])
    held = [r for r in rows(files["data/weights.csv"]) if r["series"] == "dollar" and r["effective"] <= summary["data_date"]]
    newest = max(r["effective"] for r in held)
    example, compared = beside_dxy(summary, {r["currency"]: float(r["weight_percent"]) for r in held if r["effective"] == newest},
                                   int(newest[:4]) - 1)
    about = (f"A free index of US dollar strength against {count} currencies, weighted by trade. "
             "Updated every working day, with what moved the dollar.")
    said = notices(summary, content["fed_to"])
    template = read_beside("page.html")
    return render(template, {
        "own_dates": scripts("date-rules.js", "dates.js"), "first_date": summary["base_date"], "last_date": summary["data_date"],
        "first_day": day(summary["base_date"]),
        "head": escape(shown["head"]), "below": shown["below"], "below_plain": re.sub("</?b>", "", shown["below"]),
        "size": shown["size"], "date": day(summary["data_date"], True),
        "day": day(summary["data_date"]), "source": escape(summary["source"]), "version": escape(summary["version"]), "name": escape(summary["name"]),
        "title": escape(f"{summary['name']} (beta): daily trade-weighted US dollar index"), "about": escape(about),
        "address": ADDRESS, "terms": ADDRESS + TERMS, "picture": ADDRESS + PICTURE, "count": str(count),
        "described": json.dumps(described(summary, about), separators=(",", ":")).replace("<", "\\u003c"),
        "sources": "".join(f"<tr><td>{escape(what)}</td><td>{where}</td><td>{escape(covers)}</td></tr>"
                           for what, where, covers in sources(summary, content["fed_to"])),
        "dxy_example": escape(example), "dxy_rows": compared, "dxy_chart": DXY_CHART, "dxy_rules": LINKS["ice"][1],
        "files": link("files"), "embed_code": escape(embed_code()), "claim": escape(told[0]), "tests": escape(told[1]),
        "split_tests": escape(split_tested(files["data/tracking.csv"])),
        "sooner": escape(early[0]), "sooner_misses": escape(early[1]), "sooner_bars": early[2], "repo": REPO, "shown_at": SHOWN_AT,
        "revisions": "Revisions" if revisions else "Revisions (none so far)",
        "stats": "".join(f'<div class="{c}"><dt>{t}</dt><dd>{v}</dd></div>' for c, v, t in boxes),
        "notices": "".join(f'<p class="warn">{escape(text)}</p>' for text in said),
        "data": json.dumps(content, separators=(",", ":")).replace("<", "\\u003c")})


def embed_code():
    """What another website pastes in to show the small chart, with the choices the page starts on."""
    return (f'<iframe src="{ADDRESS}{EMBED}#period={DEFAULT}&theme=light" title="{NAME} (beta): US dollar chart" '
            'width="100%" height="460" style="border:0;max-width:640px" loading="lazy"></iframe>')


def embed(files):
    """The small chart that other websites can show, with the same figures and words as the page."""
    content = data(files)
    shown = {k: {"head": p["head"], "below": re.sub("</?b>", "", p["below"]), "span": f"since {p['from']}", "weekly": k in WEEKLY,
                 "dates": p["line"]["dates"], "ours": p["line"]["ours"]} for k, p in content["periods"].items()}
    drawn = {"address": ADDRESS, "date": content["date"], "late_after": LATE_AFTER, "default": DEFAULT, "periods": shown,
             "files": hashlib.sha256("".join(embed_dates(files).values()).encode()).hexdigest()[:10]}
    return render(read_beside("embed.html"), {
        "own_dates": scripts("date-rules.js", "embed-dates.js"), "name": escape(NAME), "address": ADDRESS, "head": escape(shown[DEFAULT]["head"]), "below": shown[DEFAULT]["below"],
        "day": day(content["date"]), "licences": REPO + "/blob/main/docs/data-guide.md#reusing-the-data", "terms": ADDRESS + TERMS,
        "data": json.dumps(drawn, separators=(",", ":")).replace("<", "\\u003c")})


def terms():
    """The terms of use and disclaimer. They hold no figures, so they change only when terms.html does."""
    changed = datetime.date.fromisoformat(TERMS_CHANGED)
    return render(read_beside("terms.html"), {
        "name": escape(NAME), "address": ADDRESS, "terms": TERMS, "changed": f"{changed.day} {changed:%B %Y}", "repo": REPO,
        "revisions": SHOWN_AT + "data/revisions.csv", "guide": REPO + "/blob/main/docs/data-guide.md",
        "history": REPO + "/commits/main/dollarindex/terms.html"})


def embed_dates(files):
    """What the small chart reads when a site chooses its own dates: {name in site/: text}.

    The index and its weights are in one file. The currencies' levels, needed only on the first and last day, are split by year.
    """
    table, held = rows(files["data/series.csv"]), {}
    dates, ours = [r["date"] for r in table], column(table, "dollar")
    for r in rows(files["data/weights.csv"]):
        if r["series"] == "dollar" and r["effective"] <= dates[-1]:
            held.setdefault(r["effective"], {})[r["currency"]] = float(r["weight_percent"])
    header, *lines = files["data/currencies.csv"].splitlines()
    years = {}
    for text in lines:
        years.setdefault(text[:4], [header]).append(text)
    base = {"dates": dates, "levels": ours, "weights": sorted(held.items()), "marked": [i for i, _ in big_moments(dates, ours)]}
    return {"embed/days.json": json.dumps(base, separators=(",", ":")) + "\n",
            **{f"embed/{year}.csv": "\n".join(part) + "\n" for year, part in years.items()}}


def for_crawlers(files):
    """What search engines ask for besides the page: {name in site/: text}."""
    changed = json.loads(files["data/summary.json"])["data_date"]
    return {
        "sitemap.xml": '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                       f"  <url><loc>{ADDRESS}</loc><lastmod>{changed}</lastmod></url>\n"
                       f"  <url><loc>{ADDRESS}{TERMS}</loc><lastmod>{TERMS_CHANGED}</lastmod></url>\n</urlset>\n",
        "robots.txt": f"User-agent: *\nAllow: /\n\nSitemap: {ADDRESS}sitemap.xml\n"}


def render(template, fields):
    """Fill the template's {{places}}, each of which must have a value, and the other way round."""
    wanted = set(re.findall(r"{{(\w+)}}", template))
    if wanted != set(fields):
        raise ValueError(f"the page template and its values differ: {', '.join(sorted(wanted ^ set(fields)))}")
    return re.sub(r"{{(\w+)}}", lambda m: fields[m.group(1)], template)
