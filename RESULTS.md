# Results — Are English footballers overpriced?

Every number below comes from code in `notebooks/01`–`06` and points to the table it comes from (all in
`outputs/tables/`). The question is tested two ways:

- **Part 1, fees (notebooks 01–05).** Do clubs in the top five leagues pay more for English players
  *relative to their Transfermarkt value*? **Overpay** = log(fee) − log(value at the transfer). "+10%" means
  the club paid 10% more relative to value.
- **Part 2, valuations (notebook 06).** Is the Transfermarkt value itself higher for English players than
  for foreign players **with the same playing record**?

## In one paragraph

English players *look* expensive on both measures. Clubs paid a median **1.41×** Transfermarkt value for
English players vs **1.10×** for others, and English players under 30 are valued **+161%** higher on
average. But neither gap is about nationality. English players play for, and are bought by, **Premier
League clubs**, which pay more and are valued higher for **everyone**. Compared with foreign players at the
**same club** (valuations) or bought by clubs in the same league (fees), the English premium is about
**zero**: −1% in valuations and +6% in fees, neither significant. Young, unproven English players get no
extra markup either. No league pays or values its own nationals higher; most do the opposite.

---

# Part 1 — Transfer fees

## 1. Sample

- **4,294 transfers** of 3,075 players into top-five-league clubs, July 2016 – June 2026, with a fee and a
  valuation. **199 are English.** → `01_sample_flow.csv`
- ⚠️ **170 of the 199 English transfers are to Premier League clubs.** Only **29** go to clubs in the other
  four leagues (La Liga 4, Serie A 12, Bundesliga 6, Ligue 1 7). Each league is below 30, so they are **not
  interpreted**. → `01_counts_by_league.csv`

## 2. Raw comparison

| Buying league | Median fee ÷ value, English | Median fee ÷ value, non-English |
|---|---|---|
| Premier League | 1.49 (n = 170) | 1.28 (n = 839) |
| Other four leagues | n < 30 in each, not interpreted | 1.00 – 1.13 |
| All five | 1.41 (n = 199) | 1.10 (n = 4,095) |

→ `02_overpay_by_league.csv`, chart `outputs/figures/02_fee_ratio_by_league.png`

47% of English purchases by PL clubs come from another PL club, against 15% for non-English
purchases. → `02_seller_type_shares.csv`

## 3. Main model: nationality, league or seller?

Controls are added one block at a time. → `03_main_table.csv`

| Step | English effect |
|---|---|
| (1) English only | **+25.9%*** |
| (2) + age, position | +26.0%*** |
| (3) + buying league | **+7.5%** (not significant) |
| (4) + seller type | +5.3% |
| (5) + value, season, buying club (**main**) | **+5.8%**, 95% CI −4.5% to +17.2%, p = 0.28 |

- **League.** Adding the buying league removes about **70%** of the raw English premium (+25.9% → +7.5%).
- **League effect itself.** Holding nationality, age, position, seller, value and season fixed, **Premier
  League buyers pay 54% more relative to value** than clubs in the other four leagues (95% CI 47% to 62%).
  Against each league separately, La Liga −40%, Serie A −27%, Bundesliga −44% and Ligue 1 −30%, all
  relative to the PL. → `03_league_effect.csv`
- **Seller.** In the main model, buying from a same-league club costs **+10.0%** (95% CI 3.8% to 16.5%) and
  from another top-five league **+8.8%** (3.3% to 14.5%), both compared with sellers outside the top five.

⚠️ The English estimate is identified almost entirely by Premier League purchases (170 of 199), so it can't
separate "English" from "bought by a PL club". Section 5 and Part 2 are the way around this.

## 4. Same-league seller premium, by league

| Buying league | Extra paid when buying from a same-league club | n |
|---|---|---|
| Premier League | **+30.0%** (95% CI 18.0% to 43.3%) | 208 |
| Serie A | **+30.4%** (18.8% to 43.2%) | 317 |
| La Liga | −11.1% (−24.6% to 4.8%) | 174 |
| Bundesliga | −7.2% (−19.8% to 7.4%) | 166 |
| Ligue 1 | −0.2% (−10.4% to 11.1%) | 160 |

The PL's premium is larger than the average of the other four (+0.245 log points, p < 0.001). **But England
is not unique: Serie A shows the same +30%.** → `03_seller_premium_by_league.csv`,
`03_seller_premium_tests.csv`, chart `outputs/figures/03_seller_premium_by_league.png`

## 5. Do clubs pay extra for their own country's players?

"Home player" = citizenship matches the buying league's country. Home players are plentiful in every
league (n = 170–256). → `04_home_premium.csv`

| Buying league | Home-player premium in fees | n |
|---|---|---|
| Premier League (English) | +4.7% (95% CI −6.5% to 17.2%), not significant | 170 |
| Serie A (Italian) | **+12.2%** (1.0% to 24.7%), p = 0.03 | 256 |
| Ligue 1 (French) | −6.8% (−15.9% to 3.4%), not significant | 178 |
| Bundesliga (German) | **−20.2%** (−30.0% to −9.1%), p = 0.001 | 207 |
| La Liga (Spanish) | **−21.5%** (−32.1% to −9.3%), p = 0.001 | 238 |
| All five pooled | **−6.5%** (−11.6% to −1.2%), p = 0.02 | 1,049 |

**England is not special.** Only Serie A pays a home premium. Spanish and German clubs buy their own
nationals for about 20% *less* relative to value. → `04_home_premium_tests.csv`, chart
`outputs/figures/04_home_premium_by_league.png`

## 6. Robustness

→ `05_fee_robustness.csv`, chart `outputs/figures/05_fee_robustness.png`

- **Every alternative gives between +5.7% and +8.2%, none significant at 5%:** no value control (+6.0%),
  trimming 1% tails (+5.7%), fees ≥ €1m (+8.2%, p = 0.08), adding caps (+8.0%), dropping likely loan fees
  (+7.5%).
- **Premier League buyers only:** +1.1% (p = 0.86).
- **By position:** midfielders **+26.0%** (95% CI 8.0% to 47.0%, p = 0.003, 57 English), forwards +12.8%
  (p = 0.09), defenders −11.4% (not significant); goalkeepers are flagged (17 English). **Caution:** four
  positions were tested, so one significant result can appear by chance. Bell, Brooks & Brooks (2024) found
  their premium for *attackers*. Treat it as a lead, not a finding.

---

# Part 2 — Are English players *priced* higher for the same record?

Part 1 treats the Transfermarkt value as the yardstick, so it can't see whether the value itself is
inflated. The motivating cases are Rio Ngumoha (born 2008), valued at **€30m** after 1,024 career minutes,
and Max Dowman (born 2009), valued at **€30m** after 477 minutes (June 2026, the last date in the data).

**Sample.** Every valuation of a player **under 30** at a big-five-league club, July 2016 – June 2026, with
**no minimum minutes**: **72,657 valuations of 9,440 players, 670 English**. "Same record" means the
record **up to the valuation date**: career minutes so far, and minutes, appearances and goals + assists
per 90 in the last 12 months. → `06_sample_flow.csv`

## 7. The English price tag disappears within the same club

| Step | English effect on value |
|---|---|
| (1) Raw | **+161%** |
| (2) + age | +162% |
| (3) + playing record | **+84%** |
| (4) + position, season | +82% |
| (5) + club (**main**) | **−1.1%**, 95% CI −7.5% to +5.8%, p = 0.75 |
| (6) + international caps | +12.1% (5.0% to 19.6%), p = 0.001 |

→ `06_main_table.csv`

- Even with the same record, English players are valued +84% higher, because they play for **Premier
  League clubs**, where everyone is valued higher. Compared with foreign teammates at the **same club**
  with the same record, the premium is **zero**.
- **Caps.** English players win fewer caps (median 10 vs 13) because England's talent pool is deep. With
  the *same* caps, English players are valued +12% higher.

## 8. No special hype for young or inexperienced English players

| English effect, same club and record | Effect | English players |
|---|---|---|
| under 21 | +3.7% (−9.3% to +18.5%) | 262 |
| 21–24 | −1.9% | 422 |
| 25–29 | −2.3% | 353 |
| under 1,000 career minutes | −5.2% (−16.1% to +7.1%) | 539 |
| 1,000–5,000 minutes | +1.6% | 267 |
| over 5,000 minutes | +5.3% | 198 |

None is significant. → `06_english_by_age_experience.csv`, chart `outputs/figures/06_valuation_premium.png`

## 9. Ngumoha and Dowman are individual cases, not an English pattern

| | Actual value | Model prediction | If not English | Actual ÷ predicted |
|---|---|---|---|---|
| Rio Ngumoha | €30m | €19.1m | €19.3m | 1.6× |
| Max Dowman | €30m | €9.8m | €9.9m | 3.1× |

Both are valued above what their age, minutes, position and club predict, Dowman strongly so: only 10% of
under-21 valuations sit further above the model. But **being English adds nothing** to their predicted
price, so their values reflect individual hype or talent the record doesn't capture. → `06_ngumoha_dowman.csv`

## 10. Robustness and home test

→ `06_robustness.csv`, `06_home_premium.csv`, `06_home_tests.csv`

- **Only players also at a big-five club a year earlier**, so recent minutes are fully counted: +3.9% (not
  significant). **At least 90 minutes in the last year:** +0.2%. **By position:** −18% (GK) to +3% (FWD),
  none significant.
- **Premier League clubs only: −8.5%** (p = 0.015). **Season's last valuation only:** −7.7% (p = 0.03).
- **English players at clubs in the other four leagues: +56%** (72 players). This is selection, not hype:
  the English players who move abroad are the elite (Bellingham, Kane, Sancho, Tomori).
- **Home test.** Players at clubs in their own country's league are valued **lower** than foreign
  teammates: Italy −30%, Spain −23%, Germany −21%, England −8%, France −2% (not significant); pooled −18%.
  Clubs only import foreigners who beat the local alternative. England's discount is the second smallest
  (vs the average of the other four, p = 0.001).

---

## Limits

1. **Few English players abroad.** Only 29 English transfers and 72 English players at non-PL clubs, so
   "English" and "Premier League" can't be fully separated. The home tests are the substitute.
2. **Loans** are not marked in the data. Dropping fees below 5% of value removes 10 transfers and changes
   nothing.
3. **Minutes outside covered competitions are missing**, e.g. Championship loans and youth football. The
   "history covered" check doesn't change the answer.
4. **The record doesn't capture everything a valuer sees**: youth-international status, academy
   reputation, scouting.
5. **Caps** are a 2026 snapshot, not caps at the time.
6. **Association, not cause.** Wages, contract length and agent fees are missing, and coverage ends in
   mid-2026.
