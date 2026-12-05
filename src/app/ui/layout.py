"""Dash layout for T13-A-1 Core GUI (SPEC §9.1 R5: chart-first single page)."""

from __future__ import annotations

from dash import dcc, html


def build_layout() -> html.Div:
    """Return the root layout tree."""
    return html.Div(
        className="sa-root",
        children=[
            html.Div(
                className="sa-query",
                children=[
                    dcc.Input(id="ticker-input", type="text", value="2330.TW", debounce=True),
                    dcc.Dropdown(
                        id="period-dropdown",
                        options=[{"label": p, "value": p} for p in ("6mo", "1y", "2y", "3y")],
                        value="1y",
                        clearable=False,
                        style={"width": "120px", "display": "inline-block"},
                    ),
                    dcc.Input(
                        id="threshold-input",
                        type="number",
                        value=5.0,
                        min=0.5,
                        max=30,
                        step=0.5,
                        debounce=True,
                    ),
                    html.Span(" % ZZ "),
                    dcc.Input(
                        id="le-window-input",
                        type="number",
                        value=5,
                        min=1,
                        max=60,
                        step=1,
                        debounce=True,
                    ),
                    html.Span(" LE "),
                    html.Button("Load", id="load-btn", n_clicks=0),
                    html.Button("Undo (Ctrl+Z)", id="undo-btn", n_clicks=0),
                    html.Button("Reset", id="reset-btn", n_clicks=0),
                    html.Button("Reconfigure", id="reconfigure-btn", n_clicks=0),
                    html.Button("Export CSV", id="export-btn", n_clicks=0),
                    dcc.Download(id="csv-download"),
                ],
            ),
            html.Div(id="state-bar", className="sa-state"),
            html.Div(id="feedback-bar", className="sa-feedback"),
            html.Div(id="mode-bar", className="sa-mode"),
            html.Div(
                className="sa-body",
                style={"display": "flex", "gap": "12px"},
                children=[
                    html.Div(
                        style={"flex": "3"},
                        children=[
                            dcc.Graph(
                                id="kline-graph",
                                config={"displayModeBar": True, "scrollZoom": True},
                                style={"height": "70vh"},
                            )
                        ],
                    ),
                    html.Div(
                        style={"flex": "1"},
                        children=[
                            html.H3("Effective pivots"),
                            html.Div(id="pivot-table"),
                            dcc.Input(id="selected-pivot-id", type="text", placeholder="pivot_id"),
                            html.Button("Lock", id="lock-btn", n_clicks=0),
                            html.Button("Unlock", id="unlock-btn", n_clicks=0),
                            dcc.Input(
                                id="pair-date-input",
                                type="text",
                                placeholder="Pair ADD date YYYY-MM-DD",
                            ),
                            html.Button("Pair ADD", id="pair-add-btn", n_clicks=0),
                        ],
                    ),
                ],
            ),
            html.Div(
                id="modal-panel",
                className="sa-modal",
                style={
                    "border": "1px solid #888",
                    "padding": "8px",
                    "marginTop": "8px",
                    "minHeight": "48px",
                },
                children=[
                    html.Div(id="modal-title"),
                    html.Div(id="modal-body"),
                    dcc.Dropdown(id="modal-choice", options=[], placeholder="Choose option"),
                    html.Button("Confirm modal", id="modal-confirm", n_clicks=0),
                    html.Button("Cancel modal", id="modal-cancel", n_clicks=0),
                ],
            ),
            dcc.Store(id="hotkey-store", data={"key": None, "n": 0}),
            dcc.Interval(id="boot-interval", interval=250, max_intervals=1),
        ],
    )
