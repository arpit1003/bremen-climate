import numpy as np
import pandas as pd
import pytest

from analysis import database, holm, run, trend


def days(start, t_max):
    d = pd.date_range(start, periods=len(t_max)).strftime("%Y-%m-%d")
    return pd.DataFrame({"date": d, "t_mean": 10.0, "t_max": t_max, "t_min": 1.0, "rain": 0.0})


def test_hot_spell_query_finds_longest_run():
    con = database(days("2000-07-01", [31, 32, 20, 30, 30, 30, 29]))
    top = run(con, "longest_hot_spells").iloc[0]
    assert (top.first_day, top.last_day, top.days) == ("2000-07-04", "2000-07-06", 3)


def test_yearly_query_drops_incomplete_years():
    df = pd.concat([days("2001-01-01", [26.0] * 365), days("2002-01-01", [26.0] * 100)])
    out = run(database(df), "yearly")
    assert out.year.tolist() == [2001] and out.summer_days.tolist() == [365]


def test_real_data_sql_matches_pandas():
    con = database()
    df = pd.read_sql_query("SELECT * FROM daily WHERE date LIKE '2018-%'", con)
    row = run(con, "yearly").set_index("year").loc[2018]
    assert row.hot_days == (df.t_max >= 30).sum()
    assert row.mean_temp == pytest.approx(df.t_mean.mean())


def test_no_gaps_since_1950():
    df = pd.read_sql_query("SELECT * FROM daily WHERE date >= '1950-01-01'", database())
    assert (pd.to_datetime(df.date).diff().dropna() == pd.Timedelta(days=1)).all()


def test_trend_recovers_known_slope():
    year = np.arange(1950, 2026)
    y = 0.03 * year + np.random.default_rng(1).normal(0, 0.5, len(year))
    b, lo, hi = trend(year, y)
    assert lo < 0.3 < hi and lo < b < hi


def test_holm_example():
    assert holm([0.01, 0.04, 0.03]) == pytest.approx([0.03, 0.06, 0.06])
