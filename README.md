# Open Dollar Index (beta)

> **Beta: experimental, not for decisions.** This is not an official index, and nothing here has been shown to beat the Federal Reserve's broad dollar index. Methods, weights and past values may change without notice. Not investment advice, and not affiliated with the Federal Reserve or any data source.

The Open Dollar Index measures the strength of the US dollar every working day. It shows what moved the dollar and how broad the move was.

## How it works

1. **Choose the currencies.** Include each currency with at least about 0.5% of US trade and a free official daily rate. There are 24 today.
2. **Weight them by trade.** A currency's weight is its share of US imports plus exports of goods and services, leaving out oil, gold and military goods. The largest are the euro (21.8%), Mexican peso (14.7%), Canadian dollar (11.8%) and Chinese yuan (7.8%).
3. **Combine the daily moves.** Each working day, multiply yesterday's index by the dollar's move against each currency, raised to the power of that currency's weight:

   ```
   index today = index yesterday × product of (rate today / rate yesterday) ^ weight
   ```

   Rates are foreign currency per dollar, so a higher index means a stronger dollar. It starts at 100 on 31 January 2011 and is not adjusted for inflation.
4. **Update the weights each September,** using the previous year's trade. New weights apply only to later moves, so changing them never makes the index jump.

**Example:** with weights of 50%, 30% and 20%, and dollar moves of +1%, −2% and 0%, the index goes from 100 to 100 × 1.01^0.5 × 0.98^0.3 × 1.00^0.2 = 99.89.

The same sums show how much each currency added to the move, and what share of the basket the dollar rose against. The page also says how large a move is, by comparing it with every earlier move over the same length of time since 2011. It splits the move between advanced and emerging economies, using the Fed's list, and into risk-sensitive, safe-haven and managed currencies, and shows a second line weighted by capital flows instead of trade. Choose a set period or pick your own two dates, and share a link to them. Pick any currency to see how the dollar has moved against it, why the index moved by a different amount, what the currency added to it and how its weight has changed. The main chart marks the highs and lows from which the dollar then moved 8% or more the other way, with a sourced note on what was happening at the time. The [spec](docs/index-spec.md) has the full rules.

## Compared with the DXY and the Fed's indexes

All four are weighted geometric averages. They differ mainly in which currencies they hold and how they weight them.

| | Open Dollar Index | Fed broad | Fed advanced economies | DXY |
|---|---|---|---|---|
| Currencies | 24 | 26 | 7 | 6 |
| Weights | US trade in goods and services | US trade in goods and services | The broad index's weights, for these 7 only | Based on 1973 trading partners |
| Weights change | Every September | Every year | Every year | Fixed |
| Euro's weight | 21.8% | 21.0% | About 43% | 57.6% |
| Includes China and Mexico | Yes | Yes | No | No |
| Updated | Every working day | Daily values, published weekly | Daily values, published weekly | Continuously during trading |

Change in the dollar to 18 December 2026:

| | Open Dollar Index | Fed broad | Fed advanced economies |
|---|---:|---:|---:|
| 1 month | +2.3% | +2.2% | +2.0% |
| 1 year | +5.3% | +4.9% | +7.1% |
| 5 years | +9.2% | +8.7% | +10.0% |
| Since 31 January 2011 | +39.7% | +40.3% | +38.1% |
| Correlation with Fed broad, 21-day changes | 0.992 | – | 0.918 |

- **Fed broad** is the closest relative and the official measure. We follow its approach to weights, so a close match shows this index was built correctly, not that it is better. This index passed all five of our [tracking tests](docs/index-spec.md#does-it-track-the-fed). It lacks five of the Fed's currencies, together about 2.2% of trade. Single-day moves have a correlation of 0.95 since May 2017, when our rates become averages of the New York day. Before that they match less well, because the ECB sets its rates about four hours before the Fed reads its own.
- **Sooner, on past data.** This was tested on an earlier version, with ECB rates. From 2019 to 2026, the Fed's last published value plus our index's change since then predicted the Fed's value for the same day with 54% less error than assuming no change, and 25% less than a DXY scaled to fit. Half the predictions were within 0.16 points; the worst missed by 1.75. A [second test](docs/index-spec.md#does-it-get-there-sooner) on data since launch will take about six months and uses the new exchange rates.
- **Fed advanced economies** leaves out emerging markets, so it misses much of US trade.
- **DXY** is the one markets quote and trade. It holds only six currencies, all from advanced economies, and the euro is more than half of it. It leaves out China and Mexico, so it can part ways with this index when the dollar moves differently against advanced and emerging economies. We don't show its values, because ICE does not allow them to be republished without its permission. TradingView has a [DXY chart](https://www.tradingview.com/symbols/TVC-DXY/).

Sources: [ICE methodology](https://www.ice.com/publicdocs/data/ICE_FX_Indexes_Methodology.pdf), [Fed weights](https://www.federalreserve.gov/releases/h10/weights/), [Fed method](https://www.federalreserve.gov/econres/notes/feds-notes/revisions-to-the-federal-reserve-dollar-indexes-20190115.htm). Not affiliated with ICE.

## Status

The page is live at <https://opendollarindex.com/> and updates every working day. It is built in `site/`.

**An [earlier design](docs/archive/index-spec-v0.11.md) had two indices, Economic and Market, and both failed validation.** The Economic Index matched the Federal Reserve's broad dollar index at explaining US import prices and exports, but did not beat it. The Market Index was worse than the Fed's at tracking financial stress, volatility and credit spreads. For all of these uses, prefer the Fed's index. Their code and results are kept in `docs/archive/first-design.tar.gz` and `data/validation/`, not in the current project.

## Using the data

The [guide to the data files](docs/data-guide.md) explains every file and column, how to load them, the credit to give, and how to draw the index on a TradingView chart.

## Putting the chart on your website

Paste this where you want it. It updates itself, and is free to use, including commercially.

```html
<iframe src="https://opendollarindex.com/embed.html#period=1M&theme=light" title="Open Dollar Index (beta): US dollar chart" width="100%" height="460" style="border:0;max-width:640px" loading="lazy"></iframe>
```

`period` can be `1W`, `1M`, `1Y`, `5Y` or `All`, and `theme` can be `light`, `dark` or `auto`, which follows the reader's device. For your own dates, put `from` in place of `period`, as in `#from=2024-11-05&to=2025-01-20&theme=light`. Leave out `to` and the chart keeps running to the latest day. The [page](https://opendollarindex.com/#embed) writes the code for you and shows how it will look.

## Use

Needs Python 3.9 or later and nothing else.

```sh
python3 -m dollarindex fetch   # download new ECB, Canadian, Taiwan and Norwegian rates, and the Fed's indexes
python3 -m dollarindex inputs  # yearly: download trade and holdings data, rebuild data/inputs/
python3 -m dollarindex groups  # yearly: put each currency in a group, using the VIX
python3 -m dollarindex build   # write the page and its data to site/
python3 -m dollarindex track   # test how closely the index follows the Fed's
python3 -m dollarindex check   # verify what was built
python3 -m unittest            # run the tests, offline
```

`build` stops if a published value would change and no source was revised that day. If the change is right, give the reason: `python3 -m dollarindex build "the reason"`. It goes in `site/data/revisions.csv`.

`check` stops on any daily currency move over 10% that has no line in `data/reviewed-moves.csv`. Confirm the move against a second source, then add the line.

`inputs` keeps its downloads in `data/raw/`, which is not committed. For a new year, delete that folder, add the new Treasury survey file to `SURVEYS` in `dollarindex/sources.py`, and run it again. Past weights may shift, because the sources revise their history. `regimes.csv` is updated by hand when the IMF publishes.

## Files

| Path | Contents |
|---|---|
| `dollarindex/calc.py` | Index, contributions and breadth |
| `dollarindex/headline.py` | The headline index: September reviews, trade weights, the capital-flow comparison and Fed tracking tests |
| `dollarindex/groups.py` | Risk-sensitive, safe-haven and managed currencies |
| `dollarindex/economies.py` | Advanced and emerging economies, and their tests against the Fed's two indexes |
| `dollarindex/page.py` | The page's wording and figures, from the published files |
| `dollarindex/page.html` | The page's layout |
| `dollarindex/embed.html` | The layout of the small chart for other websites |
| `dollarindex/terms.html` | The terms of use and disclaimer. When its wording changes, change `TERMS_CHANGED` in `page.py` too |
| `dollarindex/date-rules.js` | The rules for any two dates, shared by the page and the small chart |
| `dollarindex/embed-dates.js` | The small chart's figures for a site's own dates |
| `dollarindex/dates.js` | The figures for a visitor's own dates, worked out in the browser |
| `site/` | The finished page, and the files it offers for download |
| `docs/data-guide.md` | For people who want to use the data: every file and column, and the terms |
| `dollarindex/tradingview.py` | Writes the TradingView indicator, `site/data/open-dollar-index.pine`, with the current weights |
| `docs/share-picture.html` | The picture shown with shared links. `site/share.png` is a 1200 by 630 screenshot of it |
| `site/favicon.svg` | The icon in browser tabs. `site/favicon.ico` and `site/apple-touch-icon.png` are made from it |
| `data/fed/` | The Fed's broad, advanced and emerging indexes, for comparison |
| `dollarindex/taiwan.py` | Taiwan dollar download and parsing |
| `dollarindex/norway.py` | Vietnamese dong download and parsing, from Norway's central bank |
| `dollarindex/canada.py` | Bank of Canada download, parsing, and joining its rates to the others |
| `dollarindex/ecb.py` | ECB download, parsing and comparison with stored rates |
| `dollarindex/sources.py` | Trade and holdings files, turned into the tables in `data/inputs/` |
| `dollarindex/weights.py` | Holdings by currency, and the rules for joining and leaving |
| `dollarindex/fred.py` | Series from FRED, and weekly averages |
| `data/validation/` | Fed tracking results (`tracking.csv`), the test of getting there before the Fed (`sooner.csv`), and the first design's results |
| `docs/archive/` | The first design: its spec, mockup, code and inputs |
| `data/inputs/` | Trade and holdings by country, with the address and checksum of every file used; IMF exchange-rate regimes, entered by hand; the currency groups |
| `data/canada/` | Bank of Canada rates as published, and a log of any later changes |
| `data/ecb/` | ECB rates as published, and a log of any the ECB later changes |
| `research/sooner.py` | How well the index predicts the Fed's value for the same day, before the Fed publishes it |
| `research/new_york.py` | Whether rates averaged over the New York day follow the Fed's daily moves better than the ECB's. The study behind the switch |
| `research/move_size.py` | Whether the Fed's index would call the same moves unusual |
| `research/value_added.py` | How different the index would be if trade were counted where value is made |
| `data/value-added/` | The OECD figures that study uses, with their credit and terms |
| `research/group_record.py` | How the dollar has moved against each group when markets were nervous |
| `research/flow_choices.py` | How much the capital-flow line depends on choices about the data |
| `data/taiwan/` | Taiwan dollar daily closes, and a log of any later changes |
| `data/fed/h10-first-prints.csv` | The Fed's index as first printed in each weekly release since February 2019, with the release dates |
| `data/norway/` | The kroner rates behind the Vietnamese dong, and a log of any later changes |
| `data/weights/fed-broad.csv` | Fed broad index weights, used for testing |

## Terms of use

The figures we calculate are free to use under Creative Commons Attribution 4.0, and the code under the [MIT licence](LICENSE). Neither comes with any promise. Read the [terms of use and disclaimer](https://opendollarindex.com/terms.html).

## Sources

Exchange rates: Bank of Canada, from May 2017, converted by us to rates against the US dollar. Source: ECB statistics. Dollar rates and indices are our own calculations. Taiwan dollar: Central Bank of the Republic of China (Taiwan). Vietnamese dong: Norges Bank. Trade: US Census Bureau and Bureau of Economic Analysis. Trade in value added, for one study: OECD (2026), [Trade in Value Added (TiVA) 2026 edition](https://www.oecd.org/en/tiva.html), adapted. Holdings and bank positions: US Treasury. Equity by nationality: Bertaut, Bressler and Curcuru, Federal Reserve Board. Test weights, test rates and the broad dollar index: Board of Governors of the Federal Reserve System, the rates and index via FRED. Exchange-rate regimes: IMF. VIX: Cboe, via FRED. The first design also used BIS turnover, and data from the Kansas City Fed, BLS, BEA, IMF and Moody's via FRED.
