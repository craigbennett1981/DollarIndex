> **Superseded on 2026-12-28 by [v1.0](../index-spec.md).** Kept as the record of the first design, its tests and its results.

# Dollar index specification

Status: draft v0.11, 2026-12-28. Both indices are built and **both failed validation**. The [Economic Index](#economic-index-result) matched the Fed's broad index without beating it. The [Market Index](#market-index-result) did clearly worse than the Fed's. Under the [decision rules](#decision-rules), neither is published. Steps 1 to 5 of the [build order](#suggested-build-order) are done. Values marked **(proposed)** are judgement calls awaiting a decision; the ones that matter most are collected in [Open decisions](#open-decisions).

## Purpose

Measure the strength of the US dollar better than the Federal Reserve's broad index does. Two uses pull the design in opposite directions, so there are two indices, built from the same data and calculator:

- The **Economic Index** measures the dollar against the currencies the US economy is exposed to, through both trade and capital flows. It is the headline: "the index" without qualification means this one.
- The **Market Index** measures the dollar against liquid, floating currencies, weighted mainly by capital flows, so that it responds quickly to market moves.

They are never averaged into one number. A compromise would dull the market signal with managed currencies and distort the economic measure by dropping major trading partners.

Both are relative. If every currency loses purchasing power together, they stay flat. A companion series covers that case (see [Published series](#published-series)).

The output is a free public web page, described in [Publishing](#publishing) and [Page design](#page-design).

Out of scope for v1: intraday values, a tradable product, forecasts. Intraday values would be a later addition to the Market Index only.

## The two indices

| | Economic Index | Market Index |
|---|---|---|
| Currencies | All that meet the selection rules, including managed ones | Only those that also float and pass the liquidity test |
| Blend | 50% trade, 50% financial (proposed) | 20% trade, 80% financial (proposed) |
| Cap per currency | 25% (proposed) | 35% (proposed) |
| Versions | Nominal daily, real monthly | Nominal daily |
| Judged on | US import prices and exports | Financial conditions |

The data, smoothing, reweighting date, daily rate time and formula are the same for both, so a gap between them comes from currencies, weights and caps, not from timing.

## Why not the Fed's broad index

| | Fed broad index | Economic Index | Market Index |
|---|---|---|---|
| Currencies | 26 | Set by rule | Set by rule, floating only |
| Weights | Annual, trade only | Annual, trade and financial | Annual, mainly financial |
| Euro weight | 21.0% (2026) | At most 25% (proposed) | At most 35% (proposed) |
| China | 10.9% (2026) | Included | Excluded; managed at every review so far |
| Mexico | 14.8% (2026) | Included | Included |

The Fed index has broad coverage, but its weights are shares of goods and services trade [1, 2], so they ignore capital flows. Adding those is the main claim of both indices, and the [validation](#validation) section reports that it did: neither index beat the Fed's.

## Published series

| Series | Frequency | Definition |
|---|---|---|
| **Economic Index** (headline) | Daily | Nominal, economic blend, all eligible currencies |
| **Market Index** | Daily | Nominal, market blend, floating and liquid currencies |
| Economic Index, real | Monthly | Economic Index adjusted for relative consumer prices |
| Trade | Daily | Economic Index currencies and cap, trade weights only |
| Financial | Daily | Economic Index currencies and cap, financial weights only |
| Market gap | Daily | How far the Market Index has moved relative to the Economic Index |
| Contributions | Daily | How much each currency added to or took from each index's move |
| Breadth | Daily | Share of each index's weight against which the dollar rose |
| Uncertainty range | Daily | How far each index's change varies under other reasonable settings |
| Purchasing power | Monthly | Inverse of US consumer prices; a companion, never blended into an index |

Both indices and their component series are set to 100 on the same base date. A higher value means a stronger dollar. The gap starts at zero:

```
gap(t) = 100 × ln( Market(t) / Economic(t) )
```

A rising gap means the dollar has gained more against liquid, floating currencies than against the broader economic basket. That suggests a move concentrated in financial markets, but managed currencies and the different caps also contribute, so the gap is a prompt to investigate, not a finding. Its level depends on the base date; its changes do not.

## Currency selection

### Rules for both indices

1. The unit is the currency, not the country. Euro area members are combined.
2. A currency enters an index when its weight under that index's blend, before capping, is at least 0.5% at two consecutive annual reviews **(proposed)**.
3. It leaves when that weight is below 0.4% at two consecutive reviews **(proposed)**. The gap between the two thresholds prevents churn.
4. It must have a daily market rate that a user could have traded at. If the official rate fails that test, use an offshore or parallel rate; if there is none, exclude the currency and record why.
5. Jurisdictions that use the dollar have no exchange rate to measure and are excluded.

Rule 4 has a working definition for v1: the currency has an ECB reference rate. It says nothing about whether a user could trade at that rate, so a stricter test remains an [open decision](#open-decisions).

The first review, in 2011, has no earlier review to compare with, so its own weights decide membership.

For rules 2 and 3, weights are shares among all currencies passing rules 4 and 5, plus rules 6 and 7 for the Market Index.

### Extra rules for the Market Index

6. **Floating.** The latest IMF classification published before the review puts the currency's regime in the "floating" or "free floating" category.
7. **Liquid.** The currency is on one side of at least 1% of global foreign exchange turnover in the latest BIS triennial survey **(proposed)**. Shares in that survey total 200%, because every trade has two currencies.
8. **Suspension.** If a member has no tradable rate for five consecutive business days **(proposed)**, remove it from the next business day and rescale the rest. It can return only at an annual review. The Economic Index instead falls back to rule 4.

### Market Index members

Rules 6 and 7 were applied at each review with the IMF edition and BIS survey already published by then. The tables are in `data/inputs/regimes.csv` and `turnover.csv`.

| Currency | In the index from the February review of |
|---|---|
| Euro, yen, pound, Canadian dollar, Australian dollar, Mexican peso, Korean won, Swedish krona, Norwegian krone | 2011, throughout |
| Swiss franc | 2011 to 2012, 2018 to 2022, and 2026 |
| Indian rupee | 2018 |
| Brazilian real | 2015 to 2022 |
| Turkish lira | 2015 to 2021 |
| South African rand | 2015 to 2016, and 2021 to 2022 |

- **The Swiss franc** leaves whenever the IMF calls it managed: during the 2011 to 2015 floor against the euro, and from May 2020 to January 2022. Because IMF reports arrive a year or more late, it is out from 2013 to 2017 and from 2023 to 2025. A currency that stops qualifying leaves at once, and needs two reviews to return.
- **The New Zealand dollar** is liquid and floating but never reaches the 0.5% weight.
- **The Russian rouble** would have joined in 2017, at a weight below 1%, until the ECB stopped quoting it in March 2022. It is left out because v1 only covers currencies the ECB quotes today. That is hindsight, and a small departure from the rules.
- **The Indian rupee** is still "floating" in the latest IMF annual report, but separate IMF reports have called it managed since late 2023. The annual report decides, so that all currencies are judged on one source. Leaving the rupee out does not change the validation result.
- **Brazil** clears the 2016 turnover threshold at 1.0004%, and India misses in 2013 at 0.985%. The turnover shares are today's revised figures, so a borderline case could have gone the other way at the time.

**Four IMF editions could not be read in full:** 2010, 2011, 2015 and 2021. For the Swiss franc, which matters most, other IMF reports settle those years. Most other entries are inferred, because the currency was floating in the editions either side. The `basis` column marks which is which.

### Managed currencies

Pegged and tightly managed currencies stay in the Economic Index, because those are the prices trade and investment happen at. They mute market moves, so rule 6 keeps them out of the Market Index. Using the IMF's classification avoids relying on our own judgement.

## Weights

### Trade share

For currency *i*, in year *y*:

```
T(i,y) = goods imports + goods exports + services imports + services exports
trade_share(i,y) = T(i,y) / sum over j of T(j,y)
```

This follows the Fed's current method, which excludes oil, gold and military equipment from goods trade [2], using the same Census end-use codes. Goods come from the Census end-use workbooks [27] and services from BEA's Table 2.2 [28].

The earlier design discussion proposed adding competition in third markets. This draft leaves it out: the Fed used such a term and dropped it in 2019 [2], and omitting it keeps the trade series comparable with the Fed's. It remains an open decision.

### Financial share

```
F(i,y) = US holdings of foreign debt denominated in currency i
       + US holdings of equity in companies from i
       + holdings of US securities by residents of i
       + US bank claims on i + US banks' own liabilities to i
financial_share(i,y) = F(i,y) / sum over j of F(j,y)
```

**US holdings of foreign debt are counted by currency, not by the issuer's location.** About 77% of the foreign debt US investors held at the end of 2024 was denominated in dollars, so it carries no direct exposure to the issuer's currency [22]. Counting by location would, for example, credit all $27.6 billion of Brazilian long-term debt to the real, when only $18.4 billion was in reais. Dollar-denominated foreign debt is therefore left out.

Treasury's tables A14 (long-term) and A15 (short-term) give each issuing country's debt in dollars, euros, yen, pounds and the country's own currency [22]. Use them as follows:

- **Euro, yen and pound:** the table's total for that currency, across all issuers.
- **Every other currency:** the "own currency" figure for the issuing country. This misses debt issued in that currency by foreigners, which the tables do not show separately.
- Do not also add "own currency" figures for euro area countries, Japan or the UK, because the currency totals already include them.

**Equity is counted by the company's nationality,** since shares have no comparable currency split. Federal Reserve staff publish US holdings restated from location to nationality, yearly from 2003 [29]. At the end of 2024 this moves Cayman Islands equity from $2,147 billion to $78 billion and raises China's from $225 billion to $715 billion. It also identifies $2,710 billion of "foreign" equity that is really American, which is left out.

**Foreign holdings of US securities are still counted by the holder's country,** because the holder's home currency is the one at stake. This part keeps the custody problem described below.

The bank terms must avoid counting short-term securities twice:

- **Liabilities:** use banks' own liabilities, which Treasury reports separately from securities held in custody [8].
- **Claims:** use banks' own claims, not those of their customers [10]. These may still include some short-term foreign securities that the survey also counts. The overlap can be no larger than the short-term, foreign-currency debt in the survey, $30 billion at the end of 2024, against about $40,000 billion in the whole series.

For a few small countries, such as Poland and Hungary, Treasury publishes only totals, not the banks' own part. Those are left out. The largest is Poland's $24 billion.

Use year-end bank figures. In the recent months inspected, complete totals appear only at quarter ends.

Foreign holdings of US securities, and bank positions, are recorded by location, which is not the same as the ultimate owner. Two consequences need handling:

- **Offshore centres.** Holdings in places such as the Cayman Islands ($2,728 billion in June 2024) say little about a currency. Only countries whose currency is eligible are counted, so these drop out of both.
- **Custody inside the euro area.** Treasury acknowledges "custodial bias" in foreign holdings of US securities, and names Belgium and Luxembourg among the affected centres [9]. Switzerland and the UK are affected too.

**How much this matters.** Leaving Belgium, Luxembourg and Ireland out of foreign holdings and bank positions cuts the euro's financial weight before capping from 28.3% to 17.0%. Yet the financial series changes little, because the euro moves much like the currencies that take its place. The table shows the largest gap from the main version at any time from 2011 to 2026.

| Change to the method | Largest gap | Level on 24 Dec 2026 |
|---|---:|---:|
| Main version | | 136.3 |
| Leave out Belgium, Luxembourg and Ireland | 1.5% | 137.7 |
| Leave out banks' dollar claims | 0.5% | 136.4 |
| Count debt by location, not currency | 0.5% | 136.6 |
| Count equity by location, not nationality | 0.2% | 136.4 |

So the location problem makes the euro's weight uncertain, but not the series much. Show the 28% and 17% figures wherever the financial weights are published. The main version keeps all three countries, because nothing published says how much of their holdings belong to outsiders.

**An inconsistency to settle.** Dollar-denominated foreign bonds are left out, but dollar loans by US banks are counted. The table shows the choice moves the series by at most 0.5%.

### Blending, smoothing and capping

Each index *k* has its own trade weight `a(k)`: 0.5 for the Economic Index and 0.2 for the Market Index **(both proposed)**.

```
s(k,i,y) = a(k) × trade_share(i,y) + (1 - a(k)) × financial_share(i,y)
w(k,i)   = mean of s(k,i,y) over the latest three available years
```

Then, separately for each index and in order:

1. Apply its selection rules and rescale to 100%.
2. Cap any currency at 25% for the Economic Index or 35% for the Market Index **(proposed)**, and spread the excess across uncapped currencies in proportion to their weights. Repeat until none exceeds the cap.

The Market Index has a higher cap because it has fewer currencies, so each one's share is naturally larger. The caps are likely to bind on the euro, whose trade share alone is already about 21%. If so, they become a material part of the design, and results should be reported with and without them.

The trade and financial series use the Economic Index's smoothing, currency list and cap, so differences between them reflect weights alone.

### Timing

Weights for both indices change once a year, on the first business day of February **(proposed)**, using only data published by the previous 31 December. Historical values must use the data available at the time. Later revisions do not change published history.

Treasury survey data arrives late: foreign holdings as of 30 June 2025 were published on 30 April 2026 [4], about ten months later. A review in year Y therefore uses Y-4 to Y-2, the latest three years for which every input is out. The first review, in February 2011, uses 2007 to 2009.

**The history uses the right years, but today's figures for them.** The sources publish only their latest revisions, and the nationality data first appeared in 2019. The history before launch is therefore a reconstruction, not what a user would have seen, and the page must say so. From launch, freeze each review's weights when it is made.

**February 2027 needs action.** Treasury's report for the end of 2025 is out, but its data file was missing from the published address on 2026-12-28. Until it is loaded, last year's weights stay in use and the check prints a warning.

## Calculation

Both indices use the same formulas, each with its own weights. `FX(i,t)` is units of currency *i* per US dollar on day *t*. Sources quoting the other way round, as for the euro and pound, must be inverted first.

### Nominal

```
I(t) = I(t-1) × product over i of [ FX(i,t) / FX(i,t-1) ] ^ w(i,t)
I(base) = 100
```

The weights in force on day *t* apply to the move from *t-1* to *t*. Chaining means a change in weights alone never moves the index. The geometric mean means a rise and an equal reversal cancel out.

When the currency list changes on day *d*, the move from *d-1* to *d* is the first to use the new list. A joining currency therefore needs a rate for *d-1*.

### Real

Economic Index only.

```
Q(i,m) = FX(i,m) × CPI_US(m) / CPI(i,m)
R(m) = R(m-1) × product over i of [ Q(i,m) / Q(i,m-1) ] ^ w(i,m)
```

`FX(i,m)` is the monthly average rate. Where a country's consumer prices are late, carry forward its latest 12-month inflation rate, mark the value provisional, and revise it when the data arrives.

### Worked example

Three currencies weighted 50%, 30% and 20%. Against them the dollar moves +1%, -2% and 0% in a day:

```
100 × 1.01^0.5 × 0.98^0.3 × 1.00^0.2 = 99.891
```

### Contributions

For index *k*, each currency's contribution to the day's move is:

```
c(k,i,t) = 100 × w(k,i,t) × ln[ FX(i,t) / FX(i,t-1) ]
```

These add up exactly to `100 × ln[ I(t) / I(t-1) ]`. For a longer period, add up the daily contributions; that stays exact even when weights or members change. Log changes differ slightly from percentage changes. For display, multiply each period's contributions by that period's percentage change divided by its log change, so that they add up to the percentage shown. When the log change is zero, use 1 as the multiplier.

In the worked example, the contributions are +0.498, -0.606 and 0.000, a total of -0.109. The second currency alone accounts for the fall.

### Breadth

For index *k* over *h* business days, using today's members and weights:

```
B(k,h,t) = 100 × sum over i of w(k,i,t) × d(i)
d(i) = 1 if FX(i,t) > FX(i,t-h);  0.5 if equal;  0 if lower
```

Publish it for 1 and 20 days **(proposed)**, and for each period offered on the page. Above 50 means the dollar rose against more than half the basket by weight. Pegged currencies move by tiny amounts yet count in full, so also publish breadth for the Economic Index without managed currencies.

In the worked example breadth is 60, although the index fell: the dollar rose against half the basket and was flat against a fifth, but fell further against the rest.

### Uncertainty range

Recalculate each index under every combination of these settings:

| Setting | Economic Index | Market Index |
|---|---|---|
| Trade weight | 25%, 50%, 75% | 0%, 20%, 40% |
| Cap | 20%, 25%, 30%, none | 30%, 35%, 40%, none |
| Smoothing | 1, 3, 5 years | 1, 3, 5 years |

That gives 36 versions of each index, including the published one. For changes over 1 month, 12 months and since the base date, publish the lowest, the highest, and the 10th and 90th percentiles. Ranges are given for changes, not levels, because every version equals 100 on the base date and drifts apart afterwards.

Also show where the Fed index falls. If it sits inside the range, the data does not clearly separate it from this index over that period, and any commentary must say so.

This shows sensitivity to our own choices. It is not a statistical confidence interval, and it does not cover errors in the underlying data. The settings are fixed before results are seen, and each range starts only when all 36 versions exist. For the Economic Index that is February 2013, because five-year smoothing needs data from 2007. Changes "since the base date" therefore run from there.

**Economic Index, to 24 December 2026:**

| Period | Index | Lowest | Highest | Fed weights |
|---|---:|---:|---:|---:|
| 1 month | +1.6% | +1.5% | +1.7% | +1.5% |
| 12 months | +5.4% | +4.9% | +5.5% | +5.4% |
| Since 31 January 2013 | +35.1% | +33.6% | +37.3% | +34.3% |

The Fed weights fall inside the range over all three, so the data does not clearly separate the two. Looking at every day since 2014, though, the 12-month change with Fed weights was inside the range only 15% of the time.

**Market Index, to 24 December 2026:**

| Period | Index | Lowest | Highest | Fed weights |
|---|---:|---:|---:|---:|
| 1 month | +2.0% | +2.0% | +2.0% | +1.5% |
| 12 months | +6.8% | +6.4% | +6.9% | +5.4% |
| Since 31 January 2013 | +42.3% | +40.9% | +44.3% | +34.3% |

Here the Fed weights fall outside the range in all three periods, so the Market Index does measure something different. The 35% cap has never been reached: the euro's highest weight is 34.9%.

### The market gap so far

| Period to 24 December 2026 | Gap | Gap with managed currencies removed from the Economic Index |
|---|---:|---:|
| 1 month | +0.40 | +0.25 |
| 12 months | +1.31 | +0.20 |
| 5 years | +2.52 | +1.52 |
| Since 31 January 2011 | +5.86 | +0.20 |

Over 12 months, and since the start, nearly all of the gap comes from managed currencies: the Chinese yuan, Danish krone, Hong Kong dollar, Singapore dollar and Turkish lira. Over those periods it says little about capital flows. That confirms the caution under [Published series](#published-series).

### Data handling

- Take all rates at one fixed daily time, so that no currency's move is measured over a different window. The European Central Bank (ECB) sets all its rates together, normally at about 14:10 Central European Time [25], which meets this rule. Never mix sources within one day's calculation.
- Each daily value is therefore a European afternoon reading. It does not include that day's later New York trading, and will not match a New York close.
- On a local holiday, carry the last rate forward. The next available rate captures the whole move.
- Flag any daily move over 10% **(proposed)** for review. Do not remove it automatically, since devaluations are real.
- For a redenomination, rescale the earlier rates so the change of unit has no effect.

## Data sources

Checked against the publishers' own pages on 2026-12-28. "Usable" means coverage and access were confirmed, not that the data has been loaded.

| Input | Source | Result |
|---|---|---|
| Benchmark weights | Fed H.10 weights table [1] | Usable |
| Foreign holdings of US securities | Treasury annual survey, by country, from 1974 [4] | Usable; confirm which early years have a survey |
| US holdings of foreign securities | Treasury annual survey, by country, from 1994 [3] | Usable; confirm which early years have a survey |
| US holdings of foreign debt by currency | Treasury survey, tables A14 and A15 [22] | Loaded, 2007 to 2024. The 2025 data file is missing |
| US bank claims and liabilities | Treasury monthly files, by country [8, 10] | Loaded, December 2007 to 2025. Starts in February 2003; older data is in separate files with a series break |
| Goods trade | Census Bureau, by country, from 1985 [11] | Loaded by end-use code, 2007 to 2025 [27] |
| Services trade | Bureau of Economic Analysis, annual, 90 countries, and 237 in a newer table [12] | Loaded, 2007 to 2025 |
| Daily exchange rates | ECB reference rates [25] | Usable; feed tested. Seven smaller currencies are missing |
| Exchange-rate cross-check | Fed H.10 [13]; BIS bilateral rates [14] | Usable for checking, weekly |
| Consumer prices | BIS, 63 countries, monthly [15] | Usable except Taiwan and Vietnam, which are missing |
| Exchange-rate regimes | IMF annual reports, 2010 to 2023 editions [6, 30] | Loaded, with gaps in four editions. Published 6 to 20 months after the date they describe |
| Currency turnover | BIS triennial survey [7, 31] | Loaded, 2010 to 2025 |
| Financial conditions | Kansas City Fed Financial Stress Index [16]; VIX and Baa yield gap [32] | Loaded for validation; not republished |

### Gaps that affect the design

**Exchange rates.** The ECB publishes 29 currencies against the euro every working day. Dollar rates come from dividing each by the euro-dollar rate. The feed covers every current Market Index member and 19 of the 26 currencies in the Fed's broad index. The other seven are Taiwan, Vietnam, Chile, Colombia, Saudi Arabia, Argentina and Russia, together 7.9% of the Fed's 2026 weight.

**In v1, leave those seven out of the Economic Index,** rescale the rest, and state on the page which are missing and their share of trade. Holding their rates at old values would create false calm followed by jumps. Taiwan is the first to add, at 3.0%: its central bank publishes a daily rate, though only a web page was found, not a data file.

The history has limits too. Most of the 19 start by 2005, but Brazil and Mexico start in 2008, India in 2009 and Israel in 2011. A February 2011 start needs nothing else; an earlier one would need Fed or BIS history for those four.

**Licensing.** Fed material is generally in the public domain. BIS statistics may be reused with citation, but a commercial publication may not charge extra for including them [17]. The terms do not mention derived data, so selling the index would need advice or a paid source. The ECB allows free commercial and non-commercial reuse if it is cited and the statistics are not modified [26]. Its policy does not mention derived data. We have decided to credit the source and go ahead without asking for confirmation.

**Goods exclusions.** Solved for 2005 onward. The Census end-use workbooks separate oil, gold and military goods for each country, but each holds only ten years. Earlier years come from copies in the Internet Archive.

**Regime data is old.** The latest edition confirmed describes regimes at the end of April 2023 and was published in December 2024. Rule 6 can therefore act on classifications several years out of date.

**Quarterly prices.** BIS interpolates Australia and New Zealand from quarterly figures, so their monthly real values are estimates.

**Retiring sources.** The Fed's Data Download Program page is due to be removed on 1 July 2027; use FRED instead. BEA's combined goods and services by country table is due to end in March 2027, so take goods and services separately.

### Earliest start

| Series | Earliest start |
|---|---|
| Trade | February 2011 as built. Trade by category is available from 2005 |
| Financial, and so both indices | February 2011 (proposed). The debt-by-currency tables found start in 2007 |

February 2007 is also the limit set by the current bank files, whose first full three-year window is 2003 to 2005. An earlier start, in the late 1990s at best, would need Treasury's pre-2003 bank files or leaving bank data out. The Market Index has a further limit: the IMF has classified actual regimes only since 1998, and revised its categories in 2009 [18], so earlier categories would need mapping.

## Validation

Each index is judged on its own purpose. All tests are out of sample, using weights as they were known at the time.

| Index | Question | Target variable | Benchmarks |
|---|---|---|---|
| Economic | Does it explain trade prices? | US non-fuel import prices | Fed broad index |
| Economic | Does it explain trade volumes? | US real exports | Fed broad index |
| Market | Does it move with financial conditions? | Kansas City Fed Financial Stress Index, same month | Fed broad index |
| Market | Does it lead them? | The same index, following months | Fed broad index |
| Market | Does it respond quickly? | Equity volatility (VIX) and corporate credit spreads, same week | Fed broad index |

The financial conditions measure must not contain a dollar index or exchange rates, which would make the test partly circular. That rules out most of the obvious choices:

| Measure | Dollar or exchange-rate input | Use |
|---|---|---|
| Kansas City Fed Financial Stress Index [16] | None in its 11 inputs | Yes |
| Chicago Fed NFCI [19] | A trade-weighted dollar index, with a small weight | No |
| Office of Financial Research Financial Stress Index [20] | A dollar index, yen, Swiss franc and others | No |
| Federal Reserve Board FCI-G [21] | Broad dollar index | No |
| St. Louis Fed Financial Stress Index | Could not be determined | No, unless its inputs are confirmed |

The Kansas City index is monthly and covers only US conditions, so it cannot show whether the Market Index responds within days or tracks global stress. The weekly test covers speed; global conditions remain untested.

Before running any test, fix the sample period, lags, error measure and margin that counts as an improvement. Otherwise the blends can be tuned until they win.

### Economic Index test design

Fixed on 2026-12-28, before either test was run.

| | Import prices | Real exports |
|---|---|---|
| Target | Monthly change in US import prices excluding fuels (BLS, `IREXFUELS`) | Quarterly change in US real exports of goods and services (BEA, `EXPGSC1`) |
| Dollar terms | Average change over months 0 to 2, and over months 3 to 5 | Average change over quarters 0 to 3, and over quarters 4 to 7 |
| Other terms | The target's previous change; non-fuel commodity prices, this month and last (IMF, `PNFUELINDEXM`) | The target's previous change |
| First estimate uses | 60 months | 24 quarters |
| Left out | Nothing | The second and third quarters of 2020 as targets, when lockdowns swamped everything else |

- **Changes** are 100 times the change in the log. Dollar values are averages of daily values over the month or quarter, and only complete ones are used.
- **Benchmark:** the Fed's published broad index (`DTWEXBGS`), in an otherwise identical equation. A version with no dollar terms is also reported, to show whether the dollar helps at all.
- **Method:** estimate on all data before each period, predict that period, then add it and repeat. Both indices use the same periods, starting with the Economic Index in 2011.
- **Error measure:** root mean squared error (RMSE) of those predictions.
- **Better** means the RMSE is at least 2% lower than the Fed's *and* a Diebold-Mariano test (small-sample version, one-sided) gives a p-value below 0.05. **Materially worse** means the RMSE is more than 2% higher.

The predictions use the dollar's move in the same period, so this tests explanation, not forecasting. The data are the latest revisions, not those available at the time. The export test is weak: it has about 27 predictions and no measure of foreign demand.

### Economic Index result

**Failed, on 2026-12-28.** The index was not better than the Fed's on either test, nor materially worse.

| Test | Predictions | RMSE, Economic Index | RMSE, Fed index | Difference | p-value | RMSE, no dollar terms |
|---|---:|---:|---:|---:|---:|---:|
| Import prices | 121 | 0.2872 | 0.2862 | +0.3% | 0.87 | 0.2833 |
| Real exports | 28 | 2.6796 | 2.6835 | −0.1% | 0.43 | 2.4710 |

- **It does not depend on our settings.** None of the 36 versions was better on either test. Nor were the versions without managed currencies, with debt counted by location, or without the custody centres.
- **The tests cannot tell the indices apart.** Predictions with no dollar terms did at least as well, so over these years neither index helped to predict either target. The result shows no evidence that our index is better. It does not show that the two are equally good.
- **Including mid-2020** changes nothing for the published version (+0.8%). The versions with five-year smoothing become materially worse than the Fed's.
- **What follows from the rule:** recommend the Fed index for explaining trade prices and volumes. Do not adjust the blend, lags or sample and run the same tests again; that would be tuning until it wins.

Full results are in `data/validation/economic.csv`.

### Market Index test design

Fixed on 2026-12-28, before any of these tests was run.

| | Same month | Following months | Same week |
|---|---|---|---|
| Target | Monthly change in the Kansas City Fed Financial Stress Index (`KCFSI`) | The same | Two, tested separately: weekly change in the log of the VIX (`VIXCLS`), and in the gap between Baa corporate and 10-year Treasury yields (`BAA10Y`) |
| Dollar terms | Change this month, and last month | Average change over the previous three months | Change this week, and last week |
| Other terms | The target's previous change | The target's previous change | The target's previous change |
| First estimate uses | 60 months | 60 months | 260 weeks |
| Used in the decision | Yes | No, reported only | Yes |

- **Method, benchmark, error measure, "better" and "materially worse"** are the same as for the Economic Index.
- **Dollar values** are averages of daily values over the month or week. So are the VIX and the yield gap. Averages are used because the ECB sets its rates several hours before the Fed's noon rates and the US market close, which would handicap our index if single days were compared.
- **Weekly pass mark:** the Market Index must not be materially worse on either weekly target.
- **Nothing is left out.** March 2020 stays in, because market stress is what this index is meant to track. Results without March and April 2020 are also reported.
- **Also reported, but not used in the decision:** the Economic Index; the Fed's weights on ECB rates, which separates the effect of weights from that of the rate source; all 36 versions; debt counted by location; no custody centres; the rupee left out; and the Swiss franc kept in throughout.

`BAA10Y` stands in for "corporate credit spreads" because the usual high-yield series is now public for only three years. The stress index is revised as data arrives, so these tests use today's version of it.

### Market Index result

**Failed, on 2026-12-28.** It needed to beat the Fed index in the same month. Instead it was materially worse there, and on both weekly tests.

| Test | Predictions | RMSE, Market Index | RMSE, Fed index | Difference | RMSE, no dollar terms |
|---|---:|---:|---:|---:|---:|
| Financial stress, same month | 128 | 0.3518 | 0.3430 | +2.6% | 0.3604 |
| Volatility, same week | 567 | 12.708 | 12.301 | +3.3% | 12.902 |
| Credit spreads, same week | 567 | 0.0622 | 0.0604 | +2.9% | 0.0628 |
| Financial stress, following months (not used) | 126 | 0.3641 | 0.3641 | 0.0% | 0.3632 |

- **These tests can tell the indices apart,** unlike the trade tests. The dollar helps to explain market stress, and the Fed's index does it best. On the weekly tests, the Fed's lead is far too consistent to be chance.
- **It does not depend on our settings.** None of the 36 versions was better on any test, and all 36 were materially worse on both weekly tests. Counting debt by location, removing custody centres, dropping the rupee or keeping the franc throughout made no real difference.
- **It is the weights, not the exchange-rate source.** The Fed's weights on ECB rates matched the Fed's own index within 0.3% on every test.
- **March and April 2020 matter for size, not outcome.** Without them the Market Index is 0.9% worse on the monthly test, which is no longer "materially" worse, but it is still not better.
- **Neither index leads.** In the following-months test, no index beat leaving the dollar out.

**Why it failed, looked at afterwards.** In weeks when volatility rises, the dollar gains most against the Australian dollar, Mexican peso and Canadian dollar, and loses against the yen. Weighting by capital flows moves weight away from the peso (5% here, 16% in the Fed's) towards the euro, pound and yen (63% here, 34% in the Fed's), which carry less of that signal or the opposite one. This explanation came after seeing the results, so it is a lead for a new design, not a finding.

**What follows from the rule:** do not publish the Market Index. A redesign based on this would need new data to test it, because these tests have now been used. Full results are in `data/validation/market.csv`.

### Decision rules

**Applied above. Both indices failed:**

- **Economic Index:** it must beat the Fed index on at least one of its two tests without being materially worse on the other. If it fails, recommend the Fed index for this use.
- **Market Index:** it must beat the Fed index on the same-month test without being materially worse on the weekly test. Leading is reported but not required, since exchange rates may have little predictive power. If it fails, do not publish it.

The outcomes are independent: one index can pass while the other fails. Report every test for both indices, and never substitute a result from one index as evidence for the other.

Also report how each index changes with:

- each setting in the [uncertainty range](#uncertainty-range), one at a time;
- US debt holdings counted by issuer location instead of currency, which shows what the correction achieves;
- managed currencies removed from the Economic Index, which shows how much of the gap they cause.

If the conclusions depend on one of these settings, say so.

## Publishing

### Where and how

The page is a static site on GitHub Pages, built from the public `DollarIndex` repository [23]. There is no server, database, login, cookie or analytics. The default address is `craigbennett1981.github.io/DollarIndex`, which shows the account name; a custom domain would avoid that.

Everything in the repository is public once pushed, including this spec. API keys go in GitHub Actions secrets, never in files.

1. A scheduled GitHub Actions workflow fetches new source data.
2. The calculator produces all series. **The browser does no index calculations;** it only draws published numbers.
3. The publishing checks run.
4. If they pass and something changed, the workflow saves the results to the repository and deploys. If they fail, it does not deploy, so the last good page stays up.

### Daily update

The page updates every ECB working day, automatically and at no cost. The ECB usually publishes at about 16:00 Central European Time and skips its own closing days [25]. On those days, and at weekends, the page keeps the previous value.

| Input | Source | Refreshed | How |
|---|---|---|---|
| Exchange rates | ECB | Every working day | Automatic |
| Cross-check of rates | Fed H.10 | Weekly | Automatic; differences are reported, not published |
| Consumer prices, for the real series | BIS and national sources | Monthly | Automatic |
| Trade, holdings and bank data, for the weights | Census Bureau, BEA, Treasury | Once a year | Started by hand, reviewed, then merged |
| Regimes and turnover, for membership | IMF, BIS | Once a year | Reviewed by hand |

Weights are never changed by the daily job. They change once a year, through a pull request that a person approves.

**Timing.** The job runs three times each weekday: 16:37, 18:37 and 21:37 Central European time. The later runs are retries, because GitHub can delay or drop scheduled runs, especially at the start of an hour [24]. A run that finds no new ECB date stops without publishing.

**If something goes wrong:**

- A failed run leaves the last good page up and opens a GitHub issue.
- If the latest data is more than five days old **(proposed)**, the page shows a notice. The browser checks this, so it works even if the job has stopped. Five days allows for the Easter closure.
- GitHub disables scheduled workflows in public repositories after 60 days without activity [24]. The job saves new data to the repository each working day, which should count, but GitHub's page does not say so. The notice above is the backstop.

**The workflow.** This goes in `.github/workflows/update-page.yml` once the page exists. The `fetch`, `build` and `check` commands work now, but `build` does not yet write the `site` folder, so the workflow cannot run. The code needs only Python's standard library, so there is nothing to install.

```yaml
name: Update page
on:
  schedule:
    - cron: "37 16,18,21 * * 1-5"
      timezone: "Europe/Berlin"
  workflow_dispatch:

permissions: {}

concurrency:
  group: update-page
  cancel-in-progress: false

jobs:
  build:
    runs-on: ubuntu-latest
    timeout-minutes: 10
    permissions:
      contents: write
      pages: read
    outputs:
      changed: ${{ steps.fetch.outputs.changed }}
    steps:
      - uses: actions/checkout@v6
      - name: Fetch rates            # writes changed=true or changed=false
        id: fetch
        run: python3 -m dollarindex fetch >> "$GITHUB_OUTPUT"
      - name: Calculate and check
        if: steps.fetch.outputs.changed == 'true' || github.event_name == 'workflow_dispatch'
        run: |
          python3 -m unittest
          python3 -m dollarindex build
          python3 -m dollarindex check
      - name: Save data
        if: steps.fetch.outputs.changed == 'true'
        run: |
          git config user.name "github-actions[bot]"
          git config user.email "41898282+github-actions[bot]@users.noreply.github.com"
          git add data site
          git commit -m "Update data"
          git push
      - uses: actions/configure-pages@v5
      - uses: actions/upload-pages-artifact@v4
        with:
          path: site

  deploy:
    needs: build
    if: needs.build.outputs.changed == 'true' || github.event_name == 'workflow_dispatch'
    runs-on: ubuntu-latest
    permissions:
      pages: write
      id-token: write
    environment:
      name: github-pages
      url: ${{ steps.deployment.outputs.page_url }}
    steps:
      - id: deployment
        uses: actions/deploy-pages@v4

  report-failure:
    needs: [build, deploy]
    if: failure()
    runs-on: ubuntu-latest
    permissions:
      issues: write
    steps:
      - name: Open an issue, unless one is already open
        env:
          GH_TOKEN: ${{ github.token }}
          GH_REPO: ${{ github.repository }}
          TITLE: Daily update failed
          RUN_URL: ${{ github.server_url }}/${{ github.repository }}/actions/runs/${{ github.run_id }}
        run: |
          open=$(gh issue list --state open --json title --jq "map(select(.title == \"$TITLE\")) | length")
          [ "$open" -gt 0 ] || gh issue create --title "$TITLE" --body "See $RUN_URL"
```

If a deployment fails after the data is saved, the retry finds nothing new, so rerun it by hand with "Run workflow". The issue is the prompt to do so.

### Published files

| File | Contents |
|---|---|
| `summary.json` | Latest values, changes, breadth, data date, status and version |
| `series.csv` | Daily values of every published series |
| `range.csv` | Daily uncertainty range for each index and page period |
| `contributions.json` | Contributions for each index and page period |
| `weights.csv` | Weights in force, by currency and effective date |
| `revisions.csv` | Date, series, old value, new value and reason |

These files are also the public downloads, so the page and the downloads cannot disagree. Keep column names stable; add columns, never rename them.

### Publishing checks

Do not deploy unless:

1. All acceptance tests pass.
2. No published value has changed without an entry in `revisions.csv`.
3. The latest data date has not gone backwards.
4. Any daily currency move over 10% has been confirmed against a second source and recorded in `data/reviewed-moves.csv`. Two have been since 2011: the Swiss franc on 15 January 2015 and the Brazilian real on 26 October 2026.
5. Every required file is present and matches its expected format.

### What may be published, and when

- **Nothing goes live as an index until it passes validation.** Both indices failed, so under this rule there is nothing to launch as an index.
- Before launch, a deployed test page must use sample data and say so prominently.
- **Raw source data is not republished by default.** Publish our results, and add raw rates only where the source's terms allow it.
- **ECB** must be cited as the source of the exchange rates [26]. Use this credit: "Source: ECB statistics. Dollar rates and indices are our own calculations." The ECB describes its rates as for information only and discourages using them for transactions [25]; repeat that on the page.
- **BIS** must be cited, and its statistics must not add a charge [17]. A free page fits those terms. GitHub also does not allow Pages to be used mainly for commercial transactions or as a commercial service [23], so a paid version would need another host.
- Carry a plain statement that the page is informational, experimental, not investment advice and not affiliated with any source.

## Page design

A working mockup with invented data is in [design/mockup.html](design/mockup-v0.11.html). Download it and open it in a browser.

### What the page is for

A visitor should learn three things in ten seconds: whether the dollar is up or down, by how much, and whether the move is broad. Everything below that explains or qualifies the answer.

### Layout, top to bottom

| Section | Question it answers | Content |
|---|---|---|
| Beta notice | How far can I trust this? | See [Beta label](#beta-label) |
| Headline | What happened? | A sentence written from the data, the data date, and both index levels with day, month and year changes |
| Controls | | Index (Economic or Market) and period (1M, 1Y, 5Y, All). Periods follow the calendar and start from the last rate on or before that date. They stay in view and drive every section below |
| Main chart | How did it get here? | Both indices and the Fed index as change since the start of the period, with the selected index's uncertainty range shaded |
| What moved it | Which currencies? | Contributions as bars: the eight largest, the rest combined, and a total that matches the chart |
| Breadth | Was it widespread? | One large percentage and a two-part bar |
| Comparison | Does the choice of index matter? | The selected index and the Fed index against the uncertainty range, with a sentence saying whether they clearly differ |
| Market gap | Are markets moving differently? | A small line chart |
| Weights | What is in it? | Every currency's trade, financial, Economic and Market weights |
| Method and data | Can I trust it? | Plain explanation, limits, downloads, test results, revisions, sources and code |

### Beta label

The page is in beta until an index passes [validation](#validation). While it is:

- The title says "(beta)", and a notice sits above the headline, before any figure. It says the indices are experimental, that neither beat the Fed's in our tests, that the Fed's should be used for decisions, and that past values may change. It links to the test results.
- A "Beta" tag stays in the controls bar, so it is visible at every scroll position and in most screenshots. It links back to the notice.
- The notice cannot be dismissed. It is in the HTML, so it shows without JavaScript.
- `summary.json` carries `"status": "beta"` and the same warning, for anyone using the data without the page. Link previews and the README say beta too.
- The label comes off only by a recorded decision after an index passes, never because time has gone by.

### Headline rules

The headline always describes the Economic Index over the selected period and is generated by fixed rules, so nobody chooses the tone:

- **"Little changed"** when the change is under 0.5% either way.
- Otherwise **"up"** or **"down"** by the exact figure.
- The move is **"broad"** if at least 67% of the basket moved the same way, by weight, and **"uneven"** otherwise. The sentence states breadth in the direction of the move, for example "fell against 70% of the basket".

These thresholds are **(proposed)**. No causes are given, because the data does not show them.

### Visual rules

- Blue is always the Economic Index and magenta always the Market Index. The Fed index is grey and dotted, so it reads as a reference line.
- Green and orange mean only "added to" and "took from" the dollar index. Neither implies good or bad.
- Colour never carries meaning alone: lines have labels or a key, and bars have signs and figures.
- One vertical axis per chart, never two.
- Light and dark themes follow the visitor's device.

### Behaviour

- The address records the chosen index and period, so a view can be shared.
- Charts show exact values on hover, touch and arrow keys, and the main chart has a table version.
- The page works at 360 pixels wide without sideways scrolling, except inside tables.
- Meet WCAG 2.2 AA for contrast, focus and keyboard use.
- The headline and latest figures are written into the HTML at build time, so they appear without JavaScript and in link previews.
- No third-party scripts or fonts. Target under 300 KB for the first load **(proposed)**, loading full history only when "5Y" or "All" is chosen.

### States to design for

| State | What the visitor sees |
|---|---|
| Normal | The page as above |
| Data late | A notice giving the last data date; figures stay visible |
| Values revised | A note linking to the revision record |
| One index only | No index switch, second tile or gap chart |
| Chart data fails to load | Headline and figures remain, with a message and download links |

## Acceptance tests for the calculator

1. It reproduces the [worked example](#worked-example) and at least one longer case calculated independently by hand.
2. With the Fed's weights, it closely matches the Fed broad index's daily changes. An exact match is not expected, because H.10 omits nine of the 26 currencies. Using H.10 noon rates for the other 17, from 4 February 2019 onward, the pass marks are: a correlation of daily changes of at least 0.98, an average absolute daily difference of at most 0.05 percentage points, and a gap in 12-month changes never above 1.0 percentage point. These were set on 2026-12-28, before the test was first run. **Result, to 18 December 2026:** correlation 0.999, average daily difference 0.013 points, largest 12-month gap 0.87 points. All pass.
3. For each index, weights total 100% and none exceeds that index's cap.
4. Changing weights while rates are unchanged leaves the index unchanged.
5. Moving rates and then reversing them, under constant weights, returns the index to its starting value.
6. Inverting a quote and its convention together leaves the result unchanged.
7. No review uses data for years after its reference years. Before launch the figures themselves are later revisions; see [Timing](#timing).
8. Every Market Index member passes rules 6 and 7 at each review.
9. Given identical currencies, blend and cap, the two indices produce identical values and a gap of zero.
10. Daily contributions add up to the index's log change, including across a change of weights or members.
11. Breadth is 100 when the dollar rises against every member, 0 when it falls against every member, and 50 when nothing moves.
12. The published index is one of its 36 versions and always lies within the lowest-to-highest range.
13. The debt-by-currency inputs, plus dollar debt and debt in currencies the tables do not identify, equal Treasury's published total. The rows also add up to that total within rounding, except in 2010, when Treasury's file leaves out small issuers worth $0.8 billion.
14. Our trade shares, rescaled to the Fed's 26 currencies, closely match the Fed's published weights for the same year. The pass marks, for 2007 to 2024, are an average absolute difference of at most 0.10 percentage points and no single difference above 0.75 points. These were set on 2026-12-28, before the comparison was first run. **Result:** average difference 0.014 points, largest 0.11 (Canada, 2023). Pass.

## Open decisions

Decided on 2026-12-28:

- Serve both the economic and market uses, as two separate indices.
- Publish on a public GitHub Pages site, updated daily by a GitHub Action.
- Credit each data source on the page. Do not seek the ECB's confirmation before launch.

| # | Decision | Draft position |
|---|---|---|
| 1 | Trade and financial blend | Economic 50/50; Market 20/80 |
| 2 | Include third-market competition? | No for v1 |
| 3 | Caps | Economic 25%; Market 35% |
| 4 | Definition of a usable rate for selection rule 4 | Has an ECB rate, for v1 |
| 5 | Market Index turnover threshold | 1% on the 200% scale |
| 6 | Base date | First day both indices exist |
| 7 | Budget for market data | None; ECB rates are free. A paid feed is needed only for intraday or New York close values |
| 8 | Start date | February 2011 |
| 9 | Handling stale IMF classifications | Use the latest published; no override |
| 10 | Dollar-denominated foreign debt | Excluded from financial weights |
| 11 | Settings in the uncertainty range | The 36 combinations listed |
| 12 | Currencies the ECB does not cover | Left out of v1; add Taiwan first |
| 13 | Public name and address | Undecided; the default address shows the account name |
| 14 | Count US banks' dollar claims? | Yes, though dollar bonds are left out; moves the series by at most 0.5% |
| 15 | Belgium, Luxembourg and Ireland in the financial weights | Kept, with the effect disclosed |
| 16 | What happens now that both indices have failed validation | Labelled beta on 2026-12-28. Whether to publish a beta page is undecided: the rules currently say no index goes live until it passes |

## Suggested build order

1. The calculator with contributions and breadth, passing acceptance tests 1 to 6 and 9 to 11 with Fed weights. **Done.**
2. The trade series. **Done.**
3. The financial series, the riskiest part because of the location problem. **Done;** the euro's weight is uncertain, but the series moves by at most 1.5%. Both indices depend on it, the Market Index most of all.
4. The Economic Index and its uncertainty range, then its validation and decision rule. **Done; it [failed](#economic-index-result).**
5. The Market Index, its uncertainty range and the gap, then its validation and decision rule. **Done; it [failed](#market-index-result).**
6. The real and purchasing power series, if the Economic Index passes.
7. The page, built against sample data in the published file formats. This can start alongside step 1, since it depends only on those formats.
8. The scheduled workflow and publishing checks, then launch with whichever indices have passed.

## Later options

Not in v1. Each should be judged against the validation results, not added by default.

| Option | What it would improve | Why it waits |
|---|---|---|
| Reassign holdings in custody centres to their likely owners | The remaining location problem in foreign holdings of US securities | Needs an estimation method and a second data source |
| Value-added trade weights | Credits trade to the countries that produce the parts, not just the last exporter | The data is expected to arrive years late |
| Quarterly financial weights for the Market Index | Faster response to shifts in capital flows | Needs the monthly holdings data checked |
| Limit each bloc's share of volatility | European currencies move together, so a cap on the euro alone does not prevent concentration | Adds a model; check first whether concentration is a real problem |
| Offshore or forward rates for managed currencies | Shows pressure that official rates hide | Probably needs paid data; publish only as a variant |
| Compare with the common statistical factor in dollar exchange rates | Tests whether our weights add anything | First to add, as it needs only exchange rates; run it alongside validation if time allows |

## Sources

Read on 2026-12-28. The India reclassification is from press reports in search results, not an IMF document. Items under Later options have not been researched.

1. Federal Reserve, H.10 broad index weights, as of 2 February 2026: <https://www.federalreserve.gov/releases/h10/weights/default.htm>
2. von Beschwitz, Collins and Datta, *Revisions to the Federal Reserve Dollar Indexes*, FEDS Notes, 15 January 2019: <https://www.federalreserve.gov/econres/notes/feds-notes/revisions-to-the-federal-reserve-dollar-indexes-20190115.htm>
3. US Treasury, US holdings of foreign securities: <https://home.treasury.gov/data/treasury-international-capital-tic-system/tic-forms-instructions/us-claims-on-foreigners-from-holdings-of-foreign-securities>. The residence and nationality versions are listed on [5].
4. US Treasury, foreign holdings of US securities: <https://home.treasury.gov/data/treasury-international-capital-tic-system/us-liabilities-to-foreigners-from-holdings-of-us-securities>
5. US Treasury, Treasury International Capital system: <https://home.treasury.gov/data/treasury-international-capital-tic-system>
6. IMF, *Annual Report on Exchange Arrangements and Exchange Restrictions 2023*, Table 4, as reproduced by the Deutsche Bundesbank: <https://bundesbank.de/resource/blob/810516/72057c178e74a6d406d09d4c780db520/472B63F073F071307366337C94F8C870/vi-weltweise-wechselkursregelungen-und-geldpolitischer-rahmen-data.pdf>. Edition page: <https://www.imf.org/en/publications/annual-report-on-exchange-arrangements-and-exchange-restrictions/issues/2024/12/19/annual-report-on-exchange-arrangements-and-exchange-restrictions-2023-541890>
7. BIS, 2025 Triennial Central Bank Survey, Table 25.2: <https://www.bis.org/publications/commentary-otc-derivatives/statistics-rpfx25-fx-annex.pdf>. Shares to two decimals are calculated from its rounded amounts. History from 1992: <https://data.bis.org/topics/DER/tables-and-dashboards/BIS,DER_D11_3,1.0>
8. US Treasury, banking liabilities to foreign residents: <https://home.treasury.gov/data/treasury-international-capital-tic-system-home-page/tic-forms-instructions/us-financial-firms-liabilities-to-foreign-residents>. Data file: <https://treasury.gov/resource-center/data-chart-center/tic/Documents/lb_globl.txt>
9. US Treasury, TIC frequently asked questions: <https://home.treasury.gov/data/treasury-international-capital-tic-system-home-page/frequently-asked-questions-regarding/ticfaq2>
10. US Treasury, banking claims on foreign residents: <https://home.treasury.gov/data/treasury-international-capital-tic-system/help-files/us-financial-firms-claims-on-foreign-residents/>. Data file: <https://treasury.gov/resource-center/data-chart-center/tic/Documents/cb_globl.txt>
11. US Census Bureau, trade in goods by country: <https://www.census.gov/foreign-trade/balance/index.html>. The 1985 start was confirmed on the Mexico page only. API: <https://www.census.gov/data/developers/data-sets/international-trade.html>
12. Bureau of Economic Analysis, services trade by country: <https://www.bea.gov/news/blog/2025-09-08/statistics-services-trade-expanded-147-more-countries-and-areas>
13. Federal Reserve, H.10 daily rates: <https://www.federalreserve.gov/releases/h10/current/default.htm>
14. BIS, bilateral exchange rates: <https://data.bis.org/topics/XRU>
15. BIS, consumer prices documentation: <https://www.bis.org/statistics/cp/cp_long_documentation.pdf>
16. Federal Reserve Bank of Kansas City, index and data sources: <https://www.kansascityfed.org/data-and-trends/kansas-city-financial-stress-index/>, <https://www.kansascityfed.org/documents/13609/KCFSIDataSources2025_12.pdf>
17. Reuse terms. BIS: <https://data.bis.org/help/legal>. Federal Reserve: <https://www.federalreserve.gov/disclaimer.htm>
18. IMF, *Revised System for the Classification of Exchange Rate Arrangements*, 2009: <https://www.imf.org/en/publications/wp/issues/2016/12/31/revised-system-for-the-classification-of-exchange-rate-arrangements-23311/index.md>
19. Federal Reserve Bank of Chicago, NFCI indicators: <https://www.chicagofed.org/-/media/publications/nfci/nfci-indicators-list-pdf.pdf>
20. Office of Financial Research, indicator sources: <https://www.financialresearch.gov/financial-stress-index/files/indicators/index.html>
21. Federal Reserve Board, *A New Index to Measure U.S. Financial Conditions*, 2023: <https://www.federalreserve.gov/econres/notes/feds-notes/a-new-index-to-measure-us-financial-conditions-20230630.html>
22. US Treasury, Federal Reserve Bank of New York and Federal Reserve Board, *U.S. Portfolio Holdings of Foreign Securities as of December 31, 2024*, Exhibit 12 and Tables A14 and A15: <https://ticdata.treasury.gov/resource-center/data-chart-center/tic/Documents/shca2024_report.pdf>. Tables as data: <https://ticdata.treasury.gov/resource-center/data-chart-center/tic/Documents/shca2024_appendix.zip>. A year-end 2025 report was published on 30 October 2026 and has not been read.
23. GitHub, Pages limits and custom workflows: <https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits>, <https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages>. Limits include 1 GB per site and a soft 100 GB of traffic a month. Standard Actions runners are free for public repositories: <https://docs.github.com/en/billing/concepts/product-billing/github-actions>
24. GitHub, scheduled workflows: <https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows>
25. European Central Bank, euro foreign exchange reference rates: <https://www.ecb.europa.eu/stats/policy_and_exchange_rates/euro_reference_exchange_rates/html/index.en.html>. Daily file: <https://www.ecb.europa.eu/stats/eurofxref/eurofxref-daily.xml>. History from 1999: <https://www.ecb.europa.eu/stats/eurofxref/eurofxref-hist.zip>. Both files were downloaded and checked on 2026-12-28; the latest date was 2026-12-24.
26. European Central Bank, policy on free reuse of statistics: <https://www.ecb.europa.eu/stats/ecb_statistics/governance_and_quality_framework/html/usage_policy.en.html>
27. US Census Bureau, goods trade by end-use category and country: <https://www.census.gov/foreign-trade/statistics/product/enduse/imports/enduse_imports.xlsx>, <https://www.census.gov/foreign-trade/statistics/product/enduse/exports/enduse_exports.xlsx>. Archived copies are listed in `data/inputs/files.csv`.
28. Bureau of Economic Analysis, Table 2.2, services trade by country: <https://apps.bea.gov/international/bp_web/tables/CSVNEW/IntlServ_T2.2_TotalServ.csv>
29. Bertaut, Bressler and Curcuru, *Globalization and the Geography of Capital Flows*, FEDS Notes, 6 September 2019, with data updated since: <https://www.federalreserve.gov/econres/notes/feds-notes/globalization-and-the-geography-of-capital-flows-20190906.html>. These are the authors' estimates.
30. IMF, *Annual Report on Exchange Arrangements and Exchange Restrictions*, overviews: 2012 to 2014 and 2016 to 2019 editions (some read from Internet Archive copies); 2020 edition: <https://www.elibrary.imf.org/supplemental/book/9781513556567/9781513556567.xml/AEIEA2020001-S001.pdf>. The 2022 and 2023 tables were read as reprinted by the Bundesbank: <https://www.bundesbank.de/resource/blob/929662/9827fe95ff5db9f9271b0d193b58eb1e/mL/2024-04-15-11-19-48-wechselkursstatistik-data.pdf>. Swiss franc, 2010: <https://www.imf.org/external/pubs/ft/scr/2010/cr10140.pdf>. Swiss franc, 2020 to 2022: search summaries of the IMF's 2021 and 2024 country reports, not read directly
31. Bank for International Settlements, OTC derivatives turnover, bulk file: <https://data.bis.org/static/bulk/WS_DER_OTC_TOV_csv_col.zip>
32. Federal Reserve Bank of St. Louis, FRED series `KCFSI`, `VIXCLS` (Cboe), `BAA10Y`, `DTWEXBGS`, `IREXFUELS`, `EXPGSC1` and `PNFUELINDEXM`: <https://fred.stlouisfed.org/>
