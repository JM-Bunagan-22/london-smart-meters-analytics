"""
Dash app entry point.

Run:
    python dashboard/app.py

Then open http://127.0.0.1:8050
"""

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

import dash
import dash_bootstrap_components as dbc

from dashboard.layout import build_layout
from dashboard.callbacks import register_callbacks
from src import config

app = dash.Dash(
    __name__,
    external_stylesheets=[dbc.themes.FLATLY],
    title="London Smart Meters — Descriptive Analytics",
    suppress_callback_exceptions=True,
)
server = app.server  # exposed for deployment (gunicorn etc.)

app.layout = build_layout()
register_callbacks(app)

if __name__ == "__main__":
    app.run(debug=config.DEFAULT_DEBUG, port=config.DEFAULT_PORT)
