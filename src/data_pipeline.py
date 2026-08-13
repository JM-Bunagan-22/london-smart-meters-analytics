"""
Data pipeline: reads the raw daily-level Kaggle files, cleans them, merges
household metadata + weather + UK bank holidays, and writes processed
tables to data/processed/ for the dashboard to consume.

Run directly:
    python src/data_pipeline.py

This script is intentionally verbose / step-by-step so it doubles as
documentation of the cleaning logic (mirrors notebooks/02_cleaning_and_merge.ipynb).
"""

import logging
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.append(str(Path(__file__).resolve().parent.parent))

from src import config

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
logger = logging.getLogger(__name__)


def load_household_metadata() -> pd.DataFrame:
    """Load household-level metadata: ACORN group, tariff type, block file."""
    logger.info("Loading household metadata...")
    df = pd.read_csv(config.HOUSEHOLD_INFO_FILE)
    df.columns = [c.strip() for c in df.columns]
    return df


def load_daily_readings() -> pd.DataFrame:
    """
    Load daily meter readings (one row per household per day).
    Prefers daily_dataset.parquet (smaller/faster) if present, otherwise
    falls back to daily_dataset.csv as downloaded from Kaggle.
    """
    if config.DAILY_DATASET_PARQUET.exists():
        logger.info(f"Loading daily meter readings from {config.DAILY_DATASET_PARQUET.name}...")
        daily = pd.read_parquet(config.DAILY_DATASET_PARQUET)
        daily["day"] = pd.to_datetime(daily["day"])
        # The parquet file stores energy columns as float16 purely to keep the file
        # small on disk. float16 overflows during in-memory aggregation (e.g. summing
        # millions of rows exceeds its ~65,504 max), so upcast to float32 right after
        # loading - this costs a bit of RAM but keeps all downstream math correct.
        float_cols = ["energy_median", "energy_mean", "energy_max", "energy_std", "energy_sum", "energy_min"]
        for col in float_cols:
            if col in daily.columns and daily[col].dtype == "float16":
                daily[col] = daily[col].astype("float32")
    elif config.DAILY_DATASET_CSV.exists():
        logger.info(f"Loading daily meter readings from {config.DAILY_DATASET_CSV.name}...")
        numeric_cols = ["energy_median", "energy_mean", "energy_max", "energy_std", "energy_sum", "energy_min"]
        dtype_map = {col: "float32" for col in numeric_cols}
        dtype_map["energy_count"] = "float32"
        dtype_map["LCLid"] = "category"
        daily = pd.read_csv(config.DAILY_DATASET_CSV, dtype=dtype_map)
        daily["day"] = pd.to_datetime(daily["day"])
    else:
        raise FileNotFoundError(
            f"Neither {config.DAILY_DATASET_PARQUET.name} nor {config.DAILY_DATASET_CSV.name} "
            f"found in {config.RAW_DATA_DIR}. Add one of them (Parquet is recommended - smaller "
            "and faster to load)."
        )

    daily = daily.dropna(subset=["energy_sum"])
    return daily


def load_weather_daily() -> pd.DataFrame:
    """Load daily weather and normalize the date column to `day`."""
    logger.info("Loading daily weather data...")
    weather = pd.read_csv(config.WEATHER_DAILY_FILE)
    weather["day"] = pd.to_datetime(weather["time"]).dt.normalize()
    return weather


def load_bank_holidays() -> pd.DataFrame:
    """Load UK bank holidays and return a lookup of holiday dates."""
    logger.info("Loading UK bank holidays...")
    holidays = pd.read_csv(config.BANK_HOLIDAYS_FILE)
    date_col = holidays.columns[0]  # "Bank holidays"
    holidays["day"] = pd.to_datetime(holidays[date_col]).dt.normalize()
    return holidays[["day"]].assign(is_holiday=True)


def build_daily_summary(
    daily: pd.DataFrame,
    households: pd.DataFrame,
    weather: pd.DataFrame,
    holidays: pd.DataFrame,
) -> pd.DataFrame:
    """Merge daily consumption with household metadata, weather, and holiday flags."""
    logger.info("Building daily_summary table...")

    # Keep only the weather columns actually used downstream to limit merge width/memory.
    weather_cols = ["day", config.TEMPERATURE_COLUMN, "temperatureLow", "humidity", "windSpeed"]
    weather_slim = weather[[c for c in weather_cols if c in weather.columns]]

    merged = daily.merge(households, on="LCLid", how="left")
    merged = merged.merge(weather_slim, on="day", how="left")
    merged = merged.merge(holidays, on="day", how="left")
    merged["is_holiday"] = merged["is_holiday"].fillna(False).astype(bool)
    merged["is_weekend"] = (merged["day"].dt.dayofweek >= 5).astype(bool)
    merged["day_of_week"] = merged["day"].dt.day_name().astype("category")
    merged["month"] = merged["day"].dt.to_period("M").astype(str)

    # Vectorized day-type label (Weekday / Weekend / Holiday) - avoids a slow,
    # memory-heavy row-wise .apply() over millions of rows.
    merged["day_type"] = np.select(
        [merged["is_holiday"], merged["is_weekend"]],
        ["Holiday", "Weekend"],
        default="Weekday",
    )
    merged["day_type"] = merged["day_type"].astype("category")

    for col in ["Acorn_grouped", "Acorn", "stdorToU"]:
        if col in merged.columns:
            merged[col] = merged[col].astype("category")

    return merged


def run_pipeline():
    config.PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)

    households = load_household_metadata()
    daily = load_daily_readings()
    weather = load_weather_daily()
    holidays = load_bank_holidays()

    daily_summary = build_daily_summary(daily, households, weather, holidays)
    daily_summary.to_parquet(config.DAILY_SUMMARY_FILE, index=False)
    logger.info(f"Wrote {config.DAILY_SUMMARY_FILE} ({len(daily_summary):,} rows)")

    households.to_parquet(config.HOUSEHOLD_METADATA_FILE, index=False)
    logger.info(f"Wrote {config.HOUSEHOLD_METADATA_FILE} ({len(households):,} rows)")

    logger.info("Pipeline complete.")


if __name__ == "__main__":
    run_pipeline()
