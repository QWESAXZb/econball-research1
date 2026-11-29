# econball-research

Econometric studies of football player values.

## Study 1 — Do English footballers cost more?

📄 **Read the report: [reports/study1_english_premium.md](reports/study1_english_premium.md)** ·
[PDF version](reports/study1_english_premium.pdf)

**Question.** Do English footballers cost more than comparable foreign players in the Premier League?
"Cost" is measured two ways:

- **Part A, what the crowd thinks they're worth:** Transfermarkt valuations, 2,948 player-seasons (2016/17–2025/26).
- **Part B, what clubs actually pay:** 1,009 paid transfers into PL clubs, fee relative to the valuation at the time.

**Conclusion.** The "English tax" isn't about being English.

- **Part A.** Transfermarkt values comparable English players **8.2% lower** (95% CI −13.4% to −2.7%,
  p = 0.004), even though they perform slightly better. The gap is almost entirely explained by
  **international caps** (median 11 vs 36). Adding caps shrinks it to −0.2%.
- **Part B.** Relative to that value, PL clubs pay English players about the **same** (−1.0%, 95% CI
  −11.9% to +11.3%, p = 0.87). The raw premium (1.49× vs 1.28× valuation) comes from **who is selling**:
  English players are bought from other PL clubs far more often (47% vs 15%), and those deals cost
  ~19% more relative to valuation for every player.

**Limits.** (1) Caps are a 2026 snapshot, not caps at each valuation. (2) The fee sample is small
(170 English transfers). (3) Wages, contract length and commercial appeal are missing. (4) The results are
associations, not proof of cause. Details are in the report.

### Pipeline

| Notebook | Part | What it does |
|---|---|---|
| `01_explore.ipynb` | — | Data exploration: counts, missing values, value distributions |
| `02_link_fpl.ipynb` | A | Links FPL match data to Transfermarkt players (99.99% of FPL minutes); writes `data/clean/fpl_tm_*_map.csv` |
| `03_build_panel.ipynb` | A | Builds the player-season panel (5,276 rows); writes `data/clean/panel_player_season.csv` (git-ignored, FPL-derived) |
| `04_regressions.ipynb` | A | Valuation model, robustness, age split, caps and recent-seasons timing check; tables `reports/04_*.csv` |
| `05_transfer_fees.ipynb` | B | Transfer-fee model, robustness, homegrown-rules test; tables `reports/05_fee_*.csv` |

Run them in order. Rebuild the report PDF with `.venv/bin/python reports/build_pdf.py` (needs Google Chrome).

### Decisions — Part A (valuations)

| Choice | Decision |
|---|---|
| Who is a PL player | Valued while at a club that **played PL games that season** (from `games`). Not `player_club_domestic_competition_id`, a fixed per-club label that wrongly tags ~30% of Championship-season valuations as GB1 |
| Age | 30 or under at the valuation date |
| Playing time | At least **500 PL minutes** in the season, the same for every player. A lower threshold for young English players was rejected, because choosing the sample by nationality would bias *b*. An English × young (≤23) interaction tests the age question instead (−7.8% vs −8.3%) |
| Who is English | `country_of_citizenship == "England"` (Transfermarkt's first-listed citizenship). Birthplace is a robustness check |
| Unit / outcome | Player-season; log of the average of that season's valuations |
| Seasons | 2016/17–2025/26 (FPL coverage) |
| Performance | **This season's** FPL **BPS** per match (Opta-based points tally, includes defensive actions; median appearance 11 points), minutes, goals + assists per 90, clean sheets per 90 |
| Model | OLS: log(value) = English + age + age² + performance + position FE + club FE + season FE; SEs clustered by player |

### Decisions — Part B (transfer fees)

| Choice | Decision |
|---|---|
| Transfers | Jul 2016 – Jun 2026, fee > 0 and valuation at transfer > 0 |
| Buyer | Club that played PL games that season (same rule as Part A) |
| Outcome | log(fee) − log(value at transfer): price relative to quality |
| Model | OLS: English + age + age² + position + log(value) + bought-from-PL-club + season FE + buying-club FE; SEs clustered by player |
| Homegrown-rules test | Purchases by English clubs in PL vs Championship seasons, English × in-PL interaction, club FE |

Season = the year a season starts (Aug 2023 – May 2024 → 2023).

### Why not SofaScore ratings
SofaScore's terms (sections 2.6, 2.8, 2.9) forbid scraping and copying their database without
express consent, and no licensed download exists. FBref lost its Opta advanced stats in Jan 2026.
FPL BPS was chosen as the legally usable per-match performance measure instead.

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
reports/      the write-up, result tables, and the PDF builder
figures/      saved charts
video/        TikTok video builders (rendered files and voiceover assets are git-ignored)
```

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
jupyter notebook
```
