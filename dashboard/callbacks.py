"""
Registers all Dash callbacks: filter changes and tab switches update the
KPI row and the active chart. Everything reads from the single merged
data/processed/daily_summary.parquet table.
"""

from dash import Input, Output, dcc
from dash.exceptions import PreventUpdate

from src import aggregations as agg
from dashboard.data_loader import load_daily_summary
from dashboard.components.kpi_cards import compute_kpis
from dashboard.components.trend_chart import build_trend_figure
from dashboard.components.pattern_chart import build_pattern_figure
from dashboard.components.segment_comparison import build_segment_figure
from dashboard.components.weather_correlation import build_weather_figure
from dashboard.components.heatmap_chart import build_heatmap_figure


def _apply_filters(df, acorn_groups, tariffs, start_date, end_date):
    if df.empty:
        return df
    df = agg.filter_by_acorn(df, acorn_groups)
    df = agg.filter_by_tariff(df, tariffs)
    df = agg.filter_by_date(df, start_date, end_date)
    return df


def register_callbacks(app):

    @app.callback(
        Output("kpi-households", "children"),
        Output("kpi-avg-daily", "children"),
        Output("kpi-date-range", "children"),
        Output("kpi-holiday-gap", "children"),
        Input("filter-acorn", "value"),
        Input("filter-tariff", "value"),
        Input("filter-date-range", "start_date"),
        Input("filter-date-range", "end_date"),
    )
    def update_kpis(acorn_groups, tariffs, start_date, end_date):
        daily = load_daily_summary()
        daily = _apply_filters(daily, acorn_groups, tariffs, start_date, end_date)
        return compute_kpis(daily)

    @app.callback(
        Output("tab-content", "children"),
        Input("tabs", "active_tab"),
        Input("filter-acorn", "value"),
        Input("filter-tariff", "value"),
        Input("filter-date-range", "start_date"),
        Input("filter-date-range", "end_date"),
    )
    def render_tab(active_tab, acorn_groups, tariffs, start_date, end_date):
        daily = load_daily_summary()
        daily = _apply_filters(daily, acorn_groups, tariffs, start_date, end_date)

        if active_tab == "tab-trend":
            return dcc.Graph(figure=build_trend_figure(daily, acorn_groups))
        elif active_tab == "tab-pattern":
            return dcc.Graph(figure=build_pattern_figure(daily))
        elif active_tab == "tab-segments":
            return dcc.Graph(figure=build_segment_figure(daily))
        elif active_tab == "tab-weather":
            return dcc.Graph(figure=build_weather_figure(daily))
        elif active_tab == "tab-heatmap":
            return dcc.Graph(figure=build_heatmap_figure(daily))

        raise PreventUpdate
