"""Consumption distribution by ACORN group / tariff (box plot)."""

import plotly.express as px
import plotly.graph_objects as go

from src import aggregations as agg


def build_segment_figure(daily_df, group_col="Acorn_grouped"):
    if daily_df.empty or group_col not in daily_df.columns:
        return go.Figure().update_layout(title="No data — run the pipeline first (src/data_pipeline.py)")

    data = agg.segment_comparison(daily_df, group_col=group_col)

    fig = px.box(
        data,
        x=group_col,
        y="energy_sum",
        color=group_col,
        points=False,
    )
    fig.update_layout(
        title=f"Daily Consumption Distribution by {group_col.replace('_', ' ')}",
        xaxis_title=group_col.replace("_", " "),
        yaxis_title="Daily Consumption (kWh)",
        showlegend=False,
        template="plotly_white",
    )
    return fig
