# Do English footballers cost more?

**Crowd valuations vs real transfer fees in the Premier League, 2016/17–2025/26**

Aldiyar Lesbek · November 2026 · [Code and data notes](../README.md)

---

## Summary

English footballers are widely believed to cost more than comparable foreign players: the "English tax".
This study tests that belief in two ways.

- **Part A, crowd valuations.** Transfermarkt market values for 2,948 player-seasons of Premier League
  players aged 30 or under.
- **Part B, real transfer fees.** 1,009 paid transfers into Premier League clubs, comparing each fee with
  the player's Transfermarkt value at the time.

Findings:

- **Valuations: there is no premium. English players are valued about 8% *lower*** than comparable
  non-English players (95% confidence interval: −13% to −3%). The discount holds in every robustness
  check, ranging from −6% to −14%.
- **The discount is almost entirely accounted for by international caps.** English players have far fewer
  caps (median 11 vs 36), likely because the England squad is so hard to get into.
- **Transfer fees: no English premium either.** Relative to their valuation, English players sell for
  about the same as comparable non-English players (−1.0%, 95% CI −12% to +11%). The apparent raw premium
  comes from **where** English players are bought from: deals between two Premier League clubs cost about
  **19% more** relative to valuation, whoever the player is.

---

## 1. Question and motivation

Clubs, pundits and agents often speak of an "English tax": English players seem to command higher
transfer fees, partly because Premier League rules require a quota of homegrown players. Two measures of
"what a player costs" can test this:

1. **Market valuations** exist for almost every player in every season, so they allow a large, careful
   comparison of similar players.
2. **Transfer fees** are what clubs actually pay, but they are only observed when a player moves.

> Holding performance and circumstances fixed, is an English player valued, or paid for, differently from a non-English one?

## 2. Data

| Source | What it provides |
|---|---|
| [Transfermarkt datasets](https://github.com/dcaribou/transfermarkt-datasets) (dcaribou, CC0) | 656,301 market valuations; 175,165 transfers with fees and the valuation at the time of transfer; player details (nationality, birth date, position); clubs; matches |
| [FPL Historical Dataset](https://github.com/vaastav/Fantasy-Premier-League) (V. Anand) | Per-match Premier League statistics, including **BPS**, the Premier League's own Opta-based match score |

**Why FPL's BPS as the performance measure.** I first wanted SofaScore ratings, but SofaScore's terms
forbid scraping and copying its database, and FBref lost its advanced Opta statistics in January 2026. BPS
(Bonus Points System) scores every player in every match from Opta event data, and it **credits defensive
work** (tackles, interceptions, clearances, saves). This matters because goals and assists alone undervalue
defenders. BPS is a points tally, not a 1–10 rating: the median appearance scores 11 points, and 80% of appearances
score between 2 and 27.

**Linking the two datasets.** FPL and Transfermarkt use different player IDs. I matched them using
**name similarity plus agreement of minutes played in the same matches**. Two different people almost
never log identical minutes across a season. The matching covers **99.99% of all FPL minutes**, with no
player linked twice.

> **A data pitfall worth noting.** Transfermarkt tags each valuation with a league code, but the code is
> fixed per club, not per season. Clubs keep the Premier League code even in their Championship years.
> Using it naively would have mislabelled **30% of "Premier League" valuations**. Throughout this study,
> a club counts as a Premier League club in a season only if it **played Premier League matches that season**.

---

## Part A — Crowd valuations

### A1. Sample

The unit of observation is a **player-season**. The outcome is the **average of that season's
valuations** (most player-seasons have 2–3).

| Step | Rule | Remaining |
|---|---|---|
| 1 | Valuations recorded at a club that played Premier League games that season | 19,807 valuations |
| 2 | Seasons 2016/17–2025/26 (FPL coverage) | 16,047 |
| 3 | Player aged **30 or under** at the valuation date | 12,337 |
| 4 | Average per player-season | 5,276 player-seasons |
| 5 | At least **500 Premier League minutes** that season (same threshold for every player) | **2,948 player-seasons, 1,110 players** |

"English" means English citizenship as recorded by Transfermarkt. 29.6% of the final sample is English.

### A2. Method

I estimate a regression by ordinary least squares (OLS):

> log(value) = *b* × English + age + age² + performance + position + club + season + error

- **log(value).** Market values are heavily skewed. Logs make the distribution roughly symmetric and let
  *b* be read as a percentage: the premium is 100 × (e^*b* − 1)%.
- **Performance.** BPS per match, minutes played, goals + assists per 90 minutes, clean sheets per 90.
- **Position, club and season fixed effects.** Separate baselines for each position, club and season. The
  comparison is therefore between English and non-English players **in the same position, at the same
  club, in the same season**.
- **Standard errors clustered by player.** The same player appears in several seasons, so his
  observations are not independent.

### A3. Results

Controls are added one block at a time. The change in *b* shows what each block absorbs.

| | (1) Raw | (2) + Age | (3) + Performance | (4) + Position, season | (5) + Club (**main**) |
|---|---|---|---|---|---|
| **English** | −0.129* | −0.124* | −0.174*** | −0.137*** | **−0.085***** |
| | (0.066) | (0.064) | (0.044) | (0.039) | (0.030) |
| **English effect** | −12.1% | −11.7% | −16.0% | −12.8% | **−8.2%** |
| R² | 0.004 | 0.040 | 0.346 | 0.497 | 0.704 |

N = 2,948 in all columns. Standard errors in brackets. \* p < 0.10, \*\* p < 0.05, \*\*\* p < 0.01.

How to read the columns:

- **(1) to (2).** English players are slightly younger, but age explains almost none of the gap.
- **(2) to (3).** The gap *widens*. English players perform slightly **better** (BPS 13.1 vs 12.6 per
  match), so given their performance they "should" be worth more.
- **(4) to (5).** Club fixed effects shrink the gap. English players are more common at lower-value
  clubs (about 13% of Wolves' player-seasons vs 44% of Sheffield United's), and comparing within clubs
  removes that.

The controls behave as expected. Value rises with age, peaks in the mid-twenties, then declines. Each
extra BPS point per match is worth about 2.6%, and each extra 1,000 minutes about 38%. The full model
explains 70% of the variation.

### A4. Robustness

![English premium across specifications](../figures/04_english_premium_robustness.png)

The discount holds in every alternative: stricter and looser minutes thresholds, finer positions (e.g.
centre-back vs full-back), BPS per 90 instead of per match, the season's last valuation instead of the
average, and birthplace instead of citizenship. It is also **the same for young players (≤ 23: −7.8%)
as for older ones (24–30: −8.3%)**.

### A5. What explains the discount? International caps

England's player pool is unusually deep, so a good English Premier League player often wins few or no
caps, while a non-English player of similar level may be a regular for his country. In the sample, the
**median English player has 11 caps and the median non-English player has 36.**

| Same players and seasons | English effect |
|---|---|
| Main model | −6.6%** |
| + log(international caps + 1) | **−0.2%** (not significant) |

Adding caps removes essentially the whole discount. Each 10% more caps goes with about 0.7% higher value.
Treating missing caps as zero and keeping the full sample gives the same answer (−0.9%).

---

## Part B — Real transfer fees

### B1. Question and sample

If the "English tax" exists, it should show up when clubs actually pay. The Transfermarkt transfers table
records each fee together with the player's **market value at the time of the transfer**. The outcome is:

> log(fee) − log(value): how far above, or below, the crowd's valuation the buyer paid.

Because the valuation already reflects the player's quality, this compares **price relative to quality**.

Sample: transfers between July 2016 and June 2026 with a fee and a valuation above zero, bought by a club
that played Premier League games that season: **1,009 transfers of 879 players, 170 of them English**.

Raw medians already hint at a premium. PL clubs paid **1.49×** the valuation for English players and
**1.28×** for others. But English players were far more often bought **from another Premier League club**
(47% of English transfers vs 15% of non-English ones).

### B2. Method

The same approach as Part A: OLS with the outcome above, controls added step by step, standard errors
clustered by player. The main model compares players of the same age and position, with the same
valuation level, bought **by the same club** in the same season, and accounts for whether the selling
club was a Premier League club.

### B3. Results

| | (1) Raw | (2) + Age, position | (3) + Value, PL seller | (4) + Season, buying club (**main**) |
|---|---|---|---|---|
| **English** | 0.086 | 0.114* | 0.000 | **−0.010** |
| | (0.066) | (0.061) | (0.059) | (0.060) |
| **English effect** | +8.9% | +12.0% | 0.0% | **−1.0%** |
| Bought from a PL club | | | 0.182*** | 0.176*** |
| R² | 0.002 | 0.182 | 0.355 | 0.438 |

N = 1,009 in all columns. Standard errors in brackets. \* p < 0.10, \*\* p < 0.05, \*\*\* p < 0.01.

- **The raw premium disappears** once the model accounts for the player's valuation level and whether he
  was bought from another Premier League club (column 3).
- **Buying from a Premier League club costs about 19% more** relative to valuation (e^0.176 − 1),
  whatever the player's nationality. Premier League sellers are rich and under no pressure to sell. Since
  English players are bought from PL clubs three times as often, this is what made them look expensive.
- **Cheaper players sell further above their valuation.** The log(value) coefficient is −0.31, so the
  fee-to-value ratio falls as players get more expensive.

![Part B robustness](../figures/05_fee_premium_robustness.png)

The result does not depend on these choices. Adding caps, dropping the valuation control, trimming
extreme ratios, dropping likely loan fees, and keeping only deals of €1m or more all give estimates
between **−1% and +7%**, none statistically significant.

### B4. Is it the Premier League rules?

If homegrown squad rules created a premium, it should appear when a club buys **in a Premier League
season**, but not when **the same club** buys in a Championship season. Comparing purchases by English
clubs in both situations (1,318 transfers, with club fixed effects):

| | English effect |
|---|---|
| Club in the Championship (309 purchases, 51 English) | +10.3% (not significant) |
| Club in the Premier League | −1.7% (not significant) |

The difference goes the *opposite* way to what the rules story predicts, but the Championship sample is
small and the difference is far from significant (p = 0.38). **The data show no sign of a rules-driven
premium**, but this test cannot rule one out.

---

## Limitations

1. **Caps are a 2026 snapshot**, not caps at the time of each valuation. They therefore include caps
   earned *after* a valuation, possibly *because* the player was valued highly. A check on 2023/24–2025/26
   only, where this matters least, points the same way but has too few observations (N = 941) to be conclusive.
2. **Caps is partly an outcome of being English.** Fewer caps is one *route* through which nationality
   affects value, not an unrelated factor. The caps result is a **mechanism**, not a replacement for the
   main estimate.
3. **Part B is smaller and less precise.** With 170 English transfers, the 95% interval runs from −12% to
   +11%, so a modest premium or discount cannot be ruled out.
4. **Only completed transfers are observed.** Clubs may choose to sell different kinds of English and
   foreign players. The dataset also does not flag loans, though likely loan fees barely affect the results.
5. **Valuation and fee are not independent.** Transfermarkt users may update a player's value after a
   big transfer rumour, which would push the fee-to-value ratio toward 1.
6. **Unobserved factors** such as wages, contract length, agent fees and commercial profile are not in
   the data. The estimates are conditional associations, not causal effects.
7. **Coverage ends in mid-2026**, when the Transfermarkt dataset stopped updating.

## Conclusion

The popular "English premium" does not appear in either measure. **Transfermarkt's crowd values
comparable English players about 8% lower**, a gap that closely tracks their far smaller number of
international caps. **In real transfers, Premier League clubs pay English players about the same, relative
to valuation, as anyone else.** The impression that English players cost more is better explained by
**where they are bought from**: deals between Premier League clubs are expensive for every player, and
English players are disproportionately involved in them.

Natural next steps: rebuild caps as they stood at each valuation date; add contract length, which strongly
affects fees; and use official squad registration lists to test directly whether clubs short of homegrown
players pay more for them.

---

### Reproducibility

All code is in this repository. `notebooks/01`–`05` run in order and recreate every number and figure in
this report. Data sources, download dates and every sample decision are documented in the
[README](../README.md). Tables: Part A [`04_main_table.csv`](04_main_table.csv),
[`04_robustness.csv`](04_robustness.csv), [`04_caps.csv`](04_caps.csv),
[`04_caps_recent.csv`](04_caps_recent.csv); Part B [`05_fee_main_table.csv`](05_fee_main_table.csv),
[`05_fee_robustness.csv`](05_fee_robustness.csv), [`05_fee_pl_rules_test.csv`](05_fee_pl_rules_test.csv).
