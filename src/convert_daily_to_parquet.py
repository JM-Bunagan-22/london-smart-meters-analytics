"""
One-off utility: converts data/raw/daily_dataset.csv (as downloaded from
Kaggle, ~336MB) into data/raw/daily_dataset.parquet (~21MB) with compact
dtypes, dropped unused columns, and max-level brotli compression. Parquet
is much faster to load and far easier to upload anywhere with a file size
limit (GitHub's web upload UI caps at 25MB per file) than the raw CSV.

Run once, locally, before pushing/uploading your data:
    python src/convert_daily_to_parquet.py

After this runs, src/data_pipeline.py will automatically prefer the
Parquet file over the CSV if both are present. You can then upload just
daily_dataset.parquet (and skip the much larger CSV) if you're moving
the data to a cloud environment like Codespaces, or committing it to git.

Two space-saving trade-offs, both safe for this project's descriptive
analytics scope:
- energy_median and energy_std are dropped - nothing in src/aggregations.py
  or the dashboard uses them. Re-derive from the CSV if you need them later.
- Remaining energy columns are stored as float16 (tiny precision loss, max
  ~0.12 kWh error on values up to ~330 kWh - negligible for this use case).
  data_pipeline.py upcasts them back to float32 immediately after loading,
  so all downstream aggregation math (.mean(), .sum(), etc.) is unaffected.
"""

import logging

import pandas as pd

from src import config

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
logger = logging.getLogger(__name__)

# Columns dropped from the compact Parquet export - not used anywhere in
# src/aggregations.py or the dashboard. Kept in the original CSV if ever needed.
DROPPED_COLUMNS = ["energy_median", "energy_std"]


def convert():
    if not config.DAILY_DATASET_CSV.exists():
        raise FileNotFoundError(
            f"{config.DAILY_DATASET_CSV} not found. "
            "Download daily_dataset.csv from Kaggle and place it in data/raw/ first."
        )

    logger.info(f"Reading {config.DAILY_DATASET_CSV.name}...")
    initial_dtype_map = {
        "LCLid": "category",
        "energy_median": "float32",
        "energy_mean": "float32",
        "energy_max": "float32",
        "energy_count": "float32",
        "energy_std": "float32",
        "energy_sum": "float32",
        "energy_min": "float32",
    }
    df = pd.read_csv(config.DAILY_DATASET_CSV, dtype=initial_dtype_map)
    df["day"] = pd.to_datetime(df["day"])

    logger.info(f"Loaded {len(df):,} rows. Dropping unused columns: {DROPPED_COLUMNS}...")
    df = df.drop(columns=[c for c in DROPPED_COLUMNS if c in df.columns])

    logger.info("Downcasting for compact storage...")
    # energy_count is a small integer (readings per day, max ~48) - fits in uint8
    df["energy_count"] = df["energy_count"].fillna(0).astype("uint8")
    # remaining kWh columns: float16 is plenty of precision for descriptive analytics
    float_cols = [c for c in ["energy_mean", "energy_max", "energy_sum", "energy_min"] if c in df.columns]
    for col in float_cols:
        df[col] = df[col].astype("float16")

    logger.info(f"Writing {config.DAILY_DATASET_PARQUET.name} (brotli, max compression)...")
    df.to_parquet(config.DAILY_DATASET_PARQUET, index=False, compression="brotli", compression_level=11)

    csv_mb = config.DAILY_DATASET_CSV.stat().st_size / 1_000_000
    parquet_mb = config.DAILY_DATASET_PARQUET.stat().st_size / 1_000_000
    reduction_pct = (1 - parquet_mb / csv_mb) * 100
    logger.info(f"Done. {csv_mb:.0f}MB CSV -> {parquet_mb:.0f}MB Parquet ({reduction_pct:.0f}% smaller).")
    logger.info("You can now delete or skip uploading the CSV - the pipeline prefers the Parquet file.")


if __name__ == "__main__":
    convert()
