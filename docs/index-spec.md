# Open Dollar Index specification

Status: draft v1.21, 2026-12-30. This replaces the two-index design in [v0.11](archive/index-spec-v0.11.md), which failed its tests. **The headline index is built and passes its [Fed tracking tests](#does-it-track-the-fed).** The [currency groups](#currency-groups) and [financial comparison](#financial-comparison) are built too. The [page](#page-design) went live as a beta on 2026-12-28 and is updated by the [daily workflow](#daily-update). The old indices have been removed from the code and kept in an [archive](#lessons-from-the-first-design). Values marked **(proposed)** await a decision; the main ones are in [Open decisions](#open-decisions).

## Purpose

Show how strong the US dollar is, what moved it, and whether the move was broad, on a free public page updated every working day.

There is one headline index, the **Open Dollar Index**, weighted by US trade like the Federal Reserve's broad dollar index. **We do not claim it measures the dollar better than the Fed's.** The claim is narrower:

- it closely tracks the Fed's index over a month or more;
- it is updated every working day, while the Fed publishes its rates weekly [13];
- it explains each move, which a single number cannot.

The index is relative. If every currency loses purchasing power together, it stays flat.

Out of scope: intraday values, a tradable product and forecasts.

## What changed from v0.11

| v0.11 | v1.0 | Why |
|---|---|---|
| Economic and Market indices | One trade-weighted headline index | Neither old index beat the Fed's. The Market Index was about 3% worse on all three of its deciding tests |
| Judged on beating the Fed | Judged on tracking the Fed, freshness and explanation | The old pass mark was almost impossible to reach; see [Lessons](#lessons-from-the-first-design) |
| Capital-flow weights in both indices | A comparison line only | They weakened the link with market stress |
| Market gap | Dropped | Over 12 months, 1.11 of its 1.31 points came from managed currencies |
| No split | Risk-sensitive, safe-haven and managed groups | They often move in opposite directions, which one number hides |
| Trade data two to four years old, averaged | Last year's trade, reviewed each September | China's weight was 12.4% on the old method, against 8.3% of 2025 trade |
| Taiwan left out | Taiwan included | Its central bank publishes a daily file |
| Caps, and 36 alternative versions | Neither | The headline has no blend or cap left to vary |
| One-year headline, daily change shown first | One-month headline; daily change shown last | Daily moves often disagree with the Fed's |

## Published series

| Series | Frequency | Definition |
|---|---|---|
| **Open Dollar Index** (headline) | Daily | Trade weights, all eligible currencies |
| Risk-sensitive, safe-haven and managed groups | Daily | The dollar against each group; see [Currency groups](#currency-groups) |
| Advanced and emerging economies | Daily | The dollar against each part; see [the split](#does-the-split-into-advanced-and-emerging-economies-match-the-feds) |
| Financial comparison | Daily | Same currencies as the headline, weighted by capital flows |
| Contributions | Daily | How much each currency added to or took from the headline's move |
| The dollar against each currency | Daily | The exchange rate, as a level that starts at 100, for every currency that has been in the index |
| Breadth | Daily | Share of the headline's weight against which the dollar rose |

Every index line equals 100 on 31 January 2011. Higher means a stronger dollar. The first move is on 1 February 2011.

## Currencies

1. The unit is the currency, not the country. Euro area members are combined from the date each joined.
2. A currency joins when its trade share is at least 0.5% at two consecutive yearly reviews, and leaves when it is below 0.4% at two consecutive reviews. The gap prevents churn. The first review, in 2010, decides alone.
3. It needs a daily rate from an approved source: the ECB [25], or the Bank of Canada [39] for the currencies the ECB also covers; for the Taiwan dollar, Taiwan's central bank [33]; or for the Vietnamese dong, Norway's central bank [37]. Shares for rule 2 are measured among currencies that pass this rule at the review being made, for both of the years compared.
   A currency whose approved rate starts after 2011 can first join at the first review by which that rate exists. For the dong, whose rate starts on 4 January 2021, that is the September 2021 review.
4. Places that use the dollar have no exchange rate to measure and are left out.

**Members today: 24.** These are the weights the September 2026 review gives, from 2025 trade:

| Currency | Weight | Currency | Weight | Currency | Weight |
|---|---:|---|---:|---|---:|
| Euro | 21.8% | Indian rupee | 3.6% | Hong Kong dollar | 1.1% |
| Mexican peso | 14.7% | Korean won | 3.5% | Israeli shekel | 0.8% |
| Canadian dollar | 11.8% | Vietnamese dong | 3.4% | Indonesian rupiah | 0.8% |
| Chinese yuan | 7.8% | Singapore dollar | 2.2% | Turkish lira | 0.7% |
| British pound | 5.4% | Brazilian real | 1.9% | Philippine peso | 0.7% |
| Japanese yen | 5.0% | Thai baht | 1.8% | Polish zloty | 0.6% |
| Taiwan dollar | 4.4% | Australian dollar | 1.5% | Swedish krona | 0.6% |
| Swiss franc | 3.8% | Malaysian ringgit | 1.5% | Danish krone | 0.6% |

The only changes since 2010 are the South African rand, a member from 2012 to 2018; the dong, which joined in 2021; and the zloty, which joined in 2025. Without the dong the zloty would have joined in 2024: a larger total makes every other share slightly smaller.

**Five of the Fed's currencies are still missing:** Chile, Colombia, Saudi Arabia, Argentina and Russia. Together they were 2.2% of 2025 trade with these countries and the eligible ones. The page must say so. Add one when an official, free, daily file with suitable terms is found.

## Weights

For currency *i* and calendar year *y*:

```
T(i,y) = goods imports + goods exports + services imports + services exports
w(i) = T(i,y) / sum over members j of T(j,y)
```

Goods leave out oil, gold and military equipment, as the Fed's do [2]. Goods come from the Census end-use workbooks [27] and services from BEA's Table 2.2 [28]. There is no cap and no averaging over years. The euro's share of trade has never been above 22.2%, and members' weights usually change little: between one and four points in total move between currencies each year.

### Yearly review

- New weights take effect on the **first weekday of September (proposed)** and use the previous calendar year's trade.
- Inputs must have been published by 31 July. In 2026, revised goods data came out on 9 June [34] and services by country on 7 July [28].
- If an input is late, keep last year's weights and say so on the page. Never mix years.
- From launch, each review's weights are frozen when made.

**The history is a reconstruction.** It uses today's revised trade figures, and assumes each year's data was out by 31 July, which has not been checked for every year. The page must say so.

### Financial comparison

This shows how the picture changes if currencies are weighted by capital flows instead of trade. It is never the headline and never blended into it.

It uses the headline's members and no cap. The calculation of financial shares is unchanged and is set out in [v0.11](archive/index-spec-v0.11.md#financial-share): US holdings of foreign debt and equity, foreign holdings of US securities, and bank positions. Two differences from the trade weights:

- **It is a year older.** Each September review uses holdings from two calendar years earlier, because Treasury's debt-by-currency tables come out too late. The first two reviews, in 2010 and 2011, therefore use 2008 and 2009.
- **The euro's weight is uncertain.** Leaving out Belgium, Luxembourg and Ireland, where many outsiders' holdings are kept, cuts it from 28.5% to 17.1%. Show both figures beside the weights; `summary.json` carries them.

If a year of holdings data is missing, the last weights stay in use and the check prints a warning.

**The largest differences in weight,** at the September 2026 review:

| Currency | Capital flows | Trade |
|---|---:|---:|
| Euro | 28.5% | 21.8% |
| British pound | 16.3% | 5.4% |
| Japanese yen | 11.3% | 5.0% |
| Chinese yuan | 5.6% | 7.8% |
| Mexican peso | 1.1% | 14.7% |

**What it shows, to 24 December 2026:**

| Period | Capital flows | Headline |
|---|---:|---:|
| 1 month | +1.6% | +1.4% |
| 1 year | +5.7% | +5.4% |
| 5 years | +10.9% | +9.3% |
| Since 31 January 2011 | +36.2% | +39.1% |

- **Usually the two agree. Sometimes they do not.** Their 250-day changes differ by 1.4 points on average, and by up to 4.6. The lines were furthest apart in April 2020, by 6.2%.
- **The weak points in the data matter less than the choice of weights.** Changing the method moves the line by at most 1.5% (leaving out the three custody centres). Leaving out banks' dollar claims moves it by 0.3%, and counting debt or equity by location by 0.5% and 0.3%.
- Neither line is more correct. They answer different questions: who the US trades with, and who it invests with.

Run `python3 research/flow_choices.py` to repeat these figures.

## Calculation

`FX(i,t)` is units of currency *i* per US dollar on day *t*. Sources quoting the other way round must be inverted first.

### Index

```
I(t) = I(t-1) × product over i of [ FX(i,t) / FX(i,t-1) ] ^ w(i,t)
I(base) = 100
```

The weights in force on day *t* apply to the move from *t-1* to *t*. Chaining means a change in weights alone never moves the index. The geometric mean means a rise and an equal reversal cancel out.

When the currency list changes on day *d*, the move from *d-1* to *d* is the first to use the new list. A joining currency therefore needs a rate for *d-1*.

The same formula gives each group's index and the financial comparison, using that series' own weights.

### Worked example

Three currencies weighted 50%, 30% and 20%. Against them the dollar moves +1%, -2% and 0% in a day:

```
100 × 1.01^0.5 × 0.98^0.3 × 1.00^0.2 = 99.891
```

### Contributions

Each currency's contribution to the day's move is:

```
c(i,t) = 100 × w(i,t) × ln[ FX(i,t) / FX(i,t-1) ]
```

These add up exactly to `100 × ln[ I(t) / I(t-1) ]`. For a longer period, add up the daily contributions; that stays exact even when weights or members change. Log changes differ slightly from percentage changes. For display, multiply each period's contributions by that period's percentage change divided by its log change, so that they add up to the percentage shown. When the log change is zero, use 1 as the multiplier.

In the worked example, the contributions are +0.498, -0.606 and 0.000, a total of -0.109. The second currency alone accounts for the fall.

### Breadth

Over a period from day *s* to day *t*, using today's members and weights:

```
B(s,t) = 100 × sum over i of w(i,t) × d(i)
d(i) = 1 if FX(i,t) > FX(i,s);  0.5 if equal;  0 if lower
```

For a period that begins before a member's first rate, leave that member out and rescale the other weights to 100%. Today this affects only the dong, and only the period since 2011; the page says so beside the figure.

Above 50 means the dollar rose against more than half the basket by weight. In the worked example breadth is 60, although the index fell: the dollar rose against half the basket and was flat against a fifth, but fell further against the rest.

### How unusual a move is

This says whether a change is large by the index's own past. For a period of a week, a month or a year ending on day *t*:

```
m(t) = | ln[ I(t) / I(s) ] |     s = last day on or before the same date one period earlier
U(t) = 100 × share of earlier days u, with a full period behind them, for which m(u) < m(t)
```

- Only size counts, not direction. Logs make a rise and the fall that reverses it the same size.
- The comparison uses every earlier day since 31 January 2011, not one per week, month or year, so the answer does not depend on where the count starts.
- **A period is compared only if the history before it holds at least ten that do not overlap.** So there is no figure for five years or for the whole period. There is none for a day either, because daily changes before May 2017 rest on rates read at a different hour.

This describes the index's past. It is not the chance of such a move happening again, and it says nothing about cause.

### Currency groups

Each September review puts every member in one group, using only information available by 31 July.

1. **Managed or unclassified:** the latest IMF annual report published by then does not call the currency "floating" or "free floating", or does not cover it.
2. For the rest, take ten years of weekly data to 31 July. Take weekly averages of the dollar's rate against the currency and of the VIX, a measure of expected US share-price swings, and correlate the weekly changes in their logs. With correlation *r* over *n* weeks:

```
t = r × sqrt( (n - 2) / (1 - r²) )
```

- **Risk-sensitive:** *t* is 2 or more. The dollar has tended to rise against it when markets were nervous.
- **Safe haven:** *t* is −2 or less. The dollar has tended to fall against it.
- **Neither:** anything between, or fewer than 100 weeks of data.

Within a group, weights are the headline weights rescaled to 100%. If a group is empty for part of a period, its change for that period is not shown. Always name the currencies next to the group. Do not show a group that has no members, and list any "neither" currencies in the weights table.

Two details for the record: the first IMF report we hold came out on 8 October 2010, after the first review but before the index's first day, so the 2010 review uses it. The IMF does not cover Taiwan, which is not a member, so the Taiwan dollar is always "managed or unclassified".

**What the rule gives.** Built on 2026-12-28 with the rule unchanged. For the September 2026 review:

| Group | Currencies | Share of the index |
|---|---|---:|
| Risk-sensitive | Euro, Mexican peso, Canadian dollar, pound, Indian rupee, won, real, baht, Australian dollar, ringgit, shekel, rupiah, Philippine peso, zloty, krona | 70.9% |
| Safe haven | Yen | 5.0% |
| Neither | Swiss franc | 3.8% |
| Managed or unclassified | Yuan, Taiwan dollar, Vietnamese dong, Singapore dollar, Hong Kong dollar, Turkish lira, Danish krone | 20.3% |

- **The yen is the only constant safe haven.** The Swiss franc joins it in 2020 and 2025 only. In other years its link with the VIX is too weak, or the IMF called it managed.
- **The euro moves in and out** of the risk-sensitive group. It was "neither" from 2020 to 2025, and returned in 2026. At 22% of the index, that changes what the group means, so the page must note every change of group. `summary.json` lists them.
- **The managed group is not calm by definition.** The Singapore and Taiwan dollars have clear links with the VIX, but the rule puts the IMF's classification first.

**How the groups have behaved.** Each week uses the groups in force at the time, which were set from earlier data only:

| Dollar against | Correlation with the VIX, all 828 weeks | Average move in the tenth of weeks when the VIX rose most | The same, 2011 to 2018 | The same, from 2019 |
|---|---:|---:|---:|---:|
| Whole index | +0.30 | +0.35% | +0.27% | +0.44% |
| Risk-sensitive | +0.38 | +0.57% | +0.46% | +0.69% |
| Safe haven | −0.22 | −0.50% | −0.77% | −0.23% |
| Managed or unclassified | +0.17 | +0.13% | +0.10% | +0.16% |

- **The risk-sensitive pattern is steady. The safe-haven one has faded:** since 2019 the dollar's average loss against that group in nervous weeks has been about a third of what it was.
- In the most nervous weeks, the dollar moved in opposite directions against the two groups 54% of the time, against 41% in all weeks.
- The rule was fixed before these results, but after earlier looks at the same data. This describes the past. It is not proof that the pattern will last, and the page must not present it as a forecast.

Run `python3 research/group_record.py` to repeat these figures.

**Correction.** An earlier version of this section showed 20% of the index as managed and said only the zloty was misplaced. In fact six floating currencies were in the wrong group, because our IMF table left them out: the zloty, rupiah, shekel, ringgit, Philippine peso and baht.

### Data handling

- **Most daily rates come from the Bank of Canada, from 2 May 2017** [39]. Each is the average of quotes taken every minute from 8:00 to 16:00 in New York, so it covers noon, when the Fed reads its rates. The Bank publishes by 16:30 there, in Canadian dollars per unit, so each is divided into its US dollar rate. It covers about 94% of the index by weight today.
- **The ECB's rates** [25] are used before that date, for the Israeli shekel, Philippine peso and Danish krone, and for the rupiah, which the Bank prints to only two figures. The baht and ringgit also use them from January 2020 to April 2026, and the zloty before May 2026. The ECB sets its rates at about 14:10 Central European Time, about four hours before the Fed.
- **When the Bank has no rate** for a currency on an ECB working day, as on a Canadian holiday, use its last one, moved by the change in the ECB's (or Taiwan's) since. The Bank's next rate replaces the estimate, so errors do not build up.
- **Taiwan's own rate** is the Taipei interbank close [33], set many hours before the Fed's reading. Since May 2017 it is used only when the Bank of Canada has none. If it is missing on an ECB day, carry the last one forward.
- **Vietnam's rate** comes from Norges Bank, Norway's central bank [37], as kroner per 100 dong and kroner per dollar, both read at the ECB's fixing time. Dividing one by the other gives dong per dollar. It is a market rate, unlike the central rate Vietnam's own central bank sets, which was about 1.4% lower in mid-December 2026. The dong figure has only three significant digits, so a day's rate can be up to about 0.13% off. That is under 0.01% of the index and does not build up. Norges Bank publishes at about 16:00 Central European Time; carry the last rate forward on days it is closed.
- **If a rate arrives after its day was published,** the next run replaces the one carried forward and logs it in `revisions.csv`.
- The index has a value only on ECB working days. On a currency's local holiday, carry its last rate forward. **A day is not published until the Bank of Canada has rates for it or for a later day.** So on a Canadian holiday, about eight working days a year, the page waits until the next working day.
- Flag any daily move over 10% **(proposed)** for review. Do not remove it automatically, since devaluations are real.
- For a redenomination, rescale the earlier rates so the change of unit has no effect.

## Tests

### Does it track the Fed?

Compare the headline with the Fed's published broad index (`DTWEXBGS`) on days both exist, from 31 January 2011. All changes are 100 times the change in the log.

| Measure | Pass mark |
|---|---:|
| Correlation of 5-day changes | At least 0.90 |
| Correlation of 21-day changes | At least 0.98 |
| 21-day changes in the opposite direction, when the Fed's is 0.5 or more | At most 2% of days |
| Average absolute difference in 250-day changes | At most 0.75 points |
| Largest difference in 250-day changes | At most 2.0 points |

**Result, 31 January 2011 to 18 December 2026: all five pass.** This is the index with the Bank of Canada's rates from May 2017. Both earlier versions also passed all five: on ECB rates throughout, 0.937, 0.985, 0.4%, 0.27 and 1.72; and before Vietnam was added, 0.937, 0.985, 0.4%, 0.28 and 1.80.

| Measure | Open Dollar Index | Pass mark | Fed's weights on the same rates |
|---|---:|---:|---:|
| Correlation of 5-day changes | 0.968 | 0.90 | 0.969 |
| Correlation of 21-day changes | 0.992 | 0.98 | 0.992 |
| Opposite 21-day changes | 0.2% | 2% | 0.2% |
| Average 250-day difference | 0.22 | 0.75 | 0.31 |
| Largest 250-day difference | 1.30 | 2.0 | 1.44 |

- **The rates were the main limit, not our weights.** The Fed's own weights, without the seven currencies the ECB lacks, do about as well as ours on the same rates.
- **The match is closer from May 2017,** when the Bank of Canada's rates begin. See [Switching to New York rates](#switching-to-new-york-rates).
- **There is little drift.** Since the start our index is up 39.7% and the Fed's 40.3%, to 18 December 2026.
- Full results are in `data/validation/tracking.csv`. Run `python3 -m dollarindex track` to repeat them.

The third measure counts only days when the Fed's 21-day change was 0.5 or more. The pass marks were set on 2026-12-28, before the index was first built, but after measuring a close relative, the Fed's own weights on ECB rates:

| Change over | Correlation with the Fed | Opposite direction | Average difference |
|---|---:|---:|---:|
| 1 day | 0.69 | 27% | 0.20 |
| 5 days | 0.94 | 11% | 0.20 |
| 21 days | 0.985 | 4.5% | 0.21 |
| 250 days | 0.997 | 2% | 0.33 |

In this table, opposite moves are counted on all days, however small the change. So these tests are checks for mistakes and drift, not evidence that the index is better. Daily changes had no pass mark here, because on ECB rates the two indices read the market hours apart. The [switch](#switching-to-new-york-rates) set one from May 2017. Rerun the tests at every yearly review.

### Adding Vietnam

Craig decided on 2026-12-28 to add the Vietnamese dong from the September 2021 review, using the Norwegian central bank's rate. **These rules were written before the index was rebuilt or any Fed test was run with Vietnam in it.** They were written after comparing the rate with Poland's (see below) and after a rough estimate that past values would move by at most about 0.25%.

1. All five Fed tracking tests above must still pass, with the same pass marks, over the whole period from 31 January 2011.
2. No published value dated before 1 September 2021 may change, beyond rounding of 0.0001.
3. No published headline value may change by more than 0.5%.
4. The rate must agree with the National Bank of Poland's weekly dong rate [38], converted to dollars, to within 0.5% on average and 1.5% at most, on days both exist. **This was already known to hold:** 0.10% on average and 0.51% at most over 310 days.

If any fails, Vietnam is not added, and the result is reported here. These tests check for mistakes. They cannot show that adding Vietnam makes the index better.

**Result, 2026-12-28: all four hold.**

1. All five Fed tests pass, with results shown [above](#does-it-track-the-fed). They barely changed, which was expected of a currency this size.
2. No value before 1 September 2021 changed.
3. The headline's largest change is 0.27%, on 7 May 2026. Its latest value changes by 0.02%, and its one-year rise falls from 5.8% to 5.5%.
4. As above.

The managed group changes more, by up to 1.3%, because Vietnam is a sixth of it. The financial comparison changes by up to 0.02% and the risk-sensitive group by up to 0.06%, the latter because the zloty joins a year later. All are logged in `revisions.csv`.

### Is it fresher?

For the first 60 working days after launch, record when each day's value appears and the latest date the Fed has published at that moment. **Pass:** ours is published the same day, by New York time, at least 95% of the time **(proposed)**, and its data is newer than the Fed's on more than half of those days.

### Does it get there sooner?

**Question:** on the afternoon we publish our value for a day, how well does it predict the Fed's value for that same day, which the Fed has not yet published?

These rules were fixed on 2026-12-28, before the first run.

**What was public.** The Fed publishes each week's daily values on Monday at 4:15 p.m. in New York, or on the next business day after a holiday [36]. `data/fed/h10-first-prints.csv` holds the real date of each of the 415 releases since the new index began in February 2019, and the values each one printed. We publish at about 16:37 Central European Time, so a release counts only from the next day. On a Tuesday, the Fed's latest value is usually two working days old. On a Monday, it is six.

**The forecast.** The Fed's last public value, plus our index's change from that day to today. Nothing is fitted. There is one forecast per ECB working day, for the same day only.

**What it is compared with:**

- *No change:* the Fed's last public value.
- *Scaled DXY:* the DXY recreated from the same ECB rates, multiplied by the slope of the Fed's 5-day changes on the DXY's. The slope uses only days up to the Fed's last public value, from 31 January 2011. Scaling makes the DXY a stronger rival than it is on its own, because it moves more than the Fed's index. The unscaled DXY is reported but not judged.

**Error** is the root mean square of the actual change minus the forecast, in log points times 100. The lower bound is the 5th percentile of 2,000 redrawn samples, made from runs of four consecutive releases.

| Measure | History | Since launch |
|---|---:|---:|
| Error below no change | At least 50% | At least 40% |
| The same, lower bound | At least 40% | At least 25% |
| Error below scaled DXY | At least 20% | At least 10% |
| The same, lower bound | At least 10% | At least 0% |
| Weekdays on which our error is smaller than both | All 5 | At least 4 of 5 |
| Right direction, when the Fed's change is 0.5 or more | At least 90% | At least 85% |

**History test.** All ECB working days that also have a Fed value, from 6 February 2019 to 18 December 2026. It uses the index exactly as published in commit `e2b273a`: spec v1.6, with 23 currencies and **without Vietnam**. A later version of the index is not substituted, whatever the result. All six marks must be met twice: with the Fed's values as they stand today, and as first printed. The second includes the Fed's later-corrected misprints and yearly revisions, which nobody could have known about.

**Confirmation since launch.** The history test cannot settle the question alone, for two reasons:

- We had already seen this data. Our 5-day changes were known to have a correlation of 0.937 with the Fed's, so a pass on history is likely.
- The history uses today's revised trade figures, not those known at the time.

So the test is repeated on the first 26 Fed releases that cover days from 28 December 2026, read from this repository's git history: what we published, when, and what the Fed had published by then. The index is whatever was live each day, including any new currencies or rates. The index switched to the [Bank of Canada's rates](#switching-to-new-york-rates) on 28 December 2026, before any day in this check was published, so the whole check uses them. The history test used the ECB's. A Canadian holiday has no forecast, because its value is published a day late. No result is given before all 26 are in, around the end of June 2027. Its marks are looser because the sample is smaller.

**Could the test pass, and could it fail?** Checked first, with 300 made-up histories each, using our real index and gaps of the size [already measured](#does-it-track-the-fed). No Fed values were used.

| If the Fed's index really | History passes | 26 releases pass |
|---|---:|---:|
| follows ours, with gaps as measured | 100% | 91% |
| follows ours, with gaps 1.5 times as large | 79% | 65% |
| follows a scaled DXY | 0% | 0% |
| moves on its own | 0% | 0% |

**Result on history, run once on 2026-12-28: pass.** All six marks were met on both versions of the Fed's values, over 1,940 days and 411 releases.

| Measure | Fed's values today | As first printed | Pass mark |
|---|---:|---:|---:|
| Error below no change | 54.3% | 53.8% | 50% |
| The same, lower bound | 48.7% | 48.0% | 40% |
| Error below scaled DXY | 25.1% | 24.8% | 20% |
| The same, lower bound | 16.9% | 16.4% | 10% |
| Weekdays with the smallest error | 5 | 5 | 5 |
| Right direction on clear moves | 98.5% | 98.5% | 90% |

| Error, by day we publish | Our index | No change | Scaled DXY |
|---|---:|---:|---:|
| Monday | 0.27 | 0.81 | 0.47 |
| Tuesday | 0.28 | 0.47 | 0.32 |
| Wednesday | 0.30 | 0.52 | 0.35 |
| Thursday | 0.31 | 0.67 | 0.40 |
| Friday | 0.31 | 0.71 | 0.41 |
| All days | 0.29 | 0.64 | 0.39 |

- **It is an estimate, not the Fed's number.** Half the time it was within 0.16 points and nine times in ten within 0.45, but the worst miss was 1.75, in November 2022.
- **The gain is smallest on Tuesdays,** when the Fed's figure is only two working days old: our error is then 40% below no change and 13% below the scaled DXY.
- **The gaps were larger than the simulation's main case assumed.** The error was 0.29, not the 0.25 its daily gaps imply. That makes the confirmation less certain to pass than the 91% above.
- **Our rates' early hour is a likely cause.** The ECB sets its rates at about 14:10 Central European Time, usually 20 minutes before major US data. Later moves reach the Fed's noon rates but not ours until the next day.

**The confirmation since launch has not started counting:** 0 of 26 releases so far. Until it passes, any mention of this result must say that it is on past data.

**What a pass would mean.** That our page gives a good early estimate of a number the Fed publishes days later. It would not mean the index is better than the Fed's, or that it forecasts the dollar: anyone with the same rates and similar weights could do it.

Run `python3 research/sooner.py simulate`, `history` or `live`.

### Would New York rates match daily moves better?

**Question:** does our index follow the Fed's *daily* moves better if its rates are read during the New York day? The Fed reads its rates at noon in New York. The ECB's are set about four hours earlier, and the daily correlation is only 0.69.

This was a study, and changed nothing that was published. These rules were fixed on 2026-12-28, before any index using the new rates was compared with the Fed's. Only their dates, currencies and gaps from the ECB's rates had been looked at.

**The rates.** The Bank of Canada publishes one rate per currency each Canadian working day by 16:30 in New York [39]. Each is the average of quotes taken every minute from 8:00 to 16:00, leaving out the highest and lowest 2.5%. They are in Canadian dollars per unit, so each is divided into the Bank's US dollar rate.

- **Period:** 1 May 2017, when this method became the only one, to 18 December 2026.
- **Currencies it lacks keep their present source:** the dong, shekel, Philippine peso and Danish krone throughout; the baht and ringgit from January 2020 to April 2026; the zloty before May 2026. So does the rupiah, which the Bank prints to only two figures (0.000078). A move uses the Bank's rates only when it has both of them, so a change of source is never counted as a move.

**A fair comparison.** Both versions use the same days, members and weights: only days on which the ECB, the Bank and the Fed all have a value. Changes run from one such day to the next.

| Measure | Mark |
|---|---:|
| **Daily moves** | |
| Correlation with the Fed's daily changes | At least 0.85 |
| Gain over the ECB version | At least 0.10 |
| The same, lower bound | At least 0.05 |
| Error in daily changes, against the ECB version | At least 25% lower |
| The same, lower bound | At least 15% lower |
| Opposite direction, when the Fed's daily change is 0.25 or more | At most 10% |
| Years in which the daily correlation is higher, 2017 to 2026 | All |
| **Longer moves** | |
| Correlation of 5-day and of 21-day changes | No lower than the ECB version |
| The five [tracking tests](#does-it-track-the-fed), over this period | All pass |
| **For switching only** | |
| Error in 21-day changes, against the ECB version | At least 10% lower |
| The same, lower bound | Above 0% |

Error is the root mean square difference from the Fed's change. Lower bounds are the 5th percentile of 2,000 redrawn samples, made from runs of 21 days (42 for the 21-day error), with both versions redrawn together.

**What each outcome means:**

- **Any daily or longer mark missed:** leave the index as it is.
- **Those all met, but not the last two:** the rates are worth a second, daily figure, but not a switch, because the page leads with the one-month change.
- **All met:** the rates are good enough to switch to. That is not yet a reason to switch. Costs the test does not measure can still argue for the second figure or for no change: publishing at about 22:30 Central European Time instead of about 16:30, a history that starts in 2017, Canadian holidays, and rules already fixed around ECB rates.

Reported but not judged: the same comparison with only the currencies the Bank has quoted throughout; with the Fed's own weights; and the error in predicting the Fed's unpublished value for the same day, by the rules [above](#does-it-get-there-sooner).

**Could the test pass, and could it fail?** Checked first, with 300 made-up histories each. All give the ECB version the daily correlation of 0.69 already measured.

| If really | Switch | Second figure | Leave |
|---|---:|---:|---:|
| the hour explains all of the gap | 100% | 0% | 0% |
| the same, with busier New York afternoons | 100% | 0% | 0% |
| the hour explains about half of the gap | 0% | 0% | 100% |
| the Bank's rates are as far from noon as the ECB's | 0% | 0% | 100% |

An all-day average is smoother than a noon rate, which alone keeps the daily correlation to about 0.95 at best.

**Result, run once on 2026-12-28: every mark met, so the rates are good enough to switch to.** It covers 2,330 days, from 2 May 2017 to 18 December 2026.

| Measure | ECB version | Bank of Canada version | Mark |
|---|---:|---:|---:|
| Correlation of daily changes | 0.686 | 0.966 | 0.85 |
| Gain, and its lower bound | | 0.280; 0.254 | 0.10; 0.05 |
| Error in daily changes, and its lower bound | | 68% lower; 67% | 25%; 15% |
| Opposite direction on clear days | 13.7% | 0.4% | 10% |
| Years with a higher daily correlation | | 10 of 10 | All |
| Correlation of 5-day changes | 0.938 | 0.993 | No lower |
| Correlation of 21-day changes | 0.985 | 0.997 | No lower |
| Opposite 21-day changes | 0.3% | 0.0% | 2% |
| Average 250-day difference | 0.28 | 0.20 | 0.75 |
| Largest 250-day difference | 1.56 | 0.86 | 2.0 |
| Error in 21-day changes, and its lower bound | | 58% lower; 55% | 10%; 0% |

- **The hour was the limit, not our weights.** With the Fed's own weights the Bank's rates give 0.968, almost the same as ours. With only the currencies the Bank has quoted throughout, the figure is also 0.968.
- **It holds every year.** The yearly figure is between 0.958 and 0.971, against 0.62 to 0.77 for the ECB version.
- **The two versions do not drift apart.** Over the whole period they differ by 0.05 points. They were furthest apart on 10 November 2022, by 1.3 points: US inflation figures came out after the ECB's reading, which showed the dollar up 0.4% that day while the Fed's index fell 1.0%.
- **It would also be a closer early estimate.** The error in predicting the Fed's unpublished value for the same day, from February 2019, is 0.09 against 0.29. This was not judged, and it leaves out that the Bank publishes six hours later. On Mondays that is just after the Fed's weekly release, not before it.
- **Closer to the Fed does not mean better than the Fed.** This shows that we would match its reading more closely, nothing more.

Run `python3 research/new_york.py simulate` or `compare`.

### Switching to New York rates

Craig decided on 2026-12-28, after seeing the result above, to switch the index to the Bank of Canada's rates. **These rules were written before the index was rebuilt with them.** The study had already shown a daily correlation of 0.966 and a largest change of 1.3% on the days it covered. It left out days when the Bank was closed; the rebuilt index has to cover them, so its result is new.

**How the rates join.**

1. From 2 May 2017, each currency the Bank quotes uses the Bank's rate. Before that, and for the currencies it lacks, nothing changes.
2. When the Bank has no rate for a currency on an ECB working day, use its last one, moved by the change in the present source since that day. The next rate from the Bank then replaces the estimate, so errors do not build up.
3. The index keeps its ECB working days. **It is not published for a day until the Bank has rates for that day or a later one.** On a Canadian holiday the page therefore waits until the next working day, and never shows a value it expects to replace.
4. Weights, members and past groups do not change.

**What must hold:**

1. All five Fed tracking tests pass, with the same marks, from 31 January 2011, and none is worse than with ECB rates.
2. No published value dated before 2 May 2017 changes, beyond rounding of 0.0001.
3. From 2 May 2017, on every day that also has a Fed value, including the Bank's closed days, the correlation of daily changes is at least 0.95.
4. No published headline value changes by more than 2.0%, and the latest by no more than 0.3%.

If any fails, the switch is not made, and the result is reported here.

**Result, 2026-12-28: all four hold.**

1. All five Fed tests pass, and each is closer than with ECB rates: see [above](#does-it-track-the-fed).
2. No value before 2 May 2017 changed.
3. The daily correlation is 0.953 over 2,373 days, against 0.682 with ECB rates. **It passes narrowly.** It is below the study's 0.966 because it includes the Bank's closed days, when the rates are estimated from the ECB's, and currencies changing source.
4. The headline's largest change is 1.24%, on 10 November 2022. The latest value, for 24 December 2026, changes by 0.13%, and its one-year rise falls from 5.5% to 5.4%.

The other lines change more: the safe-haven group by up to 2.6%, the financial comparison by 1.7%, the risk-sensitive group by 1.0% and the managed group by 0.9%. All are logged in `revisions.csv`. Working out the groups again on the new rates would put every currency in the same group at every review.

**What this does to other tests.** The [freshness test](#is-it-fresher) and the ["sooner" confirmation](#does-it-get-there-sooner) cover days from launch on. The switch was made on launch day, before any such day was published, so both use the new rates throughout. Their reports must say that the "sooner" history test used the ECB's. The page says the same.

### Is the size comparison sound?

The page is to say how large a move is [by the index's own past](#how-unusual-a-move-is). **These rules were fixed on 2026-12-28, before any of these shares had been worked out.**

**The risk.** Our history joins two sets of rates in May 2017, and it is our reconstruction. Either could make a move look more or less unusual than it was. The Fed's index has neither problem. So work out *U* for each day twice, once from our index and once from the Fed's, over the same days and against the same days, and compare. For this check each day is compared with all other days, not only earlier ones, so that early days have enough to compare with.

| Average absolute difference in *U* | Pass mark |
|---|---:|
| One week | At most 10 points |
| One month | At most 5 points |
| One year | At most 5 points |

The page gives the answer in tenths, so 5 points is half a step. A week is allowed a full step, because weekly changes match the Fed's less well. **A period that misses its mark is not shown.** Two unrelated indices would differ by about 33 points, so the test can fail.

Reported but not judged: the same figures before and after May 2017; how often the two are within 10 points; and how much *U* would change if only separate, non-overlapping periods were counted.

**Result, run on 2026-12-28: all three pass,** on 3,907 days to 18 December 2026. The week and the month pass narrowly.

| | One week | One month | One year |
|---|---:|---:|---:|
| Average difference, in points | 8.8 | 4.8 | 2.3 |
| Pass mark | 10 | 5 | 5 |
| Before May 2017 | 14.0 | 7.4 | 2.5 |
| Since May 2017 | 5.4 | 3.2 | 2.1 |
| Days within 10 points | 70% | 87% | 99% |
| Average change if only separate periods were counted | 0.7 | 2.1 | 7.7 |

- **Read the tenths as approximate.** By the Fed's index a monthly move could easily fall in the next tenth, and a weekly one more often. The page therefore says "about".
- **The match is much closer since May 2017,** when our rates begin to cover the hour the Fed reads its own. New moves are of that kind, but they are compared with a history that includes the older ones.
- **The yearly answer is the least certain, for another reason.** The history holds only about 15 separate years, and which ones are counted changes the answer by almost a step. The page says so.

On 24 December 2026 the shares were 31% for the week, 63% for the month and 72% for the year.

Run `python3 research/move_size.py` to repeat the check.

### Does the split into advanced and emerging economies match the Fed's?

**Question:** the Fed publishes its broad index in two parts, for advanced foreign economies (`DTWEXAFEGS`) and emerging market economies (`DTWEXEMEGS`). If ours is split the same way, does each part follow the Fed's, and does the split show correctly which side moved more?

**These rules were fixed on 2026-12-28, before our two parts were compared with the Fed's.** Two things had been seen: how the Fed's advanced index changed over four periods, which is in the README, and the checks below, which use none of the Fed's index values.

**The split.** It follows the Fed's list, so that it can be tested against the Fed's own figures.

- **Advanced:** euro, Canadian dollar, yen, pound, Swiss franc, Australian dollar and Swedish krona, as in the Fed's index [2]; and the Danish krone, which the Fed leaves out. The IMF counts Denmark as advanced [41].
- **Emerging:** every other member. The Fed leaves out the Polish zloty, Turkish lira and South African rand; the IMF does not count any of the three as advanced [41].
- The Fed gives no rule for its list, and the IMF's differs: it counts Korea, Taiwan, Singapore, Hong Kong and Israel as advanced. The page must say that we follow the Fed.
- Within each part, weights are the headline's, rescaled to 100%. Members, reviews and rates do not change, and the headline does not change.

**What must hold,** on days both exist from 31 January 2011, measured as in the [tracking tests](#does-it-track-the-fed):

| Measure | Advanced | Emerging |
|---|---:|---:|
| Correlation of 5-day changes | At least 0.90 | At least 0.90 |
| Correlation of 21-day changes | At least 0.98 | At least 0.98 |
| Opposite 21-day changes, when the Fed's is 0.5 or more | At most 2% | At most 2% |
| Average 250-day difference | At most 0.75 | At most 1.25 |
| Largest 250-day difference | At most 2.5 | At most 4.0 |

And one for the split itself: over 21 days, when the Fed's two parts differ by 0.5 or more, ours name the wrong one as the larger rise on **at most 3%** of days.

If any fails, the split does not go on the page, and the result is reported here.

**Why some marks are looser than the headline's.** Each part is about half the index, so the same fault counts for about twice as much. The Fed's five currencies that we lack are 2.2% of the whole, but 4.5% to 7% of the Fed's emerging index. They include the Argentine peso, which has lost most of its value.

**Could the test pass, and could it fail?** Checked first against stand-ins for the Fed's two indices: its published weights, on the currencies we have, with our rates.

| Our split | Result against the stand-ins |
|---|---|
| As above | Meets every mark; the wrong part is named on 0% of days |
| As above, with the ECB's early rates throughout | Meets every mark; 0.1% |
| Mexico, or the euro, on the wrong side | Fails most marks; 31% and 16% |
| Canada, or China, on the wrong side | Fails at least two; 10% and 9% |
| The IMF's list instead of the Fed's | **Meets every mark;** 2% |

So the test catches a large currency on the wrong side, but cannot tell the Fed's list from the IMF's. A pass shows that the split is built correctly. It does not show that this is the best way to divide the currencies.

**Result, run on 2026-12-28: all 11 marks met,** from 31 January 2011 to 18 December 2026, so the split is on the page.

| Measure | Advanced | Emerging |
|---|---:|---:|
| Correlation of 5-day changes | 0.961 | 0.972 |
| Correlation of 21-day changes | 0.990 | 0.991 |
| Opposite 21-day changes | 0.3% | 0.2% |
| Average 250-day difference | 0.18 | 0.33 |
| Largest 250-day difference | 1.64 | 1.68 |

The wrong part was named on 0.5% of days when the Fed's two clearly differed.

**What it shows, to 24 December 2026:**

| Period | Against advanced | Against emerging | Headline |
|---|---:|---:|---:|
| 1 month | +1.9% | +0.8% | +1.4% |
| 1 year | +7.5% | +3.3% | +5.4% |
| 5 years | +10.6% | +8.0% | +9.3% |
| Since 31 January 2011 | +38.0% | +40.1% | +39.1% |

- **Each part is about half the index:** 50.4% advanced and 49.6% emerging at the September 2026 review.
- **The two end up close but take different paths.** They were furthest apart on 10 April 2015, when the dollar's rise since 2011 was 27% against advanced economies and 12% against emerging ones.
- **The emerging part has drifted a little from the Fed's.** To 18 December 2026 ours is up 40.8% and the Fed's 42.6%. The currencies we lack are a likely cause, but this was not tested. For the advanced part it is 38.4% and 38.1%.
- **Daily moves,** reported but not judged: since May 2017 the correlation with the Fed's is 0.945 for advanced and 0.953 for emerging economies.

`python3 -m dollarindex track` repeats the tests. The rule and marks are in `dollarindex/economies.py`.

### Do the single-currency figures add up?

The page is to show the dollar against one currency at a time, from a new file, `currencies.csv`. These rules were written on 2026-12-28, before the file was made or any result seen. They check that the new figures are right. They say nothing about whether the index is a good one.

| Check | Pass mark |
|---|---|
| Rebuild the headline index from `currencies.csv` and `weights.csv` alone, and compare it with `series.csv` | Largest difference on any day at most 0.01 index points |
| Compare the dollar's level against each currency with the Fed's own H.10 noon rates, for the 17 currencies in the test file, on every shared day since 4 February 2019. Both start at 100 on that day | For every currency, average difference, ignoring sign, at most 0.5% |

The second would catch a rate the wrong way round, a wrong currency or a slow drift. It leaves some room because our rates are read at other hours than the Fed's. It cannot check the seven current members that are not in the test file: the dong, shekel, rupiah, lira, Philippine peso, zloty and Danish krone. If either check fails, the section does not go on the page.

**Both passed, on data to 24 December 2026.** The rebuilt index is never more than 0.0004 points from the published one. Beside the Fed's rates, the Mexican peso differs most, by 0.33% on average, then the baht and the real at 0.17%; the euro differs by 0.07%. `python3 -m tests.test_currencies` shows every figure, and the tests repeat both checks before each update is published.

### Are the figures for a visitor's own dates right?

Visitors are to be able to pick any two dates. The figures for each pair cannot be worked out in advance, so the browser will work them out from the published files `series.csv`, `currencies.csv` and `weights.csv`. That breaks the older rule that the browser does no index calculations, so these checks replace it. They were written on 2026-12-28, before the code or any result.

Python works out the same figures separately, from the full-precision rates and weights. The comparison uses 300 pairs of dates drawn at random with a fixed seed, plus the start and end of every set period.

| Check | Pass mark |
|---|---|
| The index's change, each group's and each part's | Within 0.01 percentage points, for every pair |
| What each currency added, and each group and part | Within 0.01 percentage points, for every pair |
| What the currencies added, in total | Within 0.01 percentage points of the index's change, for every pair |
| The dollar against each currency | Within 0.01% of the level, for every pair |
| Breadth | Within 1 point for at least 99% of pairs. A currency that has hardly moved can count as unchanged in the rounded file, which moves breadth by half its weight |
| Picking the dates of a set period | The same figures as that period shows, within 0.01, in every section |

If any check fails, visitors cannot pick dates. The first five run again before each update is published. These checks say nothing about whether the index is a good one.

**All passed, on data to 24 December 2026, with one difference explained below.** Over 306 pairs, the largest gaps were:

| Figure | Largest gap |
|---|---|
| Changes in the index, groups and parts | 0.0001 points |
| What each currency, group and part added | 0.0003 points |
| The currencies' total beside the index's change | 0.0005 points |
| The dollar against each currency | 0.001% |
| Breadth | 0.7 points; every pair within 1 point |

The set periods' dates give the same figures in every section but one. Since 2011, the dong shows +12.9% for a visitor's own dates and +12.8% under "All". Its first rate is from 4 January 2021, and "All", drawn every four weeks, starts its line on 13 January. The visitor's figure is the more exact. Figures shown to fewer decimals can also round differently in the last one.

`python3 -m tests.test_dates` shows the gaps. The tests need Node, which GitHub's runners have, and are skipped on a computer without it.

### Does it explain?

- Contributions add up exactly to the move shown, for every period.
- The page shows the difference between our change and the Fed's for the same dates.
- Five people who have not seen the page can each say, within a minute, whether the dollar is up or down, what moved it most, and whether the move was broad **(proposed)**.

### Does the TradingView indicator work out the same index?

**Question:** does our [TradingView indicator](#tradingview-indicator) do the index's arithmetic correctly, and how far can its line stray from ours? It applies our weights to TradingView's own exchange rates, because TradingView cannot read our files. These rules were fixed on 2026-12-28, before the indicator was written.

**1. The arithmetic,** checked by tests on every build. The weights and starting values in the indicator are read back out of its text, and its steps are repeated on *our* exchange rates.

- Every weight is the published one, to four decimals.
- From 31 January 2011, every day is within 0.01 of the published index.
- Started at any later September review instead, the latest value is within 0.01 of the published one.

The indicator's own code is also run once, outside TradingView, on our rates. The same 0.01 applies.

**2. Other rates,** reported and not judged. The index rebuilt on ECB rates alone shows how far a different reading of the same currencies drifts from the published line. TradingView's rates may drift by more or less.

**3. On TradingView itself.** Only a person with an account can check this. On a daily EURUSD chart, before the indicator is published there:

- It runs without an error and names no missing currency.
- On the latest day we have published, and on the same day one and five years earlier, its level is within 1% of ours.

If any of these fails, do not publish it on TradingView until the cause is known. Passing shows that it follows our index, not that it is better than any other.

**One rule was changed on 2026-12-28, before anything was run on TradingView.** The third part first asked for each of the last five daily changes to be within 0.3 points. The ECB comparison below showed that to be a bad test: a sound index read at another hour would miss it about 40% of the time. The levels one and five years earlier replaced it. The ECB version is within 1% on 99.9% of days since May 2017.

**Results, 2026-12-28:**

1. **The arithmetic: pass.** The tests reproduce the index from all 17 starting points. The indicator's own code, run in PineTS 0.13.2, a separate program that runs TradingView's language, was never more than 0.0002 from the published index over 4,071 days. PineTS is not TradingView, so this does not show that TradingView accepts the script.
2. **Other rates.** Since May 2017, when the published index left ECB rates, the index on ECB rates alone is 0.11% from it on average, 1.3% at most (11 November 2022), and 0.13% on 24 December 2026. A single day's change differs by 0.15 points on average and 1.3 at most.
3. **On TradingView: pass.** Craig ran it on a daily EURUSD chart (ICE rates) on 2026-12-28. It gave no error and named no missing currency. The chart could not be zoomed in far enough to point at the three days, so their levels were measured from the height of the line in his screenshots. TradingView did not display them.

   | Day | Indicator, measured | Published | Gap |
   |---|---:|---:|---:|
   | 24 December 2026 | 139.3 | 139.12 | 0.1% |
   | 24 December 2025 | 132.2 | 131.97 | 0.1% |
   | 24 December 2021 | 127.4 | 127.29 | 0.1% |

   Each pixel is worth less than 0.06 points, so the measurement is much finer than the 1% mark. The last row comes from a screenshot whose axis labels were cut off; its scale was worked out from the gridlines and the level shown. The one published day TradingView did display, 9 January 2023, read 132.95 against our 132.77. Across the 1,937 days in the longest screenshot, from mid-2019, the line was 0.2% from ours on average.

### Does the small chart work on other people's sites?

**Question:** does the [chart for other websites](#chart-for-other-websites) show the right figures, whole and readable, on pages we don't control? These rules were fixed on 2026-12-28, before the chart was written.

**1. The figures,** checked by tests on every build.

- For each period, the headline, the line and its last value are the ones the main page shows, and the last value rounds to the published change.
- It always shows the index's name, the word "Beta", the date of the data, its sources and a link to the page.
- It is under 60 KB, and the main page stays under 300 KB.

**2. On another site.** The code is copied from our page as a visitor would copy it, and pasted into a plain page served from a different address. In every combination of the five periods, light and dark, and widths of 280, 320, 480, 640 and 800 pixels:

- nothing is cut off, overlaps or needs scrolling, and the chart is at least 100 pixels high;
- the headline is the one for the period chosen.

**3. Good manners,** on the same page:

- it asks for nothing but itself, sets no cookie, stores nothing in the browser and logs no error;
- links open outside the frame, so the reader keeps the host's page;
- text has a contrast of at least 4.5 to 1 and the line at least 3 to 1, in light and dark;
- every link, and the chart's values, can be reached with the keyboard.

**4. When things go wrong:**

- with scripts blocked, the name, beta label, a headline that names its own period, the date, the sources and the link still show;
- six days after the last data, it says that there is no new data;
- an unknown option in the address gives the default, not a blank or broken chart.

If any of these fails, fix it and run them all again before publishing. Only Chromium is available for these checks, so passing does not show that the chart looks the same in Safari or Firefox.

**Results, 2026-12-28: pass.** The figures are checked by the tests. The code was copied with the page's own button and shown on a page at another address, in 100 layouts: 75 with a light device, and the 25 that follow the device again with a dark one. The chart was never under 152 pixels high, and the lowest text contrast was 5.7 to 1. With the longest headline the rules can write and the late notice together, which the rules above did not ask for, it still fits at 280 pixels. The address was simulated, because the chart was not live yet. Once it was, the code drew the chart from the real address too.

#### With a site owner's own dates

Craig asked on 2026-12-28 for the chart to take a range of dates as well. These rules were written that day, before the code.

1. **The same answer as the page.** For 300 pairs of dates drawn at random with a fixed seed, and 50 more that end on the latest day, the headline, the sentence below it, the dates used and every point of the line are exactly those the main page gives for the same dates.
2. **Dates it cannot use,** such as one before 2011, one in the future or a pair in the wrong order, and daily figures that fail to load: the chart says so and shows the past month, whose headline names it. It is never blank.
3. **Rules 2 and 3 above hold** for a range of days, of months, of years, and one that runs to the latest day, at the same widths, in light and dark. "Nothing but itself" becomes nothing but our own files.
4. **It stays light.** A chart with a set period loads nothing more than before. One with its own dates loads under 80 KB more, as sent.
5. **Without an end date it keeps updating:** when a day is added to the data, it ends on that day.
6. Every code that works without dates still works, and shows the same.

If any fails, the page does not offer dates for the chart.

**Results, 2026-12-28: pass.** All 350 pairs gave exactly what the page gives, and these run again before each update. In the browser, five ranges in light and dark at five widths showed the page's own words, with the chart never under 152 pixels high. Six kinds of unusable dates, and files that failed to load, each gave the message and the past month. The largest load for own dates is about 70 KB. The 100 layouts without dates passed again. As before, only Chromium was used, on a simulated address.

### Rules for any future "better than the Fed" claim

1. Fix the target, sample, method and pass mark before looking at results.
2. **First check that the test could succeed.** Simulate data in which the new index is the true driver, with effects of a realistic size. If it would pass less than 80% of the time, change the test or do not run it.
3. Do not reuse the five tests in v0.11. They have been looked at, so they cannot fairly judge a new design.
4. Report failures.

### What if trade were counted where value is made?

**Question:** a phone shipped from Vietnam may hold Korean chips and American software. If US trade were counted by the country where each part of the value was added, how would the weights change, and how different would the index have been?

This is a study. It does not change the headline. Craig chose on 2026-12-28 to publish its result as a [note on the page](#layout-top-to-bottom). **These rules were fixed on 2026-12-28, before any value-added figures were downloaded.**

**Measure.** From the OECD's Trade in Value Added data, latest edition, for each country and year:

- value added in that country that ends up in US final demand, by whatever route; plus
- US value added that ends up in that country's final demand.

This is compared with gross trade between the two countries *in the same edition*: US imports from it plus US exports to it. Their ratio is above 1 if the country's true link with the US is larger than direct trade shows, and below 1 if smaller. Both sides leave out energy mining, and the gross side also leaves out refined fuel, to come as near as the data allows to our own exclusion of oil. Gold and military goods cannot be separated.

- **Main version:** our own trade figure for each country, multiplied by that ratio. This keeps our data and exclusions, and changes only where value is counted.
- **Check version:** shares taken straight from the OECD's value-added figures, without ours.
- Members, review dates and rates are the headline's. A country the data lacks keeps a ratio of 1, and is named.
- Each review uses the ratio for its own trade year. Years after the data ends use the last ratio.
- The history uses hindsight, because the figures come out years late.

**Is carrying old ratios forward safe?** Apply the ratios from as many years back as today's are out of date to the last year with data. Compare the weights with those from that year's own ratios. **Mark:** the points of weight misplaced are less than half the points moved by counting value added at all.

**What decides the recommendation.** Gaps are between the main version and the headline, in changes over 250 days, as in the Fed tests.

| Recommend | If |
|---|---|
| A comparison line on the page | The average gap is at least 0.5 points or the largest at least 2.0; and the check version differs from the main version by less than half the average gap; and the carry-forward mark is met; and ratios exist for at least 95% of the index by weight |
| A one-off note | Not a line, but at least 5 points of weight move in total, or one currency moves by at least 2 |
| Leave it out | Neither |

The headline's own average gap from the Fed is 0.22, so a gap under 0.5 is little more than the difference between two ways of building the same index. Points moved are half the sum of the absolute differences in weight. Neither way of counting is more correct, and no result here can show that one measures the dollar better.

**Result, run on 2026-12-28: a one-off note, not a line.** The data is newer than expected: the OECD's 2026 edition [40] covers 83 economies up to 2024, including every one of ours, so today's ratios are one year old.

| Rule for a line | Result | Met? |
|---|---:|---|
| Average gap at least 0.5, or largest at least 2.0 | 0.28 and 0.93 | **No** |
| Check version differs from the main one by less than half the average gap (0.14) | 0.16 | **No** |
| Ratios one year old misplace less than half the points moved (2.8) | 0.5 | Yes |
| Ratios for at least 95% of the index | 100% | Yes |

The mark for a note is met: 5.5 points of weight move at the September 2026 review, and Mexico moves by 2.5.

| Currency | Headline | Counted where value is made | Difference |
|---|---:|---:|---:|
| Mexican peso | 14.7% | 12.2% | −2.5 |
| Vietnamese dong | 3.4% | 2.4% | −1.0 |
| Canadian dollar | 11.8% | 10.9% | −0.9 |
| Singapore dollar | 2.2% | 1.5% | −0.7 |
| Japanese yen | 5.0% | 5.7% | +0.7 |
| Chinese yuan | 7.8% | 9.4% | +1.5 |

- **The weights change; the index hardly does.** Since January 2011 the dollar is up 40.3% on this version and 39.1% on the headline. Over one year it is 5.2% against 5.4%, and over five years 10.3% against 9.3%. The two lines were never more than 1.3% apart.
- **The shift for Mexico is old and steady,** between 2.3 and 3.2 points at every review. China's gap has grown, from 0.1 points in 2010 to about 2 points in the 2021 to 2025 reviews.
- **The check version is less certain than it looks.** The OECD's own gross trade shares differ from ours by 8.5 points before any value is moved. Part of that is the year (2024 against 2025), and part is how the OECD makes countries' figures agree. That may explain much of the check's extra difference.
- **It does not follow the Fed more closely.** It passes the five tests, but its average 250-day difference is 0.42 against the headline's 0.22. That is expected, because the Fed counts gross trade.
- **Limits.** Gold and military goods stay in the ratios. The figures are the OECD's estimates from national accounts, not direct counts.
- The guide to the OECD's measures could not be opened. That the activity codes mean the industry adding the value was inferred from the figures themselves.

Run `python3 research/value_added.py compare` to repeat these figures.

## Lessons from the first design

Full results are in [v0.11](archive/index-spec-v0.11.md#economic-index-result) and in `economic.csv` and `market.csv` in `data/validation/`.

The code is no longer in the project. [first-design.tar.gz](archive/first-design.tar.gz) holds it, with its tests, the simulations and the inputs it used. To rerun it, unpack it in an empty folder, copy in `data/ecb/` and `data/taiwan/`, and run `python3 -m dollarindex validate`, which downloads the rest. On 2026-12-28 this reproduced both result files exactly. Later runs will differ slightly as the sources revise their data.

| Old index | Result | What it means |
|---|---|---|
| Economic | Tied with the Fed on import prices and exports | Almost nothing. The test could not have shown an improvement |
| Market | 2.6% to 3.3% worse than the Fed on stress, volatility and credit spreads | A real failure. A truly better index would have come out slightly ahead |

**The pass mark was out of reach.** In simulations where our index was the true driver, with effects as strong as those measured, it passed as "better" this often:

| Test | Effects as measured | Three times as strong |
|---|---:|---:|
| Import prices | 0% | 2% |
| Exports | 3% | 11% |
| Financial stress | 2% | 33% |
| Volatility | 0% | 79% |
| Credit spreads | 0% | 32% |

These use 300 simulated runs for each monthly or quarterly test, and 80 for each weekly one. The indices are too alike for ordinary data to separate them: one common dollar trend explains 47% of the weekly movement in 20 currencies, and has a correlation of about 0.97 with both the Fed's weights and the Economic Index.

## Data sources

| Input | Source | Refreshed | How |
|---|---|---|---|
| Exchange rates for most currencies, from May 2017 | Bank of Canada [39] | Every Canadian working day | Automatic |
| Exchange rates before then, for currencies the Bank lacks, and on its holidays | ECB [25] | Every working day | Automatic |
| Taiwan dollar, when the Bank of Canada has no rate | Central bank of Taiwan, daily file from January 2008 [33] | Every working day | Automatic |
| Vietnamese dong | Norges Bank, daily from 4 January 2021 [37] | Every working day | Automatic |
| VIX, for the groups only | Cboe, via FRED [32] | Once a year | By hand; not republished |
| Goods trade | Census Bureau, by end use and country [27] | Once a year | Started by hand, reviewed |
| Services trade | BEA Table 2.2 [28] | Once a year | Started by hand, reviewed |
| Holdings and bank positions, for the comparison | Treasury [3, 4, 8, 10, 22]; equity by nationality [29] | Once a year | Started by hand, reviewed |
| Exchange-rate regimes, for the groups | IMF annual reports [6, 30] | Once a year | Entered by hand |
| The Fed's broad, advanced and emerging indexes, for comparison and tests | Federal Reserve, via FRED [32] | Weekly | Automatic |

**Limits to know about**

- **Taiwan's file** was downloaded and read on 2026-12-28; its latest date was 2026-12-24. The dataset page says it is updated yearly, but the file held the previous working day's rate. If the site cannot be reached, the last rate is carried forward with a warning. A notice on the page after five working days is still to be built.
- **Vietnam's IMF status** was read for 2022 (crawl-like) and 2023 (stabilised). For 2019 to 2021 it is inferred to be managed. A summary of the 2018 report calls it stabilised, and the US Treasury said in 2020 that the dong had been "tightly managed" since 2016. A currency the report does not cover goes in the same group, so only a floating status would change the result.
- **IMF reports are old.** The latest confirmed describes April 2023, so the 2025 and 2026 groups both rest on it. Groups can therefore rest on out-of-date classifications.
- **Four IMF editions** (2010, 2011, 2015 and 2021) could not be read in full, so some entries are inferred from the editions either side, or from the 2012 edition's list of changes since January 2011. The rupiah's status in 2010 is not known, so it counts as unclassified in the 2010 and 2011 reviews. The `basis` column in `data/inputs/regimes.csv` marks all of these.
- **Goods data** holds ten years per workbook. Earlier years come from Internet Archive copies.
- **Treasury's data file for the end of 2025** was missing on 2026-12-28. It is first needed for the September 2027 review.

**Terms of use.** The ECB allows free reuse if it is cited and the statistics are not modified [26]. Its policy does not mention derived data; we decided to credit the source and go ahead. The Bank of Canada allows free use and distribution if it is credited and any changes are stated [39]. We state that we convert its rates to US dollars. Taiwan's file is listed under its Open Government Data License, version 1.0 [33]; its licence, read on 2026-12-28, requires the provider and the licence to be named. Norges Bank's rates are listed under the Norwegian Licence for Open Government Data 2.0, which allows reuse with credit [37]. Fed material is generally in the public domain [17]. The [guide](data-guide.md#reusing-the-data) passes these conditions on to people who reuse our files, and gives the terms for our own work.

## Publishing

### Where and how

The page is a static site on GitHub Pages, built from the public `DollarIndex` repository [23]. There is no server, database, login, cookie or analytics. The visitor's browser remembers which notices were dismissed; nothing is sent anywhere. The address is `https://opendollarindex.com/`, set as the custom domain in the repository's Pages settings. The old one, `craigbennett1981.github.io/DollarIndex`, redirects to it.

Everything in the repository is public once pushed, including this spec. API keys go in GitHub Actions secrets, never in files.

1. A scheduled GitHub Actions workflow fetches new source data.
2. The calculator produces all series. **For the set periods the browser does no index calculations;** it only draws published numbers. For [a visitor's own dates](#a-visitors-own-dates) it works the figures out from the published files.
3. The publishing checks run.
4. If they pass and something changed, the workflow saves the results to the repository and deploys. If they fail, it does not deploy, so the last good page stays up.

### Daily update

The page updates every ECB working day on which the Bank of Canada is open, automatically and at no cost. The Bank publishes by 16:30 in New York, usually 22:30 in Berlin, hours after the ECB [25, 39]. At weekends and on ECB closing days the page keeps the previous value. After a Canadian holiday, the next update adds both days.

Weights and groups are never changed by the daily job. They change once a year, through a pull request that a person approves.

**Timing.** The job runs three times each weekday, at 16:47, 17:47 and 19:47 New York time, usually 22:47, 23:47 and 01:47 in Berlin. The later runs are retries, because GitHub can delay or drop scheduled runs, especially at the start of an hour [24]. A run that finds nothing new stops without publishing. `fetch` also gets the Fed's index, which appears about once a week. A missing or damaged Fed file only prints a warning, because the index is a comparison and not an input.

**If something goes wrong:**

- A failed run leaves the last good page up and opens a GitHub issue.
- If the latest data is more than five days old **(proposed)**, the page shows a notice. The browser checks this, so it works even if the job has stopped. Five days allows for the Easter closure.
- GitHub disables scheduled workflows in public repositories after 60 days without activity [24]. The job saves new data to the repository each working day, which should count, but GitHub's page does not say so. The notice above is the backstop.

**The workflow** is [`.github/workflows/update-page.yml`](../.github/workflows/update-page.yml). It needs only Python's standard library, so there is nothing to install.

**It saves and publishes nothing until the repository variable `LIVE` is `true`.** Until then, scheduled runs are skipped. A run started by hand, or by a change to the workflow file, is a trial: it fetches, builds and checks, fails if the ECB, the Bank of Canada, Taiwan, Norway or the Fed's index did not answer, and attaches the page to the run. After launch, a run started by hand on `main` publishes even without new data. Before setting `LIVE`, turn on GitHub Pages with GitHub Actions as its source.

If a deployment fails after the data is saved, the retry finds nothing new, so rerun it by hand with "Run workflow". The issue is the prompt to do so.

### Published files

`build` writes these to `site/data/`, and then makes the page from them.

| File | Contents |
|---|---|
| `summary.json` | Latest values, changes, breadth, how many earlier moves were smaller, group changes, advanced and emerging changes, missing currencies, data date, name, status and version |
| `series.csv` | Daily values of the headline, groups, advanced and emerging parts, financial comparison, and the Fed's broad, advanced and emerging indexes rebased to 100 on the same day |
| `contributions.json` | Contributions for each period, for the headline and the financial comparison |
| `weights.csv` | Weights in force, by series, currency and effective date, with each headline currency's group and the US trade behind its weight, in millions of dollars |
| `currencies.csv` | The dollar's daily level against each currency that has ever been in the index, 100 on 31 January 2011, or on the first day we have a rate (4 January 2021 for the dong) |
| `open-dollar-index.pine` | The [TradingView indicator](#tradingview-indicator) |
| `tracking.csv` | Results of the Fed tracking tests, for the headline and its advanced and emerging parts |
| `sooner.csv` | Results of the [test of getting there sooner](#does-it-get-there-sooner) on past data |
| `revisions.csv` | For each series or currency revised: the date found, the days affected, the largest change with its old and new values, and the reason |

The [guide to the data files](data-guide.md) explains each one to people who want to use them. A test checks that it names every file and column, so update it with them.

These files are also the public downloads, so the page and the downloads cannot disagree. Keep column names stable; add columns, never rename them. `status` is "beta" and `version` is the version of this spec.

**Revisions.** One corrected rate can move every later day, so `revisions.csv` has one line per series, not one per day; the full history is in git. If published values would change, `build` stops unless the ECB or the central bank of Canada, Taiwan or Norway revised a rate, or published one late, that day, or a person gives the reason: `python3 -m dollarindex build "the reason"`. Changes of 0.0001 are rounding and do not count. Nor do the Fed's own revisions to its index.

### TradingView indicator

TradingView cannot read our files. Its own route for outside data, Pine Seeds, has stopped taking new repositories [43]. So `build` writes a script in TradingView's language, Pine, that holds our weights and applies them to TradingView's exchange rates.

- **Rates:** the `FX_IDC` feed, supplied by ICE, for all 25 currencies that have been in the index. That is 25 requests; the limit is 40 on most plans [44].
- **Start:** the first day on the chart that is 31 January 2011 or the last day before a September review, at our published value for that day. After that it runs on TradingView's rates alone and is not pulled back to ours, so any drift shows.
- **Daily charts only.** It stops with a message on any other. On charts other than currencies it warns that values can run a day late, because stock markets close before the currency day ends.
- **Nothing is hidden.** A currency without a rate counts as unchanged and is named on the chart. So is a script whose weights are out of date, from October of the next year.
- **On TradingView, a public script may not link to or mention another website** [45], so the script holds no address. A public script can be edited or deleted for only 15 minutes, so publish it privately first [46]. Update it after each September review.
- It is checked by [these rules](#does-the-tradingview-indicator-work-out-the-same-index).

### Chart for other websites

`build` writes `site/embed.html`, a small chart that other sites can show in a frame. The page gives the code to paste, under "Put this chart on your website".

- **It is drawn from the same figures and words as the page,** and updates with it. It shows our line only; the Fed's is left to the page, to keep it small.
- **It carries its own labels,** because we don't control the page around it: the name, "Beta", the headline, the date of the data, "Experimental, not official and not for decisions", its sources, and links to their licences in the [data guide](data-guide.md#reusing-the-data) and to the [terms](#terms-of-use-and-disclaimer). After more than five days without data it says so.
- **The site's owner chooses the period and the colours** (light, dark, or the reader's device). They go after the `#` in the address, so every site shares one copy of the file. Anything unknown gives a month and light.
- **Or their own dates** (Craig, 2026-12-28), with `from` and `to` as in the [page's own addresses](#a-visitors-own-dates), and the same rules and words. Without `to` it runs to the latest day and keeps updating, which is what the form offers first; with it, the range is fixed. If both dates and a period are given, the dates win. Dates it cannot use are explained on the chart, which then shows the past month.
- **Its own dates need little data.** The page reads about 470 KB for this, too much for a small chart. So `build` also writes `site/embed/`: `days.json` has the index and its weights, and a file for each year has the currencies' levels. The chart reads the first, and one or two years: under 80 KB as sent. These files are for the chart only and may change shape; the [published files](#published-files) are the ones to build on. The rules both share are in `dollarindex/date-rules.js`.
- **Its address and options must keep working.** Other sites will hold them for years. Add options; never rename or remove them, and keep it readable at 460 pixels high.
- **It sets no cookie and stores nothing.** Readers' browsers do ask GitHub, our host, for the file, and the page tells site owners so.
- **Its links are marked `nofollow`.** Google counts some links in widgets spread across sites as spam [47]. The chart is there to be useful and to bring readers, not to raise our search ranking. The chart's own file asks not to be listed in search results.
- It is checked by [these rules](#does-the-small-chart-work-on-other-peoples-sites).

### Terms of use and disclaimer

`build` writes `site/terms.html` from `dollarindex/terms.html` (Craig, 2026-12-28). It has a page of its own, so it can be linked from anywhere the figures are used. The foot of the page, "Data and method", the small chart, the data guide and the README link to it. Its address must keep working.

- **It says how far to rely on the figures:** information only, not advice, not official, not made for contracts or trading; best effort, but possibly late, incomplete or wrong, and open to revision; no responsibility for losses, as far as the law allows.
- **It says what may be copied.** Creative Commons Attribution 4.0 for our figures and the site's text and charts, MIT for the code, and the sources' own terms for their data. It adds no conditions to the two licences, and says that they win where they differ. Requests beyond them, such as keeping "beta" with the figures, are worded as requests.
- **It describes what the site really does** with visitors' data. If the site ever gains analytics, cookies, forms or another host, change it first.
- **It names no person, address or governing law** until Craig decides on them.
- **Its date is set by hand,** as `TERMS_CHANGED` in `dollarindex/page.py`. Change it with the wording. Old versions stay in git.
- It was not written or checked by a lawyer.

### Publishing checks

Do not deploy unless:

1. All acceptance tests pass.
2. No published value has changed without an entry in `revisions.csv`.
3. The latest data date has not gone backwards.
4. Any daily currency move over 10% has been confirmed against a second source and recorded in `data/reviewed-moves.csv`. Seven have been since 2011: the Swiss franc on 15 January 2015, the Turkish lira on 10 and 13 August 2018 and 23 November, 21 December and 23 December 2021, and the Brazilian real on 26 October 2026.
5. Every required file is present and matches its expected format.

### What may be published, and when

- **The headline may go live, labelled beta, once it passes the [Fed tracking tests](#does-it-track-the-fed) and all acceptance tests.** This replaces the old rule that an index had to beat the Fed's. It is a lower bar for a smaller claim, and the page must not say or imply that the index is better than the Fed's.
- **The beta label comes off** by a recorded decision, after the freshness test passes and the page has run for six months without an unexplained error **(proposed)**. Never because time alone has gone by.
- Until launch, a deployed test page must use sample data and say so prominently.
- **Raw source data is not republished by default.** Publish our results, and add raw rates only where the source's terms allow it.
- **Do not publish DXY values,** official or recreated by us. ICE's rules say its index content may not be reproduced or distributed without written permission [42]. Our own test results may name the DXY, because they are error figures, not index values.
- **Credit every source.** For the ECB use: "Source: ECB statistics. Dollar rates and indices are our own calculations." The ECB describes its rates as for information only and discourages using them for transactions [25]; repeat that on the page.
- GitHub does not allow Pages to be used mainly for commercial transactions or as a commercial service [23], so a paid version would need another host.
- State plainly that the page is informational, experimental, not investment advice and not affiliated with any source.

## Page design

The page is `site/index.html`, one file of about 240 KB. `python3 -m dollarindex build` makes it from the [published files](#published-files) and the layout in `dollarindex/page.html`. `dollarindex/page.py` works out every figure and sentence, so they can be tested, and the browser only draws them. The exception is [a visitor's own dates](#a-visitors-own-dates), worked out by `dollarindex/dates.js`. The test results, missing currencies and weights also come from those files.

One sentence is still typed in by hand: that the safe-haven pattern has been weaker since 2019. Recheck it at each September review with `research/group_record.py`.

A visitor should learn three things in ten seconds: whether the dollar is up or down, by how much, and whether the move is broad.

### Layout, top to bottom

| Section | Question it answers | Content |
|---|---|---|
| Name | What is this? | The index's name, and one line: the US dollar against 24 currencies, weighted by trade |
| Beta notice | How far can I trust this? | See [Beta label](#beta-label) |
| Headline | What happened? | A sentence written from the data, how broad and how large the move is, the data date, the index level, and changes over a month, a week and a year. The daily change comes last and smaller |
| Controls | | Period: 1W, 1M, 1Y, 5Y, All. **1M is the default.** Periods follow the calendar and start from the last rate on or before that date. The controls stay in view and drive every section below. "Pick dates" opens a form for [a visitor's own dates](#a-visitors-own-dates) |
| Main chart | How did it get here? | The Open Dollar Index and the Fed's index, as change since the start of the period, with the [big moments](#big-moments-on-the-chart) marked |
| What moved it | Which currencies? | Contributions as bars: the eight largest, the rest combined, and a total that matches the chart |
| Breadth | Was it widespread? | One large percentage and a two-part bar |
| One currency | What about the euro, or the peso? | See [One currency](#one-currency) |
| Advanced or emerging | Is it the euro and yen, or the peso and yuan? | The dollar's change against each part, what each added to the index, the currencies in each, and the same figures beside the Fed's two indexes up to their latest date. It says that the list is the Fed's and that the IMF's differs. `build` stops if a [test of the split](#does-the-split-into-advanced-and-emerging-economies-match-the-feds) fails |
| Kind of move | Is this nerves, or everything? | The dollar's change against each group, with the currencies named. If the period began before the last September review, the lists are marked "Now", because the figures use each group as it was at the time |
| Comparison | Does the choice of index matter? | Changes in our index, the Fed's and the financial comparison, for the same dates |
| Weights | What is in it? | US trade in dollars behind each weight, every currency's weight, group and financial weight, a total, plus the missing currencies. The five largest and the rest combined show first; a button shows them all |
| Folded: trust | Can I trust it? | The tracking test results, and the limits |
| Folded: beside the DXY | Why doesn't this match the DXY? | What the DXY holds against ours, in words and a table, with our own changes over a year against advanced and emerging economies as the example. It shows no DXY values, official or recreated, and links to a chart elsewhere (Craig, 2026-12-28). It says neither index is wrong |
| Folded: before the Fed | Do we get there sooner? | How close our figure came to the Fed's for the same day, against assuming no change; the worst miss; that this is past data and the check since launch is still running; that the index tested used ECB rates and did not include Vietnam; and that the check since launch uses the new rates. The scaled DXY is only in the linked results. Update this section when the check since launch ends, whatever its result |
| Folded: where value is made | Would counting trade differently change the answer? | A one-off note on the [study](#what-if-trade-were-counted-where-value-is-made): the largest changes in weight, and the dollar's change both ways. Its figures are dated and fixed, so they are not updated each day |
| Data and method | How is it made? | Links to the method, test results, code, data files, their guide and revisions |
| Folded: chart for other websites | Can I use this on my site? | A choice of period or own dates, and colours, the code to copy, and the chart as it will look. See [Chart for other websites](#chart-for-other-websites) |
| Folded: sources | Where do the figures come from? | One table: what each source is used for, a link to it, and the dates it covers |
| Foot of the page | What are the terms? | One line of disclaimer, and a link to the [terms of use](#terms-of-use-and-disclaimer) |

**The daily figures come first, and studies and method notes are folded (Craig, 2026-12-28).** Each folded part shows its question and a one-line answer, and opens on the same page. They are folded rather than moved to a second page so that links already shared, such as `#dxy`, `#value` and `#sooner`, keep working: a link to a folded part opens it. Folded text needs no JavaScript to open. New studies go here, not among the daily figures. The one-line answers follow the same rules on claims as the rest of the page.

**Every section that shows figures names its sources** and links to the Sources table, whose dates come from the published files. The IMF link is to one report, so `build` stops if the groups move to a newer one until the link in `dollarindex/page.py` is updated.

**Links open something to read, never a download.** The data files are linked where GitHub shows them as tables or text, and trade sources by their web page, not the file. The exact files used are in `data/inputs/files.csv`.

The Fed's index is published later than ours. Draw it only as far as it goes, and compare changes only up to its last date.

### A visitor's own dates

Craig asked on 2026-12-28 for visitors to be able to pick their own dates. They choose a first and a last day, and the whole page follows: headline, chart, contributions, breadth, one currency, economies, groups and the comparison with the Fed. The level and the changes over a day, week, month and year at the top stay as they are, with their own date above them.

1. **Any two days** from 31 January 2011 to the latest data. If a day has no rates, such as a weekend, use the last one before it, and say so.
2. **The change runs from the first day's value to the last day's,** as for the set periods. Weights are those in force on each day, and breadth uses the weights on the last day.
3. **The same headline rules** apply, with "little changed" at 0.3% for up to a week and 0.5% beyond. If the last day is not the latest one, the wording is in the past tense: "The dollar rose 3.4% from 5 Nov 2024 to 20 Jan 2025".
4. **No sentence on how unusual the move is.** That needs the history of every move of the same length, and visitors tend to pick dates because something happened, so it would mislead.
5. **The address holds both dates,** as in `#from=2024-11-05&to=2025-01-20`, with `&currency=MXN` if one was chosen, so a shared link keeps giving the same dates. A button copies it. An address written without `to` opens at the latest day. Older addresses with `period` work as before.
6. **The Fed's figures** are compared up to its last date within the chosen ones. If it has none yet, the page says so. If it has none for one of the chosen days, such as a US holiday, the comparison uses the last day before it that both have, and the page says that too.
7. If we have no rate for the chosen currency then, or it was not in the index, say so.
8. Over two years, the lines are drawn once a week, plus the marked days.
9. The browser loads `series.csv`, `currencies.csv` and `weights.csv` only when someone picks dates or opens a link with them.
10. No causes, as everywhere else.

The figures are checked by [these rules](#are-the-figures-for-a-visitors-own-dates-right).

### Big moments on the chart

Craig asked on 2026-12-28 for the big moments to be marked on the main chart. **A fixed rule picks the days, so nobody chooses which moves count.** Only the notes are written by hand, in `dollarindex/moments.py`.

- **Rule:** mark each high from which the index then fell by 8% or more, and each low from which it then rose by 8% or more. A high or low is marked only once that has happened, so a mark never has to be taken back unless past rates are revised.
- **The 8% was chosen after looking at the history,** as a readable number of marks. It is a choice about display, not a test result. On data to 24 December 2026, 7% marks nine days, 8% marks eight and 9% marks six.
- **Check against the Fed's index:** the same rule on it gives the same eight turns, seven within a day of ours and July 2023 four days later.

| Marked day | | Change since the one before |
|---|---|---|
| 26 July 2011 | Low | −4.9%, since the start on 31 January 2011 |
| 28 December 2016 | High | +38.9% |
| 1 February 2018 | Low | −11.0% |
| 23 March 2020 | High | +17.9% |
| 1 June 2021 | Low | −12.4% |
| 27 September 2022 | High | +16.9% |
| 14 July 2023 | Low | −8.6% |
| 13 January 2025 | High, and the highest to date | +10.5% |

29 January 2026 is a possible ninth. The index was 7.3% above that low on 24 December 2026. If the rise reaches 8% the mark appears by itself, and its note is already written.

**Rules for the notes:**

1. Say what was happening at the time. Never say or hint that it moved the dollar, and say above the list that the notes do not explain the turn.
2. Every event and source is within 31 days of the marked day, before or after.
3. Sources are official bodies (a central bank, finance ministry, statistics office or the IMF), linked beside the note with their dates. Every figure in the note is on the linked page.
4. Which event to mention is still a judgement. Other things were happening too.

A day with no note yet is marked with its date and size only, and `build` prints a warning. The marks are numbered on the chart, with the notes in a list below it. The list starts folded (Craig, 2026-12-28); the marks on the chart always show. **Pointing to a mark, tapping it or reaching it with the arrow keys shows its note and source names on the chart** (Craig, 2026-12-28), with that day's values in the same box. The links stay in the list, because the box closes when the pointer leaves. The marks show on "5Y" and "All", and on a shorter period only if a marked day falls inside it; otherwise a link opens "All" with the list unfolded. The weekly lines include the marked days, so each is drawn where it was.

### One currency

Craig asked on 2026-12-28 for visitors to be able to explore one currency. A list, or a click on a currency's name under "What moved it" or "What is in it", picks it. The section shows, for the chosen period:

- **The dollar's change against it,** as a sentence and a line beside our index over the same dates. Changes are shown, not exchange rates. Up means a stronger dollar, as everywhere on the page.
- **Why the index moved by a different amount.** Craig asked on 2026-12-30, after seeing the dollar up 1.2% against the Singapore dollar while the index was up 5.6%. One sentence gives the index's change over the same dates and says it averages the dollar's moves against all its currencies. The next says how many of the others the currency did better, or worse, than.
- **What it added to the index,** the same figure as under "What moved it", beside its weight, and its place if it is among the ten largest.
- **Its weight at each September review,** as bars.

Rules:

1. The largest currency shows first. The address records a chosen currency, as in `#period=1Y&currency=MXN`, and opens at this section.
2. Only today's members are listed. The section names any that have left, with the years.
3. If a currency joined during the period, say so, because only moves after it joined count towards the index. If our rate for it starts after the period does, both lines start with that rate, and the sentence says so. Today that is only the dong, since 2011.
4. If the dollar rose against a currency that took from the index, or the reverse, say that its weight changed along the way.
5. "All" is drawn once every four weeks, not weekly, to keep the page small.
6. No causes, as everywhere else. That the index is an average is how it is built, not a cause.
7. "More", "less" and "too" compare the two changes as shown, to one decimal place. If both round to zero, or to the same figure, there is nothing to explain, so the sentence only gives the index's change.
8. "Better" means the dollar rose less, or fell more, against this currency than against another. The count covers the other currencies in the index on the last day that had a rate on the first, and says so if that leaves any out. It gives whichever of better and worse is the larger number, never just "most". A currency that was not in the index then gets no count.
9. The weight shown is the one in force on the last day. It does not always explain the points by itself, because it may have changed along the way, so the sentence says "and", not "so".

The tests read these sentences back and check every number and every "more", "less", "better" and "worse" against the published files, for each currency over each set period and over 40 random pairs of dates. All must be right, and on data to 29 December 2026 they are.

### Search engines and link previews

- **Title:** "Open Dollar Index (beta): daily trade-weighted US dollar index", at most 65 characters. **Description:** what the index is, at most 160 characters. It stays the same from day to day; link previews show the day's headline instead.
- The page names its own address as the main one (`rel="canonical"`), so copies do not compete with it.
- Structured data (schema.org) describes the site and its dataset: name, dates covered, date of the last figures, version and the beta warning. It says nothing the page does not.
- The names OpenDollar and Open USD belong to stablecoins. The page and the structured data say that the index has no connection to any stablecoin or other crypto token.
- The rules on claims apply here too: always beta, never better than the Fed's, never official.
- **Picture:** shared links show `site/share.png`, 1200 by 630 pixels, with the name, the beta label and a line of the index over dated years. It shows no figures, because it does not change each day and apps keep old copies. It is made by hand from `docs/share-picture.html`; redraw it if the name, the beta label or the history changes.
- **Tab icon:** a white dollar sign over a rising blue area on the header's dark blue. It is a symbol, not a figure, and does not follow the index. `site/favicon.svg` is the drawing; `site/favicon.ico` (16, 32 and 48 pixels) and `site/apple-touch-icon.png` (180 pixels, square corners) are made from it by hand, so redraw all three together. The page and the terms link to them. The chart for other websites does not, so it asks for nothing extra there.
- **Sitemap:** `build` writes `sitemap.xml`, with the page's address and the date of the last figures, the terms and the date they last changed, and a `robots.txt` that allows everything and points to it.

### Beta label

While the page is in beta:

- The title has "(beta)" straight after the index's name, and a notice sits above the headline, before any figure. It says the index is experimental, follows the Fed's method closely but is not official, should not be used for decisions, and may have past values changed. It links to the test results.
- A "Beta" tag stays in the controls bar and links back to the notice.
- The notice is in the HTML, so it shows without JavaScript.
- A visitor can dismiss it, and any other notice at the top of the page (Craig, 2026-12-28; this replaces the rule that it could not be dismissed). The browser remembers each dismissed notice by its own words, so a new or changed one still appears. The "Beta" tag stays, and brings the beta notice back.
- `summary.json` carries `"status": "beta"` and the same warning. Link previews and the README say beta too.

### Headline rules

Fixed rules write the headline for the chosen period, so nobody chooses the tone. "Share" is the part of the basket, by weight, that moved the same way as the index.

| Case | Wording |
|---|---|
| Change under 0.5% either way | "The dollar is little changed over the past month" |
| Share 67% or more | "The dollar is up 1.6% over the past month. The move is broad: it rose against 88% of the basket" |
| Share 50% to 67% | "The dollar is up 1.6% over the past month. The move is uneven: it rose against 58% of the basket" |
| Share under 50% | "The dollar is up 1.6% over the past month, driven by a few currencies: it rose against only 41% of the basket" |

**Then one sentence says how large the move is,** from [the share of earlier moves that were smaller](#how-unusual-a-move-is), rounded to the nearest tenth. The words are **(proposed)**:

| Smaller earlier moves | Wording for a month |
|---|---|
| All of them | "It is the biggest monthly move since 2011." |
| 95% or more | "The move is unusually large: bigger than at least 95% of monthly moves since 2011." |
| 9 in 10 | "The move is unusually large: bigger than about 9 in 10 monthly moves since 2011." |
| 7 or 8 in 10 | "The move is larger than usual: bigger than about 7 in 10 monthly moves since 2011." |
| 4 to 6 in 10 | "The move is ordinary in size: bigger than about 5 in 10 monthly moves since 2011." |
| 1 to 3 in 10 | "The move is smaller than usual: bigger than only about 2 in 10 monthly moves since 2011." |
| Under 5% | "The move is unusually small: at least 95% of monthly moves since 2011 were bigger." |

Five years, "All" and a visitor's own dates have no such sentence. A note under the main chart says how the comparison is made, or why there is none.

The last case of the first table matters. In the old Economic Index, 9% of the one-year periods with a clear move went against most of the basket. The thresholds are **(proposed)**, and for one week "little changed" means under 0.3% **(proposed)**. No causes are given, because the data does not show them. The same goes for the notes on the [big moments](#big-moments-on-the-chart). The kind-of-move section reports figures and never says that nerves caused a move.

The key terms in these sentences are in bold: the kind and size of move, and the figures. Link previews carry the same words without it.

### Visual rules

- Blue is always our index, or a weight in it. A single currency's line is in the text colour. The Fed's index is grey and dotted on the chart, and both it and the financial comparison have grey bars, so they read as references.
- Green and orange mean only "added to" and "took from" the index. Neither implies good or bad.
- Colour never carries meaning alone: lines have labels or a key, and bars have signs and figures.
- One vertical axis per chart, never two.
- Light and dark themes follow the visitor's device.

### Behaviour

- The address records the chosen period or dates, so a view can be shared.
- Charts show exact values on hover, touch and arrow keys, and the main chart has a table version.
- The page works at 360 pixels wide without sideways scrolling, except inside tables.
- Meet WCAG 2.2 AA for contrast, focus and keyboard use.
- The headline and latest figures are written into the HTML at build time, so they appear without JavaScript and in link previews.
- No third-party scripts or fonts. Target under 300 KB for the first load **(proposed)**. The page is about 260 KB, or 76 KB as sent, with all five periods included. About half is the lines for single currencies. "5Y" and "All" are drawn from one point a week, plus the marked days. Everything it draws for them is in the one file, so no data can fail to load separately. Only a visitor who picks dates loads more: three data files, about 470 KB as sent.

### States

All are built and tested.

| State | What the visitor sees |
|---|---|
| Normal | The page as above |
| Data late | After more than five days without data, a notice giving the last data date; figures stay visible |
| Daily files fail to load for a visitor's own dates | A message in the form, which can be tried again; the page keeps the period it had |
| Weights overdue | A note that last year's weights are still in use, and why |
| Values revised | No notice (Craig, 2026-12-28; this replaces a 30-day note). The revision record, with reasons, stays linked under "Data and method" |
| Fed index missing | Our figures as usual; the Fed line and comparison are left out, with a note |
| No JavaScript, or it fails | Headline, figures, test results and sources remain, with a message and download links |

## Acceptance tests for the calculator

1. It reproduces the [worked example](#worked-example) and at least one longer case calculated independently by hand.
2. With the Fed's weights and rates it closely matches the Fed's daily changes. The test uses H.10 noon rates for 17 of the 26 currencies, from 4 February 2019. Pass marks: correlation at least 0.98, average absolute daily difference at most 0.05 points, largest 12-month gap at most 1.0 point. **Result, to 18 December 2026:** 0.999, 0.013 and 0.87. Pass. This checks the arithmetic, not the published index, which uses different rates.
3. Weights total 100% for every series.
4. Changing weights while rates are unchanged leaves an index unchanged.
5. Moving rates and then reversing them, under constant weights, returns an index to its starting value.
6. Inverting a quote and its convention together leaves the result unchanged.
7. No review uses data for years after its reference year, and no group uses a regime report or VIX value dated after 31 July of the review year.
8. Every member is in exactly one group or "neither", and the group weights add up to 100% of the headline.
9. The group changes, multiplied by their weights, add up to the headline's log change on every day.
10. Daily contributions add up to the index's log change, including across a change of weights or members.
11. Breadth is 100 when the dollar rises against every member, 0 when it falls against every member, and 50 when nothing moves.
12. Each headline case above is produced by a test, including a move that goes against most of the basket.
13. The debt-by-currency inputs, plus dollar debt and debt in currencies the tables do not identify, equal Treasury's published total within rounding, except in 2010, when Treasury's file leaves out small issuers worth $0.8 billion.
14. Our trade shares, rescaled to the Fed's 26 currencies, closely match the Fed's published weights for the same year. Pass marks: average absolute difference at most 0.10 points, largest at most 0.75. **Result, 2007 to 2024:** 0.014 and 0.11. Pass.
15. The share of earlier moves that were smaller matches a case worked out by hand, counts falls and rises alike, and uses only periods with a full history behind them.
16. Every member is in exactly one of the advanced and emerging parts, and the two changes, multiplied by their weights, add up to the headline's log change on every day.

Test 9 treats "neither" as a group.

## Open decisions

Decided on 2026-12-28:

- One trade-weighted headline index. The Market Index and the gap are dropped, and capital flows become a comparison.
- Judge it on tracking the Fed, freshness and explanation.
- Explain the data files in a guide, and offer a TradingView indicator that applies our weights to TradingView's rates.
- Offer a small chart for other websites, which can take its own dates (Craig, 2026-12-28).
- Publish terms of use and a disclaimer (Craig, 2026-12-28).
- Publish on a public GitHub Pages site, updated daily by a GitHub Action, labelled beta.
- Add Vietnam from the September 2021 review, using Norges Bank's rate.
- Switch to the Bank of Canada's rates from May 2017, after a [study](#would-new-york-rates-match-daily-moves-better).
- Name it the Open Dollar Index. The name changes only what people read: the repository, Python package, data files and series names (`dollar`) keep theirs, so links and the daily update still work. Records from before 2026-12-28 call it the "dollar index".
- Credit each data source. Do not seek the ECB's confirmation before launch.

| # | Decision | Draft position |
|---|---|---|
| 1 | Allow a beta launch after the tracking tests pass, instead of after beating the Fed | Yes; decided at launch, 2026-12-28 |
| 2 | Review date | First weekday of September |
| 3 | Joining and leaving thresholds | 0.5% and 0.4% |
| 4 | Group rule | Ten years of weekly data, *t* of ±2 |
| 5 | Keep a safe-haven group that is usually only the yen | Yes, and name the currency |
| 6 | Headline thresholds | 0.5% (0.3% for a week); 67% and 50% |
| 7 | When the beta label comes off | Six months after launch, if the freshness test passes |
| 8 | Public web address | `opendollarindex.com`; decided by Craig, 2026-12-28 |

## Build order

1. Trade weights on the September review, with Taiwan, and the new membership. **Done.**
2. The Fed tracking tests. **Done; all five pass.**
3. Currency groups, after completing the IMF table. **Done.**
4. The financial comparison on the new members, with Taiwan. **Done.**
5. Remove the Market Index, gap, blends, caps and 36-version range from the code. Keep the old results in `data/validation/`. **Done;** every published figure stayed the same.
6. The page: a redrawn mockup, then the real page against the published file formats. **Done.**
7. The scheduled workflow and publishing checks. **Done; the beta launched on 2026-12-28.**

Each step ends with its tests passing. The first design's simulations are in its [archive](#lessons-from-the-first-design), the groups' record is in `research/group_record.py`, and the checks on capital-flow weights are in `research/flow_choices.py`.

## Later options

| Option | What it would add | Why it waits |
|---|---|---|
| An experimental index weighted by who owes dollars | The best remaining chance of beating the Fed's index. BIS research links a stronger dollar to tighter conditions for those who borrow in it [35] | Needs new data, new targets such as world trade and cross-border lending, and a test that passes rule 2 above |
| An inflation-adjusted version | Removes price differences between countries | Makes little difference so far: from January 2011 to November 2026 the Fed's real index rose 34% and its nominal one 36% |
| Purchasing power of the dollar | Shows inflation, which this index cannot | A separate subject; keep the page focused first |
| The six missing currencies | Fuller coverage | No suitable daily files found yet |

## Sources

Read on 2026-12-28 unless noted. Numbers match v0.11, so some are skipped.

- **[2]** von Beschwitz, Collins and Datta, *Revisions to the Federal Reserve Dollar Indexes*, FEDS Notes, 15 January 2019: <https://www.federalreserve.gov/econres/notes/feds-notes/revisions-to-the-federal-reserve-dollar-indexes-20190115.htm>
- **[3]** US Treasury, US holdings of foreign securities: <https://home.treasury.gov/data/treasury-international-capital-tic-system/tic-forms-instructions/us-claims-on-foreigners-from-holdings-of-foreign-securities>. The residence and nationality versions are listed on [5].
- **[4]** US Treasury, foreign holdings of US securities: <https://home.treasury.gov/data/treasury-international-capital-tic-system/us-liabilities-to-foreigners-from-holdings-of-us-securities>
- **[6]** IMF, *Annual Report on Exchange Arrangements and Exchange Restrictions 2023*, Table 4, as reproduced by the Deutsche Bundesbank: <https://bundesbank.de/resource/blob/810516/72057c178e74a6d406d09d4c780db520/472B63F073F071307366337C94F8C870/vi-weltweise-wechselkursregelungen-und-geldpolitischer-rahmen-data.pdf>. Edition page: <https://www.imf.org/en/publications/annual-report-on-exchange-arrangements-and-exchange-restrictions/issues/2024/12/19/annual-report-on-exchange-arrangements-and-exchange-restrictions-2023-541890>
- **[8]** US Treasury, banking liabilities to foreign residents: <https://home.treasury.gov/data/treasury-international-capital-tic-system-home-page/tic-forms-instructions/us-financial-firms-liabilities-to-foreign-residents>. Data file: <https://treasury.gov/resource-center/data-chart-center/tic/Documents/lb_globl.txt>
- **[10]** US Treasury, banking claims on foreign residents: <https://home.treasury.gov/data/treasury-international-capital-tic-system/help-files/us-financial-firms-claims-on-foreign-residents/>. Data file: <https://treasury.gov/resource-center/data-chart-center/tic/Documents/cb_globl.txt>
- **[13]** Federal Reserve, H.10 daily rates: <https://www.federalreserve.gov/releases/h10/current/default.htm>
- **[17]** Reuse terms. BIS: <https://data.bis.org/help/legal>. Federal Reserve: <https://www.federalreserve.gov/disclaimer.htm>
- **[22]** US Treasury, Federal Reserve Bank of New York and Federal Reserve Board, *U.S. Portfolio Holdings of Foreign Securities as of December 31, 2024*, Exhibit 12 and Tables A14 and A15: <https://ticdata.treasury.gov/resource-center/data-chart-center/tic/Documents/shca2024_report.pdf>. Tables as data: <https://ticdata.treasury.gov/resource-center/data-chart-center/tic/Documents/shca2024_appendix.zip>. A year-end 2025 report was published on 30 October 2026 and has not been read.
- **[23]** GitHub, Pages limits and custom workflows: <https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits>, <https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages>. Limits include 1 GB per site and a soft 100 GB of traffic a month. Standard Actions runners are free for public repositories: <https://docs.github.com/en/billing/concepts/product-billing/github-actions>
- **[24]** GitHub, scheduled workflows: <https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows>
- **[25]** European Central Bank, euro foreign exchange reference rates: <https://www.ecb.europa.eu/stats/policy_and_exchange_rates/euro_reference_exchange_rates/html/index.en.html>. Daily file: <https://www.ecb.europa.eu/stats/eurofxref/eurofxref-daily.xml>. History from 1999: <https://www.ecb.europa.eu/stats/eurofxref/eurofxref-hist.zip>. Both files were downloaded and checked on 2026-12-28; the latest date was 2026-12-24.
- **[26]** European Central Bank, policy on free reuse of statistics: <https://www.ecb.europa.eu/stats/ecb_statistics/governance_and_quality_framework/html/usage_policy.en.html>
- **[27]** US Census Bureau, goods trade by end-use category and country: <https://www.census.gov/foreign-trade/statistics/product/enduse/imports/enduse_imports.xlsx>, <https://www.census.gov/foreign-trade/statistics/product/enduse/exports/enduse_exports.xlsx>. Archived copies are listed in `data/inputs/files.csv`.
- **[28]** Bureau of Economic Analysis, Table 2.2, services trade by country: <https://apps.bea.gov/international/bp_web/tables/CSVNEW/IntlServ_T2.2_TotalServ.csv>. The file read is marked as released on 7 July 2026
- **[29]** Bertaut, Bressler and Curcuru, *Globalization and the Geography of Capital Flows*, FEDS Notes, 6 September 2019, with data updated since: <https://www.federalreserve.gov/econres/notes/feds-notes/globalization-and-the-geography-of-capital-flows-20190906.html>. These are the authors' estimates.
- **[30]** IMF, *Annual Report on Exchange Arrangements and Exchange Restrictions*, overviews: 2012 to 2014 and 2016 to 2019 editions (some read from Internet Archive copies); 2020 edition: <https://www.elibrary.imf.org/supplemental/book/9781513556567/9781513556567.xml/AEIEA2020001-S001.pdf>. The 2022 and 2023 tables were read as reprinted by the Bundesbank: <https://www.bundesbank.de/resource/blob/929662/9827fe95ff5db9f9271b0d193b58eb1e/mL/2024-04-15-11-19-48-wechselkursstatistik-data.pdf>. Swiss franc, 2010: <https://www.imf.org/external/pubs/ft/scr/2010/cr10140.pdf>. Swiss franc, 2020 to 2022: search summaries of the IMF's 2021 and 2024 country reports, not read directly
- **[32]** Federal Reserve Bank of St. Louis, FRED series `KCFSI`, `VIXCLS` (Cboe), `BAA10Y`, `DTWEXBGS`, `DTWEXAFEGS`, `DTWEXEMEGS`, `IREXFUELS`, `EXPGSC1` and `PNFUELINDEXM`: <https://fred.stlouisfed.org/>
- **[33]** Central Bank of the Republic of China (Taiwan), closing rate of the New Taiwan dollar against the US dollar in the interbank market, from Taipei Forex Inc. Dataset page and licence: <https://data.gov.tw/en/datasets/7232>. Daily file: <https://cpx.cbc.gov.tw/api/OpenData/FTDOpenData_Day>
- **[34]** US Census Bureau and BEA, *U.S. International Trade in Goods and Services, Annual Revision*, June 2026: <https://bea.gov/news/2026/us-international-trade-goods-and-services-annual-revision>. The date is from a search summary
- **[35]** BIS, *Does the financial channel of exchange rates offset the trade channel?*, Quarterly Review, December 2016: <https://www.bis.org/publ/qtrpdf/r_qt1612i.htm>. Read as a search summary only
- **[36]** Federal Reserve, H.10 release dates and past releases: <https://www.federalreserve.gov/releases/h10/default.htm>
- **[37]** Norges Bank, exchange rates: <https://www.norges-bank.no/en/topics/statistics/exchange_rates/?id=VND>. Dong quoted from 4 January 2021: <https://norges-bank.no/en/topics/Statistics/open-data/News-about-api/2021/vietnamese-dong>. Licence: <https://data.norge.no/en/datasets/273857c0-f11a-3a03-9f5a-c0a752997f79>. The address of the data is in `dollarindex/norway.py`; the latest date on 2026-12-28 was 2026-12-23
- **[38]** National Bank of Poland, table B, weekly: <https://api.nbp.pl/en.html>. Used once, to check [37]
- **[39]** Bank of Canada, daily exchange rates, method and currency list: <https://www.bankofcanada.ca/rates/exchange/background-information-on-foreign-exchange-rates/>; terms of use: <https://www.bankofcanada.ca/terms/>. Data: <https://www.bankofcanada.ca/valet/docs>
- **[40]** OECD, *Trade in Value Added*, 2026 edition, principal indicators (levels), dataflow `DSD_TIVA_MAINLV@DF_MAINLV` version 1.2: <https://www.oecd.org/en/tiva.html>. Reuse is free, commercial use included, with credit in the OECD's format, and anyone reusing work made from it must be asked to do the same: <https://www.oecd.org/en/about/terms-conditions.html>, read on 2026-12-28
- **[41]** IMF, *World Economic Outlook* database appendix, October 2026, "Classification of Economies": <https://data.imf.org/-/media/iData/External-Storage/Documents/C4182C5C54794FC48892DE8F6C74FF82/en/October-2026-WEO-Database-Appendix.pdf>. Read as extracted text on 2026-12-28
- **[42]** ICE Data Indices, *ICE FX Indexes Methodology*, version 3.1, valid from 2 April 2021: <https://www.ice.com/publicdocs/data/ICE_FX_Indexes_Methodology.pdf>. The DXY's weights are in section 5.1 and the limits on copying in section 7. Read through a summary with short quotes, from a stored copy; a newer version may exist
- **[43]** TradingView, Pine Seeds, "The creation of new repositories has been suspended": <https://github.com/tradingview-pine-seeds/docs>, read on 2026-12-28 from a copy of 2026-12-20
- **[44]** TradingView, Pine Script limits: <https://www.tradingview.com/pine-script-docs/writing/limitations/>
- **[45]** TradingView, script publishing rules: <https://www.tradingview.com/support/solutions/43000590599-script-publishing-rules/>
- **[46]** TradingView, publishing scripts: <https://www.tradingview.com/pine-script-docs/writing/publishing/>
- **[47]** Google, spam policies for web search, link spam: <https://developers.google.com/search/docs/essentials/spam-policies>
