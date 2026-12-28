# Guide to the data files

Everything on [opendollarindex.com](https://opendollarindex.com/) is drawn from the files below. They are free to use, need no key or sign-up, and are updated with the page.

> **Beta: experimental, not for decisions.** This is not an official index. Past values can change; [each change is logged](#when-values-change). Not investment advice.

## Quick start

Each file has a fixed address, `https://opendollarindex.com/data/` followed by its name.

```python
import csv, io, urllib.request

text = urllib.request.urlopen("https://opendollarindex.com/data/series.csv").read().decode()
latest = list(csv.DictReader(io.StringIO(text)))[-1]
print(latest["date"], latest["dollar"])
```

With pandas:

```python
import pandas as pd

series = pd.read_csv("https://opendollarindex.com/data/series.csv", index_col="date", parse_dates=True)
```

Web pages on other sites can read the files directly too.

## Which file do I want?

| To get | Use |
|---|---|
| The index, every day since 31 January 2011 | [`series.csv`](#seriescsv), column `dollar` |
| Only today's figures | [`summary.json`](#summaryjson) |
| What moved the dollar | [`contributions.json`](#contributionsjson) |
| The dollar against one currency | [`currencies.csv`](#currenciescsv) |
| How much each currency counts | [`weights.csv`](#weightscsv) |
| What has been revised | [`revisions.csv`](#revisionscsv) |
| How well the index follows the Fed's | [`tracking.csv` and `sooner.csv`](#trackingcsv-and-soonercsv) |
| A ready-made chart for your website | [Copy the code](https://opendollarindex.com/#embed) from the page |
| A line on a TradingView chart | [`open-dollar-index.pine`](#tradingview) |

## Read this first

- **Higher means a stronger dollar,** in every file.
- **Levels start at 100** on 31 January 2011. A level of 139 means the dollar is 39% stronger than on that day. The level itself has no other meaning, so compare changes, not levels, with other indexes.
- **Changes are in percent, and contributions in percentage points.**
- **Dates** are written `2026-12-24`. There is a row for each day the ECB publishes rates, once the Bank of Canada has rates for it or a later day. Weekends and most public holidays have no row.
- **An empty cell means there is no figure,** never zero.
- **Currencies** use their three-letter ISO codes: `EUR`, `MXN`, `CNY`.
- **Not adjusted for inflation.**

## When they update

On most working days, between about 16:47 and 20:00 in New York. After a Canadian holiday the next update adds both days. The site allows copies to be kept for ten minutes, so there is no need to ask more often than that. `data_date` in `summary.json` is the date of the latest figures.

Columns are never renamed or removed; new ones may be added. **Read columns by name, not by position.** Weights and groups change once a year, in September.

## The files

### series.csv

[See it on GitHub](../site/data/series.csv). One row a day.

| Column | What it is |
|---|---|
| `date` | The day |
| `dollar` | **The Open Dollar Index.** The dollar against all its currencies, weighted by US trade |
| `dollar_capital_flows` | The same currencies, weighted by cross-border investment instead. A comparison, not the headline |
| `dollar_risk_sensitive` | The dollar against currencies that tend to fall when markets are nervous |
| `dollar_safe_haven` | The dollar against currencies that tend to rise when markets are nervous |
| `dollar_managed` | The dollar against currencies that are managed or have no known regime |
| `fed_broad` | The Federal Reserve's broad dollar index, rescaled to 100 on 31 January 2011 |
| `dollar_advanced` | The dollar against the currencies of advanced economies |
| `dollar_emerging` | The dollar against the currencies of emerging economies |
| `fed_advanced` | The Fed's index for advanced foreign economies, rescaled the same way |
| `fed_emerging` | The Fed's index for emerging market economies, rescaled the same way |

The Fed publishes about once a week, so the three `fed_` columns are empty for the latest days, and on days it has no figure. **They are the Fed's figures, not ours.** For the originals, use [FRED](https://fred.stlouisfed.org/series/DTWEXBGS).

The members of each group can change every September. A group's line follows whichever currencies were in it at the time.

### currencies.csv

[See it on GitHub](../site/data/currencies.csv). One row a day: `date`, then one column for each currency that has ever been in the index, named by its code. Each holds the dollar's level against that currency, 100 on 31 January 2011. `VND`, the Vietnamese dong, is empty before 4 January 2021 and is 100 on that day.

These are levels, not exchange rates. They say how far the dollar has moved, not how many pesos it buys. A currency is listed even in years when it was not in the index; `weights.csv` says when it was.

### weights.csv

[See it on GitHub](../site/data/weights.csv). One row for each currency, at each yearly review.

| Column | What it is |
|---|---|
| `series` | `dollar` for the headline, or `dollar_capital_flows` |
| `effective` | The first day the weight applies. It covers the move from the day before to this day, and stays in force until the next date for the same series |
| `currency` | Currency code |
| `weight_percent` | Its weight. Weights add up to 100 for each series and date |
| `group` | `risk-sensitive`, `safe haven`, `managed or unclassified` or `neither`. Headline only |
| `trade_usd_millions` | The US trade behind the weight, for the year before the review, in millions of dollars. Headline only |

**Rebuilding the index.** Multiply yesterday's level by each currency's move, today's level in `currencies.csv` divided by yesterday's, raised to the power of its weight as a fraction. The [method](index-spec.md#calculation) has a worked example.

### contributions.json

[See it on GitHub](../site/data/contributions.json). Series, then period, then currency:

```json
{"dollar": {"1M": {"EUR": 0.532, "MXN": 0.388}}}
```

Here the euro added 0.532 percentage points to the index's change over the month. A minus sign means it pulled the index down. The figures for a period add up to the index's change over it, apart from rounding.

Periods end on `data_date`: `1D` is since the previous row, `1W` a week, `1M` a month, `1Y` a year, `5Y` five years, and `All` since 31 January 2011.

### summary.json

[See it on GitHub](../site/data/summary.json). The latest figures only.

| Field | What it is |
|---|---|
| `name`, `status`, `version`, `note`, `source` | The index's name, `beta`, the version of the method, the warning, and the credit line |
| `data_date`, `base_date` | The latest day, and the day that equals 100 |
| `weights_overdue` | `true` if this year's new weights are late |
| `series` | For `dollar` and `dollar_capital_flows`: the latest `level`, and `periods` |
| `currency_groups` | Members, weight, change and contribution of each group, and what moved between groups at the last review |
| `economies` | The same for advanced and emerging economies |
| `missing` | Countries left out for lack of a daily rate, and their share of trade |
| `capital_flows` | The year behind the capital-flow weights, and how uncertain the euro's is |

In each entry of a series' `periods`:

- `from` is the day the period starts, and `change` the change since then in percent;
- `breadth` is the share of the basket, by weight, against which the dollar rose, in percent;
- `breadth_leaves_out` lists currencies with no rate when the period began;
- `smaller_moves` gives the percent of earlier moves over the same length of time that were smaller, and how many there were. Headline only, for a week, a month and a year.

### revisions.csv

[See it on GitHub](../site/data/revisions.csv). One row for each series changed by a revision.

| Column | What it is |
|---|---|
| `found` | The day the change was made |
| `series` | The column that changed |
| `first_date`, `last_date`, `days` | The first and last days affected, and how many |
| `largest_on`, `old`, `new` | The day that changed most, with its value before and after |
| `reason` | Why |

### tracking.csv and sooner.csv

[Tracking](../site/data/tracking.csv) and [sooner](../site/data/sooner.csv) on GitHub. Results of our tests, one per row, with the pass mark set in advance. The method explains [how closely the index follows the Fed's](index-spec.md#does-it-track-the-fed) and [how well it estimates the Fed's figure early](index-spec.md#does-it-get-there-sooner).

| Column | What it is |
|---|---|
| `index` | In `tracking.csv`: `dollar`, its `advanced` and `emerging` parts, the `split` between them, or `fed_weights`, our rates with the Fed's weights |
| `fed_values` | In `sooner.csv`: the Fed's figures as they stand `today`, or as `first printed` |
| `first`, `last` | The days covered |
| `measure`, `result` | What was measured, and the answer |
| `rule`, `limit`, `at_least` | The pass mark. In `sooner.csv` it is always a minimum |
| `passes` | `True` or `False`; empty if the figure was not judged |
| `on` | The day of the largest error |

## When values change

A source can correct a past rate, and we can improve the method. One corrected rate moves every later day, so **keep the date you downloaded the file** if you need to repeat your work. Every version of every file is in the [history on GitHub](https://github.com/craigbennett1981/DollarIndex/commits/main/site/data). Changes of 0.0001 are rounding and are not logged.

## TradingView

[`open-dollar-index.pine`](../site/data/open-dollar-index.pine) draws the index on a [TradingView](https://www.tradingview.com/) chart. TradingView cannot read our files, so the script carries our weights and applies them to TradingView's own exchange rates.

1. Open the script on GitHub and copy all of it.
2. In TradingView, open a **daily** chart of a currency pair, such as EURUSD.
3. Open the Pine Editor, replace what is there with the script, and choose "Add to chart".

**It will not match our figures exactly.** TradingView's day ends at a different time from ours, and its rates come from a different source. To show how much that can matter, we rebuilt the index on the ECB's rates alone, which are read earlier in the day. Since May 2017, when our own rates changed to New York time, that line was within 0.3% of the published one on 96% of days, and never more than 1.3% away. TradingView's may differ by more or less. The current day's value also moves until the day ends.

The weights change each September, and a copy you have pasted keeps the old ones. The script says so on the chart once they are out of date.

**Checked on TradingView on 28 December 2026.** From mid-2019 to then, its line was about 0.2% from ours on average, measured from screenshots.

## Reusing the data

<!-- terms -->
**Our own work is free to use, including commercially, if you credit us.** The figures we calculate and this guide are under [Creative Commons Attribution 4.0](https://creativecommons.org/licenses/by/4.0/). The code, and the TradingView script, are under the [MIT licence](../LICENSE). This covers what we made. It does not change the terms of the sources below. The [terms of use and disclaimer](https://opendollarindex.com/terms.html) apply too: the figures come without any promise that they are right or on time.
<!-- /terms -->

Suggested credit:

> Open Dollar Index (beta), opendollarindex.com, data to 24 December 2026, downloaded 28 December 2026.

If you change the figures, say so. Please don't present the index as official, or as approved by any of the sources.

**The sources have their own terms.** We publish our own calculations, not their exchange rates. If you publish something built on ours, pass their credits on too:

> Based on data from the Bank of Canada; ECB statistics; the Central Bank of the Republic of China (Taiwan), under the [Open Government Data License, version 1.0](https://data.gov.tw/license); and Norges Bank, under the [Norwegian Licence for Open Government Data (NLOD) 2.0](https://data.norge.no/nlod/en/2.0). Changed by the Open Dollar Index: converted to rates against the US dollar and combined into indexes. Trade: US Census Bureau and Bureau of Economic Analysis.

| Source | Used for | What it asks |
|---|---|---|
| [Bank of Canada](https://www.bankofcanada.ca/terms/) | Most rates from May 2017 | Credit it, say what was changed, and don't suggest it endorses you. If you sell something containing its data, tell buyers the data is free on its site |
| [ECB](https://www.ecb.europa.eu/stats/ecb_statistics/governance_and_quality_framework/html/usage_policy.en.html) | Rates before then, and some since | Credit it, and don't modify its statistics. Its policy does not mention figures calculated from them, so never call ours ECB statistics |
| [Taiwan's central bank](https://data.gov.tw/en/license) | The Taiwan dollar, when the Bank of Canada has no rate | Credit it and name the licence. Without the credit, the permission lapses |
| [Norges Bank](https://data.norge.no/nlod/en/2.0) | The Vietnamese dong | Credit it, name the licence, and say what was changed |
| [Federal Reserve](https://www.federalreserve.gov/disclaimer.htm) | The three `fed_` columns | Generally in the public domain. Credit the Board of Governors |

This is our reading of their terms on 28 December 2026, not legal advice. The [method](index-spec.md#data-sources) lists every other source, including those behind the capital-flow weights and the groups.

## Something wrong or missing?

Open an [issue on GitHub](https://github.com/craigbennett1981/DollarIndex/issues).
