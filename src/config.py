"""
Central configuration: file paths and analysis constants.
Import from here instead of hardcoding paths in notebooks / dashboard code.

Raw files are flat CSVs directly under data/raw/ (as provided from Kaggle),
matching the "Smart meters in London" dataset's daily-level export:
    daily_dataset.csv
    informations_households.csv
    acorn_details.csv
    weather_daily_darksky.csv
    weather_hourly_darksky.csv
    uk_bank_holidays.csv
"""

import os
from pathlib import Path

# --- Directories -------------------------------------------------------
ROOT_DIR = Path(__file__).resolve().parent.parent

RAW_DATA_DIR = ROOT_DIR / "data" / "raw"
INTERIM_DATA_DIR = ROOT_DIR / "data" / "interim"
PROCESSED_DATA_DIR = ROOT_DIR / "data" / "processed"

# --- Raw file locations (flat files, no subfolders) --------------------
# daily_dataset can be provided as either CSV (as downloaded from Kaggle) or
# a pre-converted Parquet file (much smaller/faster - see convert_daily_to_parquet.py).
# The pipeline prefers the Parquet version if both are present.
DAILY_DATASET_CSV = RAW_DATA_DIR / "daily_dataset.csv"
DAILY_DATASET_PARQUET = RAW_DATA_DIR / "daily_dataset.parquet"
HOUSEHOLD_INFO_FILE = RAW_DATA_DIR / "informations_households.csv"
ACORN_DETAILS_FILE = RAW_DATA_DIR / "acorn_details.csv"
WEATHER_DAILY_FILE = RAW_DATA_DIR / "weather_daily_darksky.csv"
WEATHER_HOURLY_FILE = RAW_DATA_DIR / "weather_hourly_darksky.csv"
BANK_HOLIDAYS_FILE = RAW_DATA_DIR / "uk_bank_holidays.csv"

# --- Processed output files --------------------------------------------
DAILY_SUMMARY_FILE = PROCESSED_DATA_DIR / "daily_summary.parquet"
HOUSEHOLD_METADATA_FILE = PROCESSED_DATA_DIR / "household_metadata.parquet"

# --- Analysis constants -------------------------------------------------
# Standard vs time-of-use tariff labels as they appear in informations_households.csv
TARIFF_STANDARD = "Std"
TARIFF_TOU = "ToU"

# Weekday ordering for consistent chart axes
WEEKDAY_ORDER = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]

# Weather column used for the temperature-correlation chart
TEMPERATURE_COLUMN = "temperatureHigh"

# Dashboard defaults
# Debug mode enables Dash's interactive debugger/reloader - keep it on for local
# development but off in any deployed environment (set DASH_DEBUG=false).
DEFAULT_PORT = int(os.environ.get("DASH_PORT", 8050))
DEFAULT_DEBUG = os.environ.get("DASH_DEBUG", "true").strip().lower() not in ("false", "0", "no")
