"""
Reusable aggregation / metric functions.
Used by both the exploratory notebooks and the dashboard callbacks,
so the logic only lives in one place.

All functions operate on the merged `daily_summary` table (one row per
household per day) unless noted otherwise.
"""

import pandas as pd

from src import config


# --- Filters -------------------------------------------------------------

def filter_by_acorn(df: pd.DataFrame, acorn_groups: list) -> pd.DataFrame:
    if not acorn_groups:
        return df
    return df[df["Acorn_grouped"].isin(acorn_groups)]


def filter_by_tariff(df: pd.DataFrame, tariffs: list) -> pd.DataFrame:
    if not tariffs:
        return df
    return df[df["stdorToU"].isin(tariffs)]


def filter_by_date(df: pd.DataFrame, start_date, end_date, date_col: str = "day") -> pd.DataFrame:
    if start_date is None or end_date is None:
        return df
    mask = (df[date_col] >= pd.to_datetime(start_date)) & (df[date_col] <= pd.to_datetime(end_date))
    return df[mask]


# --- KPIs ------------------------------------------------------------------

def total_households(df: pd.DataFrame) -> int:
    return df["LCLid"].nunique()


def avg_daily_consumption(df: pd.DataFrame) -> float:
    """Average per-household daily consumption in kWh."""
    return df["energy_sum"].mean()


def date_range(df: pd.DataFrame) -> tuple:
    return df["day"].min(), df["day"].max()


def holiday_vs_regular_gap_pct(df: pd.DataFrame) -> float:
    """% difference in average consumption on holidays vs. regular (non-holiday) days."""
    holiday_avg = df.loc[df["is_holiday"], "energy_sum"].mean()
    regular_avg = df.loc[~df["is_holiday"], "energy_sum"].mean()
    if not regular_avg or regular_avg != regular_avg:  # NaN guard
        return float("nan")
    return (holiday_avg - regular_avg) / regular_avg * 100


# --- Chart data builders ----------------------------------------------------

def daily_trend(df: pd.DataFrame, freq: str = "W") -> pd.DataFrame:
    """
    Average daily consumption over time, resampled to reduce noise.
    freq: pandas offset alias, e.g. 'D' (daily), 'W' (weekly), 'M' (monthly).
    """
    ts = df.groupby("day", as_index=False)["energy_sum"].mean()
    ts = ts.set_index("day").resample(freq)["energy_sum"].mean().reset_index()
    return ts


def daily_trend_by_acorn(df: pd.DataFrame, freq: str = "W") -> pd.DataFrame:
    """Same as daily_trend but split by ACORN group, for a multi-line chart."""
    ts = df.groupby(["day", "Acorn_grouped"], as_index=False)["energy_sum"].mean()
    ts = (
        ts.set_index("day")
        .groupby("Acorn_grouped")["energy_sum"]
        .resample(freq)
        .mean()
        .reset_index()
    )
    return ts


def day_type_pattern(df: pd.DataFrame) -> pd.DataFrame:
    """Average consumption by day type (Weekday / Weekend / Holiday)."""
    order = ["Weekday", "Weekend", "Holiday"]
    result = df.groupby("day_type", as_index=False)["energy_sum"].mean()
    result["day_type"] = pd.Categorical(result["day_type"], categories=order, ordered=True)
    return result.sort_values("day_type")


def weekday_pattern(df: pd.DataFrame) -> pd.DataFrame:
    """Average consumption by day of week."""
    result = df.groupby("day_of_week", as_index=False)["energy_sum"].mean()
    result["day_of_week"] = pd.Categorical(result["day_of_week"], categories=config.WEEKDAY_ORDER, ordered=True)
    return result.sort_values("day_of_week")


def heatmap_matrix(df: pd.DataFrame) -> pd.DataFrame:
    """Week-of-year x day-of-week average consumption, pivoted for a heatmap."""
    d = df.copy()
    d["week"] = d["day"].dt.isocalendar().week
    pivot = d.pivot_table(index="week", columns="day_of_week", values="energy_sum", aggfunc="mean")
    return pivot.reindex(columns=[c for c in config.WEEKDAY_ORDER if c in pivot.columns])


def segment_comparison(df: pd.DataFrame, group_col: str = "Acorn_grouped") -> pd.DataFrame:
    """Distribution of daily consumption per segment, for box/violin plots."""
    return df[[group_col, "energy_sum"]].dropna()


def weather_correlation_data(df: pd.DataFrame, temp_col: str = None) -> pd.DataFrame:
    """Daily average consumption vs. daily temperature, one row per day."""
    temp_col = temp_col or config.TEMPERATURE_COLUMN
    daily_agg = df.groupby("day", as_index=False)["energy_sum"].mean()
    if temp_col in df.columns:
        temp_by_day = df.groupby("day", as_index=False)[temp_col].mean()
        daily_agg = daily_agg.merge(temp_by_day, on="day", how="left")
    return daily_agg
