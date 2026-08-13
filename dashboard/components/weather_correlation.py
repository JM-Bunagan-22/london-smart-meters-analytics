"""Consumption vs. temperature scatter/trend chart."""

import plotly.express as px
import plotly.graph_objects as go

from src import aggregations as agg, config


def build_weather_figure(daily_df, temp_col=None):
    temp_col = temp_col or config.TEMPERATURE_COLUMN

    if daily_df.empty:
        return go.Figure().update_layout(title="No data — run the pipeline first (src/data_pipeline.py)")

    data = agg.weather_correlation_data(daily_df, temp_col=temp_col)

    if temp_col not in data.columns:
        return go.Figure().update_layout(
            title=f"Weather column '{temp_col}' not found — check weather_daily_darksky.csv columns"
        )

    fig = px.scatter(
        data,
        x=temp_col,
        y="energy_sum",
        trendline="ols",
        opacity=0.6,
    )
    fig.update_layout(
        title="Daily Consumption vs. Temperature",
        xaxis_title="Daily High Temperature (°C)",
        yaxis_title="Avg Household Daily Consumption (kWh)",
        template="plotly_white",
    )
    return fig
