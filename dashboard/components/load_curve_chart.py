"""Average half-hourly load curve chart."""

import plotly.express as px
import plotly.graph_objects as go

from src import aggregations as agg


def build_load_curve_figure(hourly_profile_df, acorn_groups=None):
    if hourly_profile_df.empty:
        return go.Figure().update_layout(title="No data — run the pipeline first (src/data_pipeline.py)")

    weekday = agg.load_curve(hourly_profile_df, acorn_groups=acorn_groups, weekend_only=False)
    weekend = agg.load_curve(hourly_profile_df, acorn_groups=acorn_groups, weekend_only=True)

    fig = go.Figure()
    fig.add_trace(go.Scatter(x=weekday["half_hour"], y=weekday["avg_kwh"], mode="lines", name="Weekday"))
    fig.add_trace(go.Scatter(x=weekend["half_hour"], y=weekend["avg_kwh"], mode="lines", name="Weekend"))

    fig.update_layout(
        title="Average Half-Hourly Load Curve",
        xaxis_title="Time of Day",
        yaxis_title="Avg Consumption (kWh)",
        legend_title="Day Type",
        template="plotly_white",
    )
    fig.update_xaxes(tickangle=45, nticks=24)
    return fig
