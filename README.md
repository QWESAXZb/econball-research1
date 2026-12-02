# Are English footballers overpriced?

An econometric study of transfer fees and Transfermarkt valuations in Europe's top five leagues,
2016/17–2025/26.

📄 **Results in plain English: [RESULTS.md](RESULTS.md)**

## Question

English players are widely thought to cost more than comparable foreign players. This project tests that
claim two ways:

1. **Fees.** Do clubs in the Premier League, La Liga, Serie A, Bundesliga and Ligue 1 pay more for English
   players relative to their market value? And is any premium about **nationality**, the **league** (a
   Premier League buyer), or the **seller** (a club in the same league)?
2. **Valuations.** Is the Transfermarkt value of an English player under 30 higher than that of a foreign
   player **with the same playing record** at the same club?

**Answer in short:** English players look expensive on both measures, but because of where they play, not
their nationality. Within the same league or club, the English premium is about zero, including for young,
unproven players. Details are in [RESULTS.md](RESULTS.md).

Reference: Bell, A. R., Brooks, C. & Brooks, R. (2024). Are English football players overvalued?
*Applied Economics* 56(21), 2568–2584.

## Pipeline

Run the notebooks in order (each runs start to finish on a fresh kernel):

| Notebook | What it does |
|---|---|
| `01_build_transfers.ipynb` | Club–league–season table from matches played; transfer sample; variables; sanity checks; writes `data/clean/top5_transfers.csv` |
| `02_descriptives.ipynb` | Raw overpay and seller mix by buying league, English vs non-English |
| `03_main_models.ipynb` | Step-by-step fee regressions, league effect, same-league seller premium by league |
| `04_home_premium.ipynb` | Home-player fee premium (citizenship = buying league's country) in each league |
| `05_fee_robustness.ipynb` | Alternative samples and controls, by position, PL and non-PL buyers |
| `06_valuation_premium.ipynb` | Valuations: English vs foreign players under 30 with the same record up to the valuation date; age and experience splits; home test; Ngumoha and Dowman vs the model |

`notebooks/helpers.py` holds the shared paths, league list and regression helper. Every table is saved to
`outputs/tables/` and every chart to `outputs/figures/`, prefixed with its notebook number.

## Decisions

| Choice | Decision |
|---|---|
| Top five leagues | Transfermarkt IDs `GB1`, `ES1`, `IT1`, `L1`, `FR1`, checked against `competitions.csv` |
| A club's league | From the **domestic league matches it played that season** (`games.csv`), not Transfermarkt's fixed per-club label, which stays the same after promotion or relegation. Clubs in no top-five league that season, including second divisions, are "outside top five" |
| Season | July–June, labelled by start year (a January 2024 transfer belongs to 2023) |
| English | `country_of_citizenship == "England"` (Transfermarkt's first-listed citizenship) |
| Home national | Citizenship matches the league's country: England–GB1, Spain–ES1, Italy–IT1, Germany–L1, France–FR1 |
| Small cells | Cells with fewer than 30 observations are flagged and not interpreted |
| Standard errors | Clustered by player in every model; effects shown as 100 × (e^b − 1)% |

**Fees (notebooks 01–05)**

| Choice | Decision |
|---|---|
| Sample | Transfers 1 Jul 2016 – 30 Jun 2026; buyer in a top-five league that season; fee > 0; value at transfer > 0; birth date and position known. **4,294 transfers, 3,075 players, 199 English** |
| Outcome | Overpay = log(fee) − log(market value at transfer) |
| Seller type | Seller's league in the same season: same league / other top-five league / outside top five |
| Main model | English + age + age² + position + seller type + log(value) + season FE + buying-club FE |
| League effect | Buying-club FE absorb the league (no club moves between top-five leagues), so the league effect comes from a variant with a PL-buyer dummy instead of club FE (notebook 03) |
| Loans | No loan marker exists in the data. Robustness drops fees below 5% of value as a proxy |

**Valuations (notebook 06)**

| Choice | Decision |
|---|---|
| Sample | Every valuation 1 Jul 2016 – 30 Jun 2026 of a player **under 30** at a big-five club that season; **no minimum minutes**. **72,657 valuations, 9,440 players, 670 English** |
| Playing record | Up to each valuation date, from `appearances.csv` (covered competitions since July 2012): log career minutes; log minutes, appearances and G+A per 90 in the last 12 months; under-90-minutes dummy |
| Main model | log(value) on English + age + age² + record + position + season FE + club FE |

## Data

| | |
|---|---|
| Source | Transfermarkt datasets by dcaribou: https://github.com/dcaribou/transfermarkt-datasets (also on Kaggle as "player-scores", from the same pipeline) |
| Download URL | https://pub-e682421888d945d684bcae8890b0ec20.r2.dev/data/transfermarkt-datasets.zip |
| Downloaded | 2026-11-27 |
| Archive file dates | 2026-09-05 |
| SHA-256 of zip | `ae2270f7820e09329c423a12562f4494e237d0dc1a4624cff21df050e79d5a18` |
| Licence | CC0-1.0 (dataset repo); underlying data scraped from transfermarkt.co.uk |

**Coverage caveat:** the upstream pipeline stopped in mid-July 2026. Valuations run to about 2026-06-12
and appearances to 2026-06-28. The 2026/27 season is not covered.

Raw files are not tracked in git because of their size. To rebuild them:

```bash
curl -L -o data/raw/transfermarkt-datasets.zip https://pub-e682421888d945d684bcae8890b0ec20.r2.dev/data/transfermarkt-datasets.zip
unzip -o data/raw/transfermarkt-datasets.zip -d data/raw
```

## Layout

```
data/raw/          untouched downloads (git-ignored)
data/clean/        analysis-ready transfer table produced by notebook 01
notebooks/         notebooks 01-06, run in order, plus helpers.py
outputs/tables/    every result table, prefixed with its notebook number
outputs/figures/   every chart, prefixed with its notebook number
RESULTS.md         results in plain English
```

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
jupyter notebook
```
