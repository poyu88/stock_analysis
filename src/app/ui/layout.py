"""Dash layout for T13-A-1 Core GUI (SPEC §9.1 R5: chart-first single page)."""

from __future__ import annotations

from dash import dcc, html

# D07 period *values* stay 6mo/1y/2y/3y; labels are display-only (6M/1Y/…).
_PERIOD_OPTIONS: list[dict[str, str]] = [
    {"label": "6M", "value": "6mo"},
    {"label": "1Y", "value": "1y"},
    {"label": "2Y", "value": "2y"},
    {"label": "3Y", "value": "3y"},
]


def build_layout(
    *,
    ticker: str = "2330.TW",
    period: str = "1y",
    threshold_percent: float = 5.0,
    le_window: int = 5,
) -> html.Div:
    """Return the root layout tree (Traditional Chinese chrome).

    Args:
        ticker: Initial ticker input (from restored Session when applicable).
        period: Initial period dropdown value.
        threshold_percent: Initial %ZZ display value (percent, not ratio).
        le_window: Initial LE window.
    """
    return html.Div(
        className="sa-root",
        children=[
            html.Div(
                className="sa-query",
                style={
                    "display": "flex",
                    "flexWrap": "wrap",
                    "alignItems": "center",
                    "gap": "8px",
                },
                children=[
                    html.Label("股票代號", htmlFor="ticker-input"),
                    dcc.Input(
                        id="ticker-input",
                        type="text",
                        value=ticker,
                        debounce=True,
                        style={"width": "110px"},
                    ),
                    html.Label("期間", htmlFor="period-dropdown"),
                    dcc.Dropdown(
                        id="period-dropdown",
                        options=_PERIOD_OPTIONS,
                        value=period,
                        clearable=False,
                        style={"width": "90px"},
                    ),
                    html.Label("%ZZ", htmlFor="threshold-input"),
                    dcc.Input(
                        id="threshold-input",
                        type="number",
                        value=threshold_percent,
                        min=0.5,
                        max=30,
                        step=0.5,
                        debounce=True,
                        style={"width": "72px"},
                    ),
                    html.Label("LE", htmlFor="le-window-input"),
                    dcc.Input(
                        id="le-window-input",
                        type="number",
                        value=le_window,
                        min=1,
                        max=60,
                        step=1,
                        debounce=True,
                        style={"width": "64px"},
                    ),
                    html.Button("載入", id="load-btn", n_clicks=0),
                ],
            ),
            html.Div(
                className="sa-actions",
                style={
                    "display": "flex",
                    "flexWrap": "wrap",
                    "alignItems": "center",
                    "gap": "8px",
                    "marginTop": "6px",
                },
                children=[
                    html.Button("復原", id="undo-btn", n_clicks=0, title="Ctrl+Z"),
                    html.Button("重設", id="reset-btn", n_clicks=0),
                    html.Button("重新分析", id="reconfigure-btn", n_clicks=0),
                    html.Button("匯出 CSV", id="export-btn", n_clicks=0),
                    html.Button(
                        "重新儲存",
                        id="resave-btn",
                        n_clicks=0,
                        title="寫入失敗時重試儲存暫存（不增加修訂／復原）",
                    ),
                    dcc.Download(id="csv-download"),
                ],
            ),
            html.Div(id="mode-bar", className="sa-mode"),
            html.Div(
                id="ops-hint-bar",
                className="sa-ops-hint",
                style={
                    "fontSize": "15px",
                    "lineHeight": "1.5",
                    "padding": "8px 10px",
                    "background": "#eceff1",
                    "border": "1px solid #90a4ae",
                    "marginTop": "6px",
                    "marginBottom": "4px",
                },
                children=(
                    "快捷鍵：A＝一般／新增高點／新增低點｜D＝刪除｜S＝鎖定切換｜"
                    "F＝平移／縮放｜Ctrl+Z＝復原｜Esc＝回一般　｜　"
                    "雙極新增：右側按鈕（無快捷鍵）"
                ),
            ),
            html.Div(id="feedback-bar", className="sa-feedback", style={"fontSize": "15px"}),
            html.Div(
                id="state-bar",
                className="sa-state",
                style={"fontSize": "12px", "color": "#607d8b"},
            ),
            html.Div(
                className="sa-body",
                style={"display": "flex", "gap": "12px"},
                children=[
                    html.Div(
                        style={"flex": "3"},
                        children=[
                            html.Div(
                                id="visible-range-bar",
                                className="sa-visible-range",
                                style={
                                    "fontSize": "13px",
                                    "color": "#37474f",
                                    "marginBottom": "4px",
                                    "fontWeight": "600",
                                },
                                children="可視最高／最低：—",
                            ),
                            dcc.Graph(
                                id="kline-graph",
                                config={"displayModeBar": True, "scrollZoom": True},
                                style={"height": "70vh"},
                            ),
                        ],
                    ),
                    html.Div(
                        className="sa-side",
                        style={"flex": "1", "minWidth": "240px", "maxWidth": "360px"},
                        children=[
                            html.H3("有效極點", style={"marginBottom": "4px"}),
                            html.Div(
                                id="pivot-table-panel",
                                className="sa-pivot-panel",
                                style={
                                    "height": "55vh",
                                    "maxHeight": "55vh",
                                    "overflowY": "auto",
                                    "overflowX": "auto",
                                    "border": "2px solid #546e7a",
                                    "borderRadius": "4px",
                                    "padding": "6px",
                                    "marginBottom": "8px",
                                    "boxSizing": "border-box",
                                    "backgroundColor": "#fafafa",
                                },
                                children=[html.Div(id="pivot-table")],
                            ),
                            dcc.Store(id="selected-pivot-id", data=""),
                            html.Button(
                                "鎖定",
                                id="lock-btn",
                                n_clicks=0,
                                title="鎖定目前選定極點（無快捷鍵）",
                            ),
                            html.Button(
                                "解鎖",
                                id="unlock-btn",
                                n_clicks=0,
                                title="解鎖目前選定極點（無快捷鍵）",
                            ),
                            dcc.Input(
                                id="pair-date-input",
                                type="text",
                                placeholder="雙極新增日期 YYYY-MM-DD",
                                style={"fontSize": "12px", "width": "100%"},
                            ),
                            html.Button(
                                "雙極新增",
                                id="pair-add-btn",
                                n_clicks=0,
                                title="按鈕操作，無快捷鍵",
                            ),
                        ],
                    ),
                ],
            ),
            html.Div(
                id="modal-overlay",
                className="sa-modal-overlay",
                style={
                    "display": "none",
                    "position": "fixed",
                    "inset": "0",
                    "backgroundColor": "rgba(0, 0, 0, 0.45)",
                    "zIndex": 2000,
                    "alignItems": "center",
                    "justifyContent": "center",
                    "padding": "16px",
                },
                children=[
                    html.Div(
                        id="modal-panel",
                        className="sa-modal",
                        style={
                            "backgroundColor": "#fff",
                            "border": "2px solid #37474f",
                            "borderRadius": "8px",
                            "padding": "20px 22px",
                            "maxWidth": "520px",
                            "width": "100%",
                            "boxShadow": "0 12px 40px rgba(0,0,0,0.28)",
                        },
                        children=[
                            html.Div(
                                id="modal-title",
                                style={
                                    "fontSize": "20px",
                                    "fontWeight": "700",
                                    "marginBottom": "10px",
                                },
                            ),
                            html.Div(
                                id="modal-body",
                                style={
                                    "fontSize": "15px",
                                    "lineHeight": "1.55",
                                    "marginBottom": "14px",
                                    "whiteSpace": "pre-wrap",
                                },
                            ),
                            html.Div(
                                id="modal-choice-wrap",
                                style={"marginBottom": "12px"},
                                children=[
                                    dcc.Dropdown(
                                        id="modal-choice",
                                        options=[],
                                        placeholder="請選擇方案",
                                    )
                                ],
                            ),
                            html.Div(
                                style={
                                    "display": "flex",
                                    "gap": "10px",
                                    "justifyContent": "flex-end",
                                },
                                children=[
                                    html.Button(
                                        "取消",
                                        id="modal-cancel",
                                        n_clicks=0,
                                        style={"minWidth": "88px", "fontSize": "15px"},
                                    ),
                                    html.Button(
                                        "確認",
                                        id="modal-confirm",
                                        n_clicks=0,
                                        style={
                                            "minWidth": "88px",
                                            "fontSize": "15px",
                                            "backgroundColor": "#1565c0",
                                            "color": "#fff",
                                            "border": "none",
                                            "padding": "6px 12px",
                                        },
                                    ),
                                ],
                            ),
                        ],
                    )
                ],
            ),
            dcc.Store(id="hotkey-store", data={"key": None, "n": 0}),
            dcc.Store(id="drag-guard-store", data={"suppress": False}),
            dcc.Interval(id="boot-interval", interval=250, max_intervals=1),
        ],
    )
