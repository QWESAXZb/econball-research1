# Do English footballers carry a market-value premium?

**Evidence from Transfermarkt valuations of Premier League players, 2016/17–2025/26**

Aldiyar Lesbek · November 2026 · [Code and data notes](../README.md)

---

## Summary

English footballers are widely believed to cost more than comparable foreign players. This study asks
whether that shows up in **Transfermarkt market values**, the most widely used public estimate of what a
player is worth.

Using 2,948 player-seasons of Premier League players aged 30 or under, I compare English and non-English
players who are similar in age, position, playing time, on-pitch performance, club and season.

- **There is no premium. English players are valued about 8% *lower*** than comparable non-English
  players (95% confidence interval: −13% to −3%).
- The discount holds in every robustness check, ranging from −6% to −14%.
- **It is almost entirely accounted for by international caps.** English players in the sample have far
  fewer caps (median 11 vs 36), likely because the England squad is so hard to get into. Once caps are
  controlled for, the discount falls to about zero.

---

## 1. Question and motivation

Clubs, pundits and agents often speak of an "English tax": English players seem to command higher
transfer fees, partly because Premier League rules require a quota of homegrown players. Transfer fees,
though, are only observed when a player moves. **Market valuations** exist for almost every player in
every season, which makes them a useful way to ask a cleaner question:

> Holding performance and circumstances fixed, is an English player valued differently from a non-English one?

## 2. Data

| Source | What it provides |
|---|---|
| [Transfermarkt datasets](https://github.com/dcaribou/transfermarkt-datasets) (dcaribou, CC0) | 656,301 market valuations, player details (nationality, birth date, position), clubs, matches |
| [FPL Historical Dataset](https://github.com/vaastav/Fantasy-Premier-League) (V. Anand) | Per-match Premier League statistics, including **BPS**, the Premier League's own Opta-based match rating |

**Why FPL's BPS as the rating.** I first wanted SofaScore ratings, but SofaScore's terms forbid scraping
and copying its database, and FBref lost its advanced Opta statistics in January 2026. BPS (Bonus Points
System) scores every player in every match from Opta event data, and it **credits defensive work**
(tackles, interceptions, clearances, saves). This matters because goals and assists alone undervalue defenders.

**Linking the two datasets.** FPL and Transfermarkt use different player IDs. I matched them using
**name similarity plus agreement of minutes played in the same matches**. Two different people almost
never log identical minutes across a season. The matching covers **99.99% of all FPL minutes**, with no
player linked twice.

## 3. Sample

The unit of observation is a **player-season**. The outcome is the **average of that season's
valuations** (most player-seasons have 2–3).

| Step | Rule | Remaining |
|---|---|---|
| 1 | Valuations recorded at a club that **played Premier League games that season** | 19,807 valuations |
| 2 | Seasons 2016/17–2025/26 (FPL coverage) | 16,047 |
| 3 | Player aged **30 or under** at the valuation date | 12,337 |
| 4 | Average per player-season | 5,276 player-seasons |
| 5 | At least **500 Premier League minutes** that season (same threshold for every player) | **2,948 player-seasons, 1,110 players** |

"English" means English citizenship as recorded by Transfermarkt. 29.6% of the final sample is English.

> **A data pitfall worth noting.** Transfermarkt tags each valuation with a league code, but the code is
> fixed per club, not per season. Clubs keep the Premier League code even in their Championship years.
> Using it naively would have mislabelled **30% of "Premier League" valuations**. I instead defined
> Premier League membership from the matches each club actually played that season.

## 4. Method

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

## 5. Results

### Main result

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

The controls behave as expected. Value rises with age, peaks in the mid-twenties, then declines. Each extra BPS point per match
is worth about 2.6%, and each extra 1,000 minutes about 38%. The full model explains 70% of the variation.

### Robustness

![English premium across specifications](../figures/04_english_premium_robustness.png)

The discount holds in every alternative: stricter and looser minutes thresholds, finer positions (e.g.
centre-back vs full-back), BPS per 90 instead of per match, the season's last valuation instead of the
average, and birthplace instead of citizenship. It is also **the same for young players (≤ 23: −7.8%)
as for older ones (24–30: −8.3%)**.

### What explains the discount? International caps

England's player pool is unusually deep, so a good English Premier League player often wins few or no
caps, while a non-English player of similar level may be a regular for his country. In the sample, the
**median English player has 11 caps and the median non-English player has 36.**

| Same players and seasons | English effect |
|---|---|
| Main model | −6.6%** |
| + log(international caps + 1) | **−0.2%** (not significant) |

Adding caps removes essentially the whole discount. Each 10% more caps goes with about 0.7% higher value.
Treating missing caps as zero and keeping the full sample gives the same answer (−0.9%).

## 6. Limitations

1. **Caps are a 2026 snapshot**, not caps at the time of each valuation. They therefore include caps
   earned *after* a valuation, possibly *because* the player was valued highly. A check on 2023/24–2025/26
   only, where this matters least, points the same way but has too few observations (N = 941) to be conclusive.
2. **Caps is partly an outcome of being English.** Fewer caps is one *route* through which nationality
   affects value, not an unrelated factor. The caps result is a **mechanism**, not a replacement for the
   main estimate.
3. **Valuations are not transfer fees.** Transfermarkt values are community estimates. The "English tax"
   may exist in real fees but not in crowd valuations.
4. **Unobserved factors** such as wages, contract length and commercial profile are not in the data. The
   estimate is a conditional association, not a causal effect.
5. **Coverage ends in mid-2026**, when the Transfermarkt dataset stopped updating.

## 7. Conclusion

Comparable English Premier League players are valued about **8% below** non-English players on
Transfermarkt. This is the opposite of the popular "English premium". The gap appears to reflect
**international profile** rather than nationality as such: English players have far fewer caps, and once
caps are accounted for the gap disappears. A natural next step would be to test the same question on
**actual transfer fees**, and to rebuild caps as they stood at each valuation date.

---

### Reproducibility

All code is in this repository. `notebooks/01`–`04` run in order and recreate every number and figure in
this report. Data sources, download dates and every sample decision are documented in the
[README](../README.md). Tables: [`04_main_table.csv`](04_main_table.csv), [`04_robustness.csv`](04_robustness.csv),
[`04_caps.csv`](04_caps.csv), [`04_caps_recent.csv`](04_caps_recent.csv).
