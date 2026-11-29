# Do English footballers cost more?

**Crowd valuations vs real transfer fees in the Premier League, 2016/17–2025/26**

Aldiyar Lesbek · November 2026 · [Code and data notes](../README.md)

---

## Summary

**Question.** Do English footballers cost more than comparable foreign players in the Premier League?

The study answers it in two parts:

- **Part A, what the crowd thinks they're worth.** Transfermarkt valuations of 2,948 player-seasons of
  Premier League players aged 30 or under.
- **Part B, what clubs actually pay.** 1,009 paid transfers into Premier League clubs, each fee compared
  with the player's Transfermarkt value at the time.

**Answer.** The "English tax" is not about being English.

- **Part A.** Transfermarkt values comparable English players about **8% lower** (95% CI −13% to −3%),
  even though they perform slightly better. The discount is almost entirely explained by **international
  caps**: the typical English player has **11** caps, the typical foreign player **36**.
- **Part B.** Relative to that value, Premier League clubs pay English players about the **same** as
  anyone else (−1%, not significant). English players only *look* more expensive because nearly half of
  them are bought **from other Premier League clubs**, and those deals cost about **19% more** for every
  player.

---

## 1. Question and motivation

Clubs, pundits and agents often speak of an "English tax": English players seem to cost more, and Premier
League homegrown-player rules are often given as the reason. "Cost" can mean two different things, and
this study measures both:

1. **What a player is thought to be worth.** Transfermarkt market valuations exist for almost every
   player in every season, which allows a large, careful comparison of similar players (Part A).
2. **What clubs actually pay.** Transfer fees are only observed when a player moves, but they are real
   money (Part B).

> Holding performance and circumstances fixed, is an English player valued, or paid for, differently from a comparable non-English one?

## 2. Data

| Source | What it provides |
|---|---|
| [Transfermarkt datasets](https://github.com/dcaribou/transfermarkt-datasets) (dcaribou, CC0) | 656,301 market valuations; 175,165 transfers with fees and the valuation at the time of transfer; player details (nationality, birth date, position, international caps); clubs; matches |
| [FPL Historical Dataset](https://github.com/vaastav/Fantasy-Premier-League) (V. Anand) | Per-match Premier League statistics, including **BPS**, the Premier League's own Opta-based match score |

**English** means English citizenship as recorded by Transfermarkt, in both parts.

**A Premier League club** is a club that **played Premier League matches that season**. Transfermarkt's
own league code is fixed per club, not per season: clubs keep the Premier League code in their
Championship years. Using that code naively would have mislabelled **30% of "Premier League"
valuations**.

**Performance (Part A).** I first wanted SofaScore ratings, but SofaScore's terms forbid scraping and
copying its database, and FBref lost its advanced Opta statistics in January 2026. BPS (Bonus Points
System) scores every player in every match from Opta event data, and it **credits defensive work**
(tackles, interceptions, clearances, saves), which goals and assists alone miss. BPS is a points tally,
not a 1–10 rating: the median appearance scores 11 points, and 80% of appearances score between 2 and 27.

**Linking FPL to Transfermarkt.** The two sources use different player IDs. I matched them using **name
similarity plus agreement of minutes played in the same matches**, since two different people almost
never log identical minutes across a season. The matching covers **99.99% of all FPL minutes**, with no
player linked twice.

## 3. Method (both parts)

Both parts use the same tool: an ordinary least squares (OLS) regression that compares English and
non-English players **after accounting for everything else in the model**. Controls are added one block at
a time, so the change in the English coefficient *b* shows what each block explains.

- **Logs.** Values and fees are heavily skewed, so both parts use logs. A coefficient *b* then reads as a
  percentage: 100 × (e^*b* − 1)%.
- **Fixed effects.** Separate baselines for each club, season and position mean the comparison is between
  players **at the same club, in the same season, in the same position**.
- **Standard errors clustered by player.** The same player can appear several times (several seasons in
  Part A, several transfers in Part B), so his observations are not independent.

---

## Part A — What the crowd thinks they're worth

### A1. Sample

The unit is a **player-season**. The outcome is **log of the average of that season's valuations** (most
player-seasons have 2–3).

| Step | Rule | Remaining |
|---|---|---|
| 1 | Valuations recorded at a Premier League club | 19,807 valuations |
| 2 | Seasons 2016/17–2025/26 (FPL coverage) | 16,047 |
| 3 | Player aged **30 or under** at the valuation date | 12,337 |
| 4 | Average per player-season | 5,276 player-seasons |
| 5 | At least **500 Premier League minutes** that season (same threshold for every player) | **2,948 player-seasons, 1,110 players** |

29.6% of the final sample is English.

### A2. Model

> log(value) = *b* × English + age + age² + performance + position + club + season + error

Performance is BPS per match, minutes played, goals + assists per 90 minutes, and clean sheets per 90.

### A3. Result: an 8% discount

| | (1) Raw | (2) + Age | (3) + Performance | (4) + Position, season | (5) + Club (**main**) |
|---|---|---|---|---|---|
| **English** | −0.129* | −0.124* | −0.174*** | −0.137*** | **−0.085***** |
| | (0.066) | (0.064) | (0.044) | (0.039) | (0.030) |
| **English effect** | −12.1% | −11.7% | −16.0% | −12.8% | **−8.2%** |
| R² | 0.004 | 0.040 | 0.346 | 0.497 | 0.704 |

N = 2,948 in all columns. Standard errors in brackets. \* p < 0.10, \*\* p < 0.05, \*\*\* p < 0.01.

- **(1) to (2).** English players are slightly younger, but age explains almost none of the gap.
- **(2) to (3).** The gap *widens*. English players perform slightly **better** (BPS 13.1 vs 12.6 per
  match), so given their performance they "should" be worth more.
- **(4) to (5).** Club fixed effects shrink the gap. English players are more common at lower-value clubs
  (about 13% of Wolves' player-seasons vs 44% of Sheffield United's), and comparing within clubs removes that.

The controls behave as expected. Value rises with age, peaks in the mid-twenties, then declines. Each extra
BPS point per match is worth about 2.6%, and each extra 1,000 minutes about 38%. The model explains 70%
of the variation.

![English discount across specifications](../figures/04_english_premium_robustness.png)

**Robustness.** The discount holds in every alternative (−6% to −14%): stricter and looser minutes
thresholds, finer positions, BPS per 90 instead of per match, the season's last valuation instead of the
average, and birthplace instead of citizenship. It is **the same for young players (≤ 23: −7.8%) as for
older ones (24–30: −8.3%)**.

### A4. Why: international caps

England's player pool is unusually deep, so a good English Premier League player often wins few or no
caps, while a non-English player of similar level may be a regular for his country. The **median English
player has 11 caps and the median non-English player has 36.**

| Same players and seasons | English effect |
|---|---|
| Main model | −6.6%** |
| + log(international caps + 1) | **−0.2%** (not significant) |

Adding caps removes essentially the whole discount. Each 10% more caps goes with about 0.7% higher value.
Treating missing caps as zero and keeping the full sample gives the same answer (−0.9%).

---

## Part B — What clubs actually pay

### B1. Sample

The Transfermarkt transfers table records each fee together with the player's **market value at the time
of the transfer**. The outcome is:

> log(fee) − log(value): how far above, or below, the crowd's valuation the buyer paid.

Because the valuation already reflects the player's quality, this compares **price relative to quality**.

Sample: transfers between July 2016 and June 2026 with a fee and a valuation above zero, bought by a
Premier League club: **1,009 transfers of 879 players, 170 of them English**.

Raw medians suggest a premium: PL clubs paid **1.49×** the valuation for English players and **1.28×** for
others. But English players were far more often bought **from another Premier League club** (47% of English
transfers vs 15% of non-English ones).

### B2. Result: no premium

| | (1) Raw | (2) + Age, position | (3) + Value, PL seller | (4) + Season, buying club (**main**) |
|---|---|---|---|---|
| **English** | 0.086 | 0.114* | 0.000 | **−0.010** |
| | (0.066) | (0.061) | (0.059) | (0.060) |
| **English effect** | +8.9% | +12.0% | 0.0% | **−1.0%** |
| Bought from a PL club | | | 0.182*** | 0.176*** |
| R² | 0.002 | 0.182 | 0.355 | 0.438 |

N = 1,009 in all columns. Standard errors in brackets. \* p < 0.10, \*\* p < 0.05, \*\*\* p < 0.01.
Main estimate: **−1.0%**, 95% CI −11.9% to +11.3%, p = 0.87.

- **The raw premium disappears** once the model accounts for the player's valuation level and whether he
  was bought from another Premier League club (column 3).
- **Buying from a Premier League club costs about 19% more** relative to valuation (e^0.176 − 1), whatever
  the player's nationality. Premier League sellers are rich and under no pressure to sell. English players
  are bought from PL clubs three times as often, which is what made them look expensive.
- **Cheaper players sell further above their valuation.** The log(value) coefficient is −0.31.

![Part B robustness](../figures/05_fee_premium_robustness.png)

**Robustness.** Adding caps, dropping the valuation control, trimming extreme ratios, dropping likely loan
fees, and keeping only deals of €1m or more all give estimates between **−1% and +7%**, none significant.

### B3. Do homegrown rules create a premium?

If Premier League homegrown rules created a premium, it should appear when a club buys **in a Premier
League season**, but not when **the same club** buys in a Championship season. Comparing purchases by
English clubs in both situations (1,318 transfers, with club fixed effects):

| | English effect |
|---|---|
| Club in the Championship (309 purchases, 51 English) | +10.3% (not significant) |
| Club in the Premier League | −1.7% (not significant) |

The difference is far from significant (p = 0.38) and points the opposite way to the rules story. **The data
show no sign that homegrown rules create a premium**, but the Championship sample is too small to rule one out.

---

## Conclusion

**The "English tax" isn't about being English.**

- **On Transfermarkt, English players are valued about 8% lower** than comparable foreign players,
  because they have far less international exposure: 11 caps versus 36 for the typical player.
- **In real transfers, clubs pay English players about the same relative to that value.** The extra cost
  that makes English players look expensive comes from **who is selling**: deals between rich Premier
  League clubs cost about 19% more for every player, and English players are disproportionately bought
  from them.

## Limitations

1. **Caps timing.** Caps are measured today (2026), not at the time of each valuation, so they include caps
   earned *after* a valuation, possibly *because* the player was valued highly. A check on 2023/24–2025/26
   only, where this matters least, points the same way but is too small to be conclusive (N = 941). Caps are
   also partly an outcome of being English, so the caps result shows a **route** through which nationality
   matters, not a separate factor.
2. **Small fee sample.** Part B rests on 170 English transfers, so its 95% interval runs from −12% to +11%:
   modest premiums or discounts cannot be ruled out. Only completed transfers are observed, loans are not
   flagged, and the homegrown-rules test uses just 51 English purchases.
3. **Missing factors.** Wages, contract length, agent fees and commercial appeal are not in the data, and
   any of them could differ between English and foreign players. Transfermarkt values may also react to
   transfer rumours, which links the two parts' measures.
4. **Association, not cause.** These are careful comparisons of similar players, not proof of what causes
   the differences. Coverage also ends in mid-2026, when the Transfermarkt dataset stopped updating.

**Next steps:** rebuild caps as they stood at each valuation date; add contract length, which strongly
affects fees; and use official squad registration lists to test directly whether clubs short of homegrown
players pay more for them.

---

### Reproducibility

All code is in this repository. `notebooks/01`–`05` run in order and recreate every number and figure in
this report (Part A: notebooks 01–04; Part B: notebook 05). Data sources, download dates and every sample
decision are documented in the [README](../README.md). Tables: Part A
[`04_main_table.csv`](04_main_table.csv), [`04_robustness.csv`](04_robustness.csv),
[`04_caps.csv`](04_caps.csv), [`04_caps_recent.csv`](04_caps_recent.csv); Part B
[`05_fee_main_table.csv`](05_fee_main_table.csv), [`05_fee_robustness.csv`](05_fee_robustness.csv),
[`05_fee_pl_rules_test.csv`](05_fee_pl_rules_test.csv).
