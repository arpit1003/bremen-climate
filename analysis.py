"""SQL access and trend statistics."""

import re
import sqlite3
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

HERE = Path(__file__).parent


def database(df=None):
    """In-memory SQLite database with one table, daily."""
    if df is None:
        df = pd.read_csv(HERE / "data" / "bremen_daily.csv.gz")
    con = sqlite3.connect(":memory:")
    df.to_sql("daily", con, index=False)
    return con


def queries():
    """Read the named queries from queries.sql."""
    text = (HERE / "queries.sql").read_text(encoding="utf-8")
    parts = re.split(r"^-- name: (\w+)\s*$", text, flags=re.M)[1:]
    return dict(zip(parts[::2], parts[1::2]))


def run(con, name):
    """Result of one named query as a DataFrame."""
    return pd.read_sql_query(queries()[name], con)


def slope(x, y):
    """Least-squares slope. y may hold one series per row."""
    x = x - x.mean()
    return (y - y.mean(-1, keepdims=True)) @ x / (x @ x)


def trend(year, y, block=5, n=5000, seed=0):
    """Change per decade with a 95% interval from a moving-block residual bootstrap.

    Resampling blocks of years keeps short-term dependence between neighbouring years.
    """
    year, y = np.asarray(year, float), np.asarray(y, float)
    b = slope(year, y)
    fit = y.mean() + b * (year - year.mean())
    res = y - fit
    rng = np.random.default_rng(seed)
    count = -(-len(y) // block)
    starts = rng.integers(0, len(y) - block + 1, (n, count))
    idx = (starts[:, :, None] + np.arange(block)).reshape(n, -1)[:, :len(y)]
    lo, hi = np.percentile(slope(year, fit + res[idx]), [2.5, 97.5])
    return 10 * b, 10 * lo, 10 * hi


def period_test(before, after):
    """Difference in means and the p-value of a two-sided Mann-Whitney U test."""
    p = stats.mannwhitneyu(after, before, alternative="two-sided").pvalue
    return float(np.mean(after) - np.mean(before)), float(p)


def holm(p):
    """Holm correction for testing several indicators at once."""
    p = np.asarray(p, float)
    order = np.argsort(p)
    adjusted = np.maximum.accumulate(p[order] * np.arange(len(p), 0, -1))
    out = np.empty(len(p))
    out[order] = np.minimum(adjusted, 1)
    return out
