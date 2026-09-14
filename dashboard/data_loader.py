"""
Cached access to the processed Parquet tables.

layout.py needs these once at startup (to populate filter options) and
callbacks.py re-reads them on every filter change; without caching, the
multi-megabyte daily_summary table would be loaded from disk on every
single callback invocation. lru_cache keeps one copy in memory per process.
"""

from functools import lru_cache

import pandas as pd

from src import config


@lru_cache(maxsize=None)
def _read_parquet_cached(path_str: str) -> pd.DataFrame:
    try:
        return pd.read_parquet(path_str)
    except FileNotFoundError:
        return pd.DataFrame()


def load_daily_summary() -> pd.DataFrame:
    """Return an empty DataFrame instead of crashing if the pipeline hasn't run yet."""
    return _read_parquet_cached(str(config.DAILY_SUMMARY_FILE))


def load_household_metadata() -> pd.DataFrame:
    return _read_parquet_cached(str(config.HOUSEHOLD_METADATA_FILE))
