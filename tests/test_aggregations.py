"""
Basic unit tests for src/aggregations.py.
Run with: pytest tests/
"""

import sys
from pathlib import Path

import pandas as pd
import pytest

sys.path.append(str(Path(__file__).resolve().parent.parent))

from src import aggregations as agg


@pytest.fixture
def sample_daily_df():
    days = pd.to_datetime(
        ["2013-01-01", "2013-01-02", "2013-01-05", "2013-01-06", "2013-12-25"]
    )  # Tue, Wed, Sat, Sun, Christmas (Wed)
    return pd.DataFrame(
        {
            "LCLid": ["MAC001", "MAC001", "MAC002", "MAC002", "MAC001"],
            "day": days,
            "energy_sum": [10.0, 12.0, 8.0, 9.0, 20.0],
            "Acorn_grouped": ["Affluent", "Affluent", "Comfortable", "Comfortable", "Affluent"],
            "stdorToU": ["Std", "Std", "ToU", "ToU", "Std"],
            "day_of_week": ["Tuesday", "Wednesday", "Saturday", "Sunday", "Wednesday"],
            "is_weekend": [False, False, True, True, False],
            "is_holiday": [False, False, False, False, True],
            "day_type": ["Weekday", "Weekday", "Weekend", "Weekend", "Holiday"],
            "temperatureHigh": [5.0, 6.0, 7.0, 8.0, 2.0],
        }
    )


def test_total_households(sample_daily_df):
    assert agg.total_households(sample_daily_df) == 2


def test_avg_daily_consumption(sample_daily_df):
    expected = sample_daily_df["energy_sum"].mean()
    assert agg.avg_daily_consumption(sample_daily_df) == expected


def test_date_range(sample_daily_df):
    dmin, dmax = agg.date_range(sample_daily_df)
    assert dmin == pd.Timestamp("2013-01-01")
    assert dmax == pd.Timestamp("2013-12-25")


def test_filter_by_acorn(sample_daily_df):
    filtered = agg.filter_by_acorn(sample_daily_df, ["Affluent"])
    assert (filtered["Acorn_grouped"] == "Affluent").all()
    assert len(filtered) == 3


def test_filter_by_acorn_empty_list_returns_all(sample_daily_df):
    filtered = agg.filter_by_acorn(sample_daily_df, [])
    assert len(filtered) == len(sample_daily_df)


def test_filter_by_tariff(sample_daily_df):
    filtered = agg.filter_by_tariff(sample_daily_df, ["ToU"])
    assert (filtered["stdorToU"] == "ToU").all()
    assert len(filtered) == 2


def test_holiday_vs_regular_gap_pct(sample_daily_df):
    gap = agg.holiday_vs_regular_gap_pct(sample_daily_df)
    regular_avg = sample_daily_df.loc[~sample_daily_df["is_holiday"], "energy_sum"].mean()
    expected = (20.0 - regular_avg) / regular_avg * 100
    assert gap == pytest.approx(expected)


def test_day_type_pattern_has_all_types(sample_daily_df):
    result = agg.day_type_pattern(sample_daily_df)
    assert set(result["day_type"].astype(str)) == {"Weekday", "Weekend", "Holiday"}


def test_weekday_pattern_sorted(sample_daily_df):
    result = agg.weekday_pattern(sample_daily_df)
    days_present = result["day_of_week"].astype(str).tolist()
    # Should be in WEEKDAY_ORDER sequence, not input order
    assert days_present == sorted(days_present, key=lambda d: agg.config.WEEKDAY_ORDER.index(d))


def test_weather_correlation_data_includes_temp_column(sample_daily_df):
    result = agg.weather_correlation_data(sample_daily_df, temp_col="temperatureHigh")
    assert "temperatureHigh" in result.columns
    assert len(result) == sample_daily_df["day"].nunique()
