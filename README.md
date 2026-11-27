# econball-research

Econometric studies of football player market values.

## Study 1 — English player premium

**Question:** Do English players carry a market-value premium on Transfermarkt after
controlling for age, position, performance, club and season?

Status: exploration done (`notebooks/01_explore.ipynb`). Sample decisions made
(below). Next: obtain match ratings.

### Sample decisions (decided 2026-11-28)

| Choice | Decision |
|---|---|
| Who is a PL player | Has at least one Transfermarkt valuation recorded while at a Premier League club (`player_club_domestic_competition_id == "GB1"`) |
| Age | Aged 30 or under at the valuation date |
| Who is English | `country_of_citizenship == "England"` (Transfermarkt's first-listed citizenship; birthplace ignored) |
| Unit of observation | Player-season: average of that season's valuations (fall back to last valuation if averaging isn't possible) |
| Seasons | 2012/13 onward, matching the coverage of `appearances` |
| Performance controls | Average match rating (SofaScore or a similar source) as the main measure, plus minutes and goals + assists |

Season = the year a season starts (Aug 2023–May 2024 → 2023).

### Planned model (draft)

log(average market value) for player *i* in season *t* =
English dummy + age + age² + performance (rating, minutes, goals + assists)
+ position fixed effects + club fixed effects + season fixed effects + error

- **age²** captures the rise-then-fall shape of value over a career.
- **Position fixed effects** compare players only within their position, so defenders aren't
  judged on goals against strikers.
- The coefficient on English, *b*, gives the premium: about 100 × (e^b − 1) %.

### Open issues
- No downloadable historical archive of SofaScore/WhoScored ratings exists. They would have
  to be scraped and matched to Transfermarkt player IDs by name and date of birth.
  Check the source's terms of use before scraping.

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
