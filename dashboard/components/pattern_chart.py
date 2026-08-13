"""Bar charts: average consumption by day of week, and by day type (Weekday/Weekend/Holiday)."""

import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from src import aggregations as agg


def build_pattern_figure(daily_df):
    if daily_df.empty:
        return go.Figure().update_layout(title="No data — run the pipeline first (src/data_pipeline.py)")

    weekday_data = agg.weekday_pattern(daily_df)
    day_type_data = agg.day_type_pattern(daily_df)

    fig = make_subplots(
        rows=1,
        cols=2,
        subplot_titles=("Average Consumption by Day of Week", "Weekday vs. Weekend vs. Holiday"),
    )

    fig.add_trace(
        go.Bar(x=weekday_data["day_of_week"].astype(str), y=weekday_data["energy_sum"], marker_color="#2c7fb8"),
        row=1,
        col=1,
    )
    fig.add_trace(
        go.Bar(
            x=day_type_data["day_type"].astype(str),
            y=day_type_data["energy_sum"],
            marker_color=["#2c7fb8", "#41b6c4", "#e6550d"],
        ),
        row=1,
        col=2,
    )

    fig.update_yaxes(title_text="Avg Daily Consumption (kWh)", row=1, col=1)
    fig.update_layout(template="plotly_white", showlegend=False, title_text="")
    return fig
