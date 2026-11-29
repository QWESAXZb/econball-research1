# econball-research

Econometric studies of football player market values.

## Study 1 — English player premium

📄 **Read the report: [reports/study1_english_premium.md](reports/study1_english_premium.md)** ·
[PDF version](reports/study1_english_premium.pdf)

**Question:** Do English players carry a premium after controlling for age, position, performance,
club and season? Tested in two parts: **(A)** Transfermarkt valuations and **(B)** real transfer fees
relative to valuation.

Status:
1. `notebooks/01_explore.ipynb`: data exploration ✔
2. `notebooks/02_link_fpl.ipynb`: FPL ↔ Transfermarkt player linking ✔ (99.99% of FPL minutes linked;
   lookup tables in `data/clean/fpl_tm_*_map.csv`)
3. `notebooks/03_build_panel.ipynb`: player-season panel ✔ (5,276 player-seasons, 1,959 players,
   2016–2025). Writes `data/clean/panel_player_season.csv`, which is git-ignored because it holds
   FPL-derived statistics. Re-run the notebook to create it.
4. `notebooks/04_regressions.ipynb`: estimates of the English premium ✔. **Main result:** English
   players are valued **8.2% lower** (95% CI −13.4% to −2.7%, p = 0.004; N = 2,948) than comparable
   non-English players. The discount holds in every robustness check (−6% to −14%). Tables are in
   `reports/04_*.csv`, and the chart is `figures/04_english_premium_robustness.png`.
   **Caps:** adding log(international caps + 1) shrinks the discount to about 0% (−0.2% on complete
   cases, −0.9% with blanks as 0). English players have far fewer caps (median 11 vs 36), so the discount
   looks like an international-profile gap. Caveats: caps is a 2026 snapshot (it includes caps earned
   after the valuation), and it is partly caused by being English (a bad control). Treat it as a
   mechanism, not as the headline estimate.
   **Timing check (2023/24–2025/26 only, where the snapshot ≈ caps at valuation):** the discount there
   is smaller and not significant even without caps (−4.3%, N = 941, CI ≈ −11% to +3%). Adding caps
   still moves it toward zero (−2.6% → +1.8% on the same rows), and caps stay significant. The result is
   consistent with the caps explanation but underpowered: three seasons can't settle it.
5. `notebooks/05_transfer_fees.ipynb`: **Part B, real transfer fees** ✔. Outcome: log(fee) − log(value
   at transfer), for 1,009 paid transfers into PL clubs (2016–2026, 170 English). **Main result:** no
   English premium (−1.0%, 95% CI −11.9% to +11.3%, p = 0.87; buying-club and season FE). The raw premium
   (1.49× vs 1.28× valuation) comes from English players more often being bought from other PL clubs,
   and those deals cost ~19% more relative to valuation for everyone. PL-rules test (same clubs in PL vs
   Championship seasons): inconclusive. Tables in `reports/05_fee_*.csv`.

Report PDF: rebuild with `.venv/bin/python reports/build_pdf.py` (needs Google Chrome).

### Sample decisions (decided 2026-11-28)

| Choice | Decision |
|---|---|
| Who is a PL player | Has a Transfermarkt valuation recorded while at a club that **played PL games that season** (from `games`). Not `player_club_domestic_competition_id`, which is a fixed per-club label that wrongly tags ~30% of Championship-season valuations as GB1 |
| Age | Aged 30 or under at the valuation date |
| Playing time | At least **500 PL minutes** in the season, the same threshold for every player. A lower threshold for young English players was considered and rejected: choosing the sample by nationality (the variable being tested) would bias *b*. Instead, an English × young (≤23) interaction tests whether young English players are discounted differently (they are not: −7.8% vs −8.3%) |
| Performance timing | **This season's** performance (same season as the valuations) |
| Who is English | `country_of_citizenship == "England"` (Transfermarkt's first-listed citizenship; birthplace ignored) |
| Unit of observation | Player-season: average of that season's valuations (fall back to last valuation if averaging isn't possible) |
| Seasons | **Main:** 2016/17–2025/26 (FPL coverage). **Robustness:** 2012/13 onward with Transfermarkt-only controls |
| Performance controls | Average FPL **BPS** (Bonus Points System, an Opta-based per-match score that includes defensive actions) as the rating, plus minutes, starts, goals + assists, clean sheets |

Season = the year a season starts (Aug 2023–May 2024 → 2023).

### Model

log(average market value) for player *i* in season *t* =
English dummy + age + age² + performance (BPS per match, minutes, goals + assists per 90,
clean sheets per 90) + position fixed effects + club fixed effects + season fixed effects + error

Standard errors are clustered by player, because the same player appears in several seasons.

- **age²** captures the rise-then-fall shape of value over a career.
- **Position fixed effects** compare players only within their position, so defenders aren't
  judged on goals against strikers.
- The coefficient on English, *b*, gives the premium: about 100 × (e^b − 1) %.

### Why not SofaScore ratings
SofaScore's terms (sections 2.6, 2.8, 2.9) forbid scraping and copying their database without
express consent, and no licensed download exists. FBref lost its Opta advanced stats in Jan 2026.
FPL BPS was chosen as the legally usable per-match rating instead.

## Data

| | |
|---|---|
| Source | Transfermarkt datasets by dcaribou — https://github.com/dcaribou/transfermarkt-datasets |
| Download URL | https://pub-e682421888d945d684bcae8890b0ec20.r2.dev/data/transfermarkt-datasets.zip |
| Downloaded | 2026-11-27 |
| Archive file dates | 2026-09-05 |
| SHA-256 of zip | `ae2270f7820e09329c423a12562f4494e237d0dc1a4624cff21df050e79d5a18` |
| Licence | CC0-1.0 (dataset repo); underlying data scraped from transfermarkt.co.uk |

**Coverage caveat:** the upstream pipeline was paused in mid-July 2026. Valuations run
to about 2026-06-12 and appearances to 2026-06-28. The 2026/27 season is not covered.

### Fantasy Premier League match data

| | |
|---|---|
| Source | FPL Historical Dataset by Vaastav Anand — https://github.com/vaastav/Fantasy-Premier-League |
| Files | `data/<season>/gws/merged_gw.csv`, `data/<season>/players_raw.csv` for 2016-17 … 2025-26, plus `data/master_team_list.csv` |
| Downloaded | 2026-11-28, into `data/raw/fpl/<season>/` |
| Licence | Repo code is MIT. The author notes the data itself belongs to fantasy.premierleague.com and understat.com. Used here for non-commercial research. Raw files are not redistributed. |

Cite as: Anand, V. *FPL Historical Dataset*. https://github.com/vaastav/Fantasy-Premier-League

To re-download one season (repeat for each):

```bash
B=https://raw.githubusercontent.com/vaastav/Fantasy-Premier-League/master/data
mkdir -p data/raw/fpl/2023-24
curl -L -o data/raw/fpl/2023-24/merged_gw.csv $B/2023-24/gws/merged_gw.csv
curl -L -o data/raw/fpl/2023-24/players_raw.csv $B/2023-24/players_raw.csv
```

Raw files live in `data/raw/` and are **not** tracked in git because of their size.
To rebuild them:

```bash
curl -L -o data/raw/transfermarkt-datasets.zip https://pub-e682421888d945d684bcae8890b0ec20.r2.dev/data/transfermarkt-datasets.zip
unzip -o data/raw/transfermarkt-datasets.zip -d data/raw
```

## Layout

```
data/raw/     untouched downloads (git-ignored)
data/clean/   analysis-ready files produced by code
notebooks/    Jupyter notebooks, numbered in run order
reports/      write-ups
figures/      saved charts
```

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
jupyter notebook
```
