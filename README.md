# London Smart Meters — Descriptive Analytics Dashboard

An end-to-end descriptive analytics project built on the [Smart Meters in London](https://www.kaggle.com/datasets/jeanmidev/smart-meters-in-london) dataset. The project cleans and aggregates **daily** electricity consumption data from ~5,566 London households (part of the UK Power Networks–led Low Carbon London trial) and presents it through an interactive Dash dashboard.

**Focus:** descriptive analytics only — consumption trends, day-of-week / holiday patterns, socio-demographic segmentation, and weather correlation. No forecasting/ML in this version.

![Dashboard Screenshot](reports/figures/dashboard_screenshot.png)

![Dashboard Screenshot](reports/figures/dashboard_screenshot_2.png)

![Dashboard Screenshot](reports/figures/dashboard_screenshot_3.png)

---

## Dataset

- **Source:** Kaggle — [jeanmidev/smart-meters-in-london](https://www.kaggle.com/datasets/jeanmidev/smart-meters-in-london)
- **Coverage:** 5,566 households, **daily** kWh readings, Nov 2011 – Feb 2014
- **Granularity note:** this repo uses the **daily** aggregate file only, not the half-hourly block files. All analysis is at day-level resolution.

### Raw files this project expects in `data/raw/`

| File | Description |
|---|---|
| `daily_dataset.parquet` **(recommended)** or `daily_dataset.csv` | One row per household per day. The Parquet version keeps `energy_sum`, `energy_mean`, `energy_max`, `energy_min`, `energy_count` (drops `energy_median`/`energy_std`, which nothing in this project uses) and is ~21MB vs. ~336MB for the CSV — small enough for GitHub's web upload limit (25MB). |
| `informations_households.csv` | Household metadata: `LCLid`, `stdorToU` (tariff type), `Acorn`, `Acorn_grouped`, `file` |
| `acorn_details.csv` | ACORN socio-demographic category reference table |
| `weather_daily_darksky.csv` | Daily weather (Dark Sky API) — `time`, `temperatureHigh`, `temperatureLow`, `humidity`, `windSpeed`, etc. |
| `weather_hourly_darksky.csv` | Hourly weather (not used by the current pipeline, kept for future extension) |
| `uk_bank_holidays.csv` | UK bank holiday dates — used to flag holiday vs. regular days |
| `darksky_parameters_documentation.html` | Reference doc for weather field definitions (not loaded by the pipeline) |

Raw data is **not included in git** (see `.gitignore`) — download it from Kaggle and drop the files into `data/raw/`.

**Converting the CSV to Parquet:** if you only have `daily_dataset.csv` from Kaggle, convert it once with:
```bash
python src/convert_daily_to_parquet.py
```
This reads `data/raw/daily_dataset.csv` and writes `data/raw/daily_dataset.parquet` alongside it (~21MB). Useful when moving the dataset to a cloud environment like GitHub Codespaces, or uploading it through the GitHub web UI (25MB limit) — upload the Parquet file instead and skip the CSV entirely.

---

## Project Structure

```
london-smart-meters-analytics/
├── data/                   # raw (gitignored) → interim → processed
├── notebooks/               # exploratory analysis, step by step
├── src/                     # reusable data pipeline + aggregation functions
├── dashboard/                # Dash app (app, layout, callbacks, components)
├── reports/figures/          # exported charts for documentation
└── tests/                    # unit tests for aggregation logic
```

---

## Dashboard Features

- **KPI summary** — households covered, average daily consumption, date range, % holiday-vs-regular consumption gap
- **Daily trend view** — average daily consumption over time, filterable by ACORN group
- **Day-of-week / holiday pattern** — average consumption by weekday, weekend, and UK bank holidays
- **Segment comparison** — consumption distribution across ACORN groups and tariff types
- **Weather correlation** — daily consumption vs. daily temperature
- **Consumption heatmap** — week-of-year x day-of-week intensity map
- **Global filters** — date range, ACORN group, tariff type

---

## Setup

### 1. Clone and create a virtual environment
```bash
git clone https://github.com/<your-username>/london-smart-meters-analytics.git
cd london-smart-meters-analytics
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Add the dataset
Download the files listed above from Kaggle and place them directly in `data/raw/` (flat, no subfolders needed). Use `daily_dataset.parquet` if you have it (recommended), otherwise `daily_dataset.csv` works too:
```
data/raw/daily_dataset.parquet    # or daily_dataset.csv
data/raw/informations_households.csv
data/raw/acorn_details.csv
data/raw/weather_daily_darksky.csv
data/raw/weather_hourly_darksky.csv
data/raw/uk_bank_holidays.csv
```

### 3. Run the data pipeline
```bash
python src/data_pipeline.py
```
This cleans and merges the raw files and writes `data/processed/daily_summary.parquet` and `data/processed/household_metadata.parquet`.

### 4. Launch the dashboard
```bash
python dashboard/app.py
```
Then open `http://127.0.0.1:8050` in your browser.

---

## Tech Stack

- **Python** — pandas, numpy
- **Dash + Plotly + dash-bootstrap-components** — interactive dashboard
- **Parquet (pyarrow)** — fast intermediate storage for processed tables

---

## Notebooks (exploration trail)

1. `01_data_understanding.ipynb` — schema, missingness, ACORN groups, date coverage
2. `02_cleaning_and_merge.ipynb` — join daily readings + household + weather + bank holidays
3. `03_descriptive_eda.ipynb` — distributions, seasonality, weekday/weekend/holiday patterns
4. `04_segment_profiling.ipynb` — consumption profiles by ACORN group and tariff

---

## Attribution

Data originally published by UK Power Networks (Low Carbon London project), refactored and hosted on Kaggle by Jean-Michel D. Licensed under Creative Commons Attribution — see the Kaggle dataset page for full terms.

## Author

Built by [Your Name] — Data Analytics, MERALCO. Portfolio project applying utility-sector analytics skills (load profiling, segmentation, time-series methods) to a public dataset.
