"""Shared helpers for notebooks 01-06.

Kept small on purpose: paths, colours, the regression call and the % conversion that every
notebook uses. Each notebook still runs on its own, from start to finish, on a fresh kernel.
"""
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

RAW = Path("../data/raw")
CLEAN = Path("../data/clean")
TAB = Path("../outputs/tables")
FIG = Path("../outputs/figures")

# Top-five leagues: Transfermarkt competition id -> (short name, country whose citizens are "home" players)
LEAGUES = {"GB1": ("Premier League", "England"), "ES1": ("La Liga", "Spain"), "IT1": ("Serie A", "Italy"),
           "L1": ("Bundesliga", "Germany"), "FR1": ("Ligue 1", "France")}
LEAGUE_ORDER = list(LEAGUES)

MIN_CELL = 30  # cells with fewer observations are flagged and not interpreted


def pct(b):
    """Log-point coefficient -> percentage effect: 100 * (e^b - 1)."""
    return 100 * (np.exp(b) - 1)


def stars(p):
    return "***" if p < 0.01 else "**" if p < 0.05 else "*" if p < 0.1 else ""


def fit(formula, data):
    """OLS with standard errors clustered by player (some players are transferred more than once)."""
    return smf.ols(formula, data=data).fit(cov_type="cluster", cov_kwds={"groups": data["player_id"]})


def effect_row(model, term, label=None, data=None):
    """One summary row for a coefficient: b, se, % effect with 95% CI, p-value, N (and English N if data given)."""
    b, se = model.params[term], model.bse[term]
    lo, hi = model.conf_int().loc[term]
    row = {"estimate": label or term, "b": b, "se": se, "effect_%": pct(b), "ci_low_%": pct(lo),
           "ci_high_%": pct(hi), "p_value": model.pvalues[term], "N": int(model.nobs)}
    if data is not None and "english" in data:
        row["N_english"] = int(data["english"].sum())
    return row


def load_transfers():
    """The analysis table written by notebook 01."""
    t = pd.read_csv(CLEAN / "top5_transfers.csv", parse_dates=["transfer_date"])
    t["buying_league"] = pd.Categorical(t.buying_league, LEAGUE_ORDER)
    t["seller_type"] = pd.Categorical(t.seller_type, ["outside top five", "other top five", "same league"])
    t["position"] = pd.Categorical(t.position, ["GK", "DEF", "MID", "FWD"])
    return t
