"""Weekly-resampled average daily consumption trend, optionally split by ACORN group."""

import plotly.graph_objects as go

from src import aggregations as agg


def build_trend_figure(daily_df, acorn_groups=None):
    if daily_df.empty:
        return go.Figure().update_layout(title="No data — run the pipeline first (src/data_pipeline.py)")

    fig = go.Figure()

    if acorn_groups:
        ts = agg.daily_trend_by_acorn(daily_df, freq="W")
        for group, sub in ts.groupby("Acorn_grouped"):
            fig.add_trace(go.Scatter(x=sub["day"], y=sub["energy_sum"], mode="lines", name=group))
    else:
        ts = agg.daily_trend(daily_df, freq="W")
        fig.add_trace(go.Scatter(x=ts["day"], y=ts["energy_sum"], mode="lines", name="All households"))

    fig.update_layout(
        title="Average Daily Consumption Over Time (weekly-smoothed)",
        xaxis_title="Date",
        yaxis_title="Avg Daily Consumption (kWh)",
        template="plotly_white",
        legend_title="ACORN Group" if acorn_groups else None,
    )
    return fig
