"""
Defines the page layout: header, global filter bar, KPI row, and tabbed
chart sections. Chart figures are built in callbacks.py / dashboard/components/.
"""

import pandas as pd
from dash import dcc, html
import dash_bootstrap_components as dbc

from src import config


def _safe_read_parquet(path):
    """Return an empty DataFrame instead of crashing if the pipeline hasn't run yet."""
    try:
        return pd.read_parquet(path)
    except FileNotFoundError:
        return pd.DataFrame()


def _get_filter_options():
    households = _safe_read_parquet(config.HOUSEHOLD_METADATA_FILE)
    daily = _safe_read_parquet(config.DAILY_SUMMARY_FILE)

    acorn_options = (
        sorted(households["Acorn_grouped"].dropna().unique().tolist())
        if "Acorn_grouped" in households.columns
        else []
    )
    tariff_options = (
        sorted(households["stdorToU"].dropna().unique().tolist())
        if "stdorToU" in households.columns
        else []
    )
    min_date = daily["day"].min() if "day" in daily.columns and not daily.empty else None
    max_date = daily["day"].max() if "day" in daily.columns and not daily.empty else None

    return acorn_options, tariff_options, min_date, max_date


def build_filter_bar():
    acorn_options, tariff_options, min_date, max_date = _get_filter_options()

    return dbc.Card(
        dbc.CardBody(
            dbc.Row(
                [
                    dbc.Col(
                        [
                            html.Label("ACORN Group", className="fw-bold small"),
                            dcc.Dropdown(
                                id="filter-acorn",
                                options=[{"label": a, "value": a} for a in acorn_options],
                                multi=True,
                                placeholder="All groups",
                            ),
                        ],
                        md=4,
                    ),
                    dbc.Col(
                        [
                            html.Label("Tariff Type", className="fw-bold small"),
                            dcc.Dropdown(
                                id="filter-tariff",
                                options=[{"label": t, "value": t} for t in tariff_options],
                                multi=True,
                                placeholder="All tariffs",
                            ),
                        ],
                        md=4,
                    ),
                    dbc.Col(
                        [
                            html.Label("Date Range", className="fw-bold small"),
                            dcc.DatePickerRange(
                                id="filter-date-range",
                                min_date_allowed=min_date,
                                max_date_allowed=max_date,
                                start_date=min_date,
                                end_date=max_date,
                            ),
                        ],
                        md=4,
                    ),
                ]
            )
        ),
        className="mb-3",
    )


def build_kpi_row():
    """Placeholder KPI cards - values filled in by a callback."""
    kpi_ids = ["kpi-households", "kpi-avg-daily", "kpi-date-range", "kpi-holiday-gap"]
    kpi_labels = ["Households", "Avg Daily Consumption (kWh)", "Date Range Covered", "Holiday vs. Regular Day Gap"]

    cards = []
    for kpi_id, label in zip(kpi_ids, kpi_labels):
        cards.append(
            dbc.Col(
                dbc.Card(
                    dbc.CardBody(
                        [
                            html.H6(label, className="text-muted small"),
                            html.H3(id=kpi_id, children="—"),
                        ]
                    )
                ),
                md=3,
            )
        )
    return dbc.Row(cards, className="mb-3")


def build_layout():
    return dbc.Container(
        [
            html.H2("London Smart Meters — Descriptive Analytics", className="mt-4 mb-1"),
            html.P(
                "Daily household electricity consumption, segmentation, and weather patterns "
                "(Low Carbon London trial, 2011–2014).",
                className="text-muted",
            ),
            build_filter_bar(),
            build_kpi_row(),
            dbc.Tabs(
                [
                    dbc.Tab(label="Daily Trend", tab_id="tab-trend"),
                    dbc.Tab(label="Weekday / Holiday Pattern", tab_id="tab-pattern"),
                    dbc.Tab(label="Segment Comparison", tab_id="tab-segments"),
                    dbc.Tab(label="Weather Correlation", tab_id="tab-weather"),
                ],
                id="tabs",
                active_tab="tab-trend",
            ),
            html.Div(id="tab-content", className="mt-3"),
            html.Hr(),
            html.P(
                "Data source: Kaggle - Smart Meters in London (UK Power Networks, Low Carbon London project). "
                "Analysis at daily granularity.",
                className="text-muted small mb-4",
            ),
        ],
        fluid=True,
    )
