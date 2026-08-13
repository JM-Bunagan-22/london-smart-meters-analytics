"""Day-of-week x week consumption heatmap."""

import plotly.express as px
import plotly.graph_objects as go

from src import aggregations as agg


def build_heatmap_figure(daily_df):
    if daily_df.empty:
        return go.Figure().update_layout(title="No data — run the pipeline first (src/data_pipeline.py)")

    matrix = agg.heatmap_matrix(daily_df)

    fig = px.imshow(
        matrix,
        labels=dict(x="Day of Week", y="Week of Year", color="Avg kWh"),
        aspect="auto",
        color_continuous_scale="YlOrRd",
    )
    fig.update_layout(title="Consumption Intensity by Day of Week", template="plotly_white")
    return fig
