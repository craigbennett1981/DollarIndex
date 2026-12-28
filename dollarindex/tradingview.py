"""The TradingView indicator: our weights, applied to TradingView's own exchange rates. See "TradingView indicator" in docs/index-spec.md.

TradingView cannot read our files, so the weights are written into the indicator, which is rebuilt with the page.
"""
from bisect import bisect_left

from . import NAME, VERSION

FILE = "data/open-dollar-index.pine"
FEED = "FX_IDC"  # TradingView's name for the ICE rates, the one feed that has every currency in the index
PER_CURRENCY = {"AUD", "EUR", "GBP"}  # quoted as dollars per unit, so their moves count the other way round

SCRIPT = """\
//@version=6
// {name} (beta): the US dollar against its main trading partners' currencies, weighted by US trade.
// Spec {version}, weights to the September {year} review. Built automatically; do not edit by hand.
//
// The weights are the {name}'s own. The exchange rates are TradingView's, read at another time of day,
// so this line follows the published index closely but does not match it exactly.
// Weights change each September. An older copy of this script keeps using the old ones.
// Experimental, not for decisions. Not an official index, and not investment advice.
// Copyright (c) 2026 Craig Bennett. Free to use, change and share under the MIT licence, with this notice kept.
indicator("{name} (beta)", "{name}", precision = 2)

if not timeframe.isdaily or timeframe.multiplier != 1
    runtime.error("This index is worked out from daily moves. Please switch the chart to 1 day.")

// Each currency's move since the day before, as a log change. Up means a stronger dollar.
move(string pair) =>
    float rate = request.security("{feed}:" + pair, "1D", math.log(close), ignore_invalid_symbol = true)
    rate - rate[1]

array<string> codes = array.from({codes})
array<float> moves = array.from(
{moves})

// The trading day of this bar and of the one before.
int today = time_tradingday
int before = nz(today[1])

// The day each set of weights begins, and the weights in percent, in the order of the codes above.
int review = {reviews}
array<float> weights = switch review
{weights}

// The index begins at the first of these days on the chart, from its published value.
array<int> starts = array.from({starts})
array<float> values = array.from({values})

var float index = na
bool begun = not na(index)
string missing = ""
if begun
    float total = 0.0
    for [i, weight] in weights
        if weight > 0
            float change = moves.get(i)
            if na(change)
                missing += " " + codes.get(i)
            else
                total += weight * change
    index *= math.exp(total / 100)
else
    for [i, start] in starts
        if today == start or (before > 0 and before < start and today > start)
            index := values.get(i)

plot(index, "{name}", color.new(#1f5fd6, 0), 2)

// Problems are shown on the chart, never hidden.
var table notes = table.new(position.bottom_right, 1, 1)
if barstate.islast
    string note = ""
    if na(index)
        note += "This chart's history is too short for the index to begin.\\n"
    if missing != ""
        note += "No rate, so counted as unchanged:" + missing + "\\n"
    if syminfo.type != "forex"
        note += "Use a currency chart, such as EURUSD. On others, values can run a day late.\\n"
    if today >= {stale}
        note += "Newer weights are due. Look for an update to this script.\\n"
    note += "Beta. Not for decisions."
    table.cell(notes, 0, 0, note, text_color = chart.fg_color, text_size = size.small, text_halign = text.align_right)
"""


def day(date):
    year, month, number = map(int, date.split("-"))
    return f'timestamp("UTC", {year}, {month}, {number}, 0, 0)'


def pair(currency):
    return currency + "USD" if currency in PER_CURRENCY else "USD" + currency


def script(schedule, dates, index):
    """The indicator's text, from the headline's weights and its published values."""
    codes = sorted({c for _, held in schedule.steps for c in held})
    steps = [(d, held) for d, held in schedule.steps if d <= dates[-1]]
    # One starting point for each review, the last day before its weights begin; the first is the index's own start.
    begins = [0, *(bisect_left(dates, d) - 1 for d, _ in steps if d > dates[0])]
    last = int(steps[-1][0][:4])
    reviews = "".join(f"today >= {day(d)} ? {d[:4]} : " for d, _ in reversed(steps[1:])) + steps[0][0][:4]
    return SCRIPT.format(
        name=NAME, version=VERSION, year=last, feed=FEED,
        codes=", ".join(f'"{c}"' for c in codes),
        moves=",\n".join(f'     {"-" if c in PER_CURRENCY else ""}move("{pair(c)}")' for c in codes),
        reviews=reviews,
        weights="\n".join(f"    {d[:4]} => array.from({', '.join(f'{100 * held.get(c, 0):.4f}' for c in codes)})" for d, held in steps),
        starts=", ".join(day(dates[i]) for i in begins), values=", ".join(f"{index[i]:.4f}" for i in begins),
        stale=day(f"{last + 1}-10-01"))
