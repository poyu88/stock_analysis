"""Dash callbacks wiring AnalysisController (T13-A-1)."""

from __future__ import annotations

import logging
from datetime import date
from decimal import Decimal
from typing import Any

import plotly.graph_objects as go
from dash import ALL, Dash, Input, Output, State, ctx, html, no_update

from app.application.click import classify_trace
from app.application.controller import AnalysisController
from app.application.modes import DragTool, EditMode
from app.application.user_messages import (
    feedback_text_zh,
    pivot_type_zh,
    selected_pivot_label_zh,
)
from app.domain.models import MarketSnapshot
from app.visualization.kline import (
    apply_visible_y_autoscale,
    format_visible_extremes_label,
    parse_xaxis_range_from_relayout,
    visible_ohlc_extremes,
)

logger = logging.getLogger(__name__)

_MODE_BADGE: dict[EditMode, tuple[str, str, str]] = {
    EditMode.NAVIGATE: ("一般模式", "#455a64", "可瀏覽圖表；按 A 進入新增，S 進入鎖定切換。"),
    EditMode.ADD_HIGH: (
        "新增高點",
        "#c62828",
        "點 K 線／LE／ZZ AUTO／有效極點所在交易棒新增高點；按 A 切換低點。",
    ),
    EditMode.ADD_LOW: (
        "新增低點",
        "#2e7d32",
        "點 K 線／LE／ZZ AUTO／有效極點所在交易棒新增低點；按 A 切換高點。",
    ),
    EditMode.REMOVE: ("刪除模式", "#6a1b9a", "請點擊 ZZ 有效極點刪除；按 D 或 Esc 離開。"),
    EditMode.LOCK_TOGGLE: (
        "鎖定切換",
        "#ef6c00",
        "點擊 ZZ 有效極點切換鎖定／解鎖；再按 S 或 Esc 離開。",
    ),
}

_MODAL_OVERLAY_HIDDEN: dict[str, Any] = {
    "display": "none",
    "position": "fixed",
    "inset": "0",
    "backgroundColor": "rgba(0, 0, 0, 0.45)",
    "zIndex": 2000,
    "alignItems": "center",
    "justifyContent": "center",
    "padding": "16px",
}

_MODAL_OVERLAY_VISIBLE: dict[str, Any] = {
    **_MODAL_OVERLAY_HIDDEN,
    "display": "flex",
}


def _threshold_ratio(percent_value: float | int | None) -> Decimal:
    raw = Decimal(str(percent_value if percent_value is not None else 5))
    return (raw / Decimal("100")).quantize(Decimal("0.0001"))


def _threshold_percent(ratio: Decimal) -> float:
    """Convert committed ZZ ratio to GUI %ZZ number input value."""
    return float((ratio * Decimal(100)).quantize(Decimal("0.0001")))


def committed_query_input_values(
    controller: AnalysisController,
) -> tuple[str, str, float, int]:
    """Read ticker/period/%ZZ/LE for GUI from committed/controller state."""
    ticker = controller.snapshot.ticker if controller.snapshot is not None else "2330.TW"
    period = (
        controller.workspace.committed.active_query.period
        if controller.workspace is not None
        else "1y"
    )
    return (
        ticker,
        period,
        _threshold_percent(controller.zz_threshold),
        int(controller.le_window),
    )


def query_outputs_for_trigger(
    *,
    triggered: object,
    controller: AnalysisController,
    threshold_changed: bool,
    loaded_or_reconfigured: bool,
) -> tuple[Any, Any, Any, Any]:
    """Return ticker/period/%ZZ/LE Outputs only on necessary transitions.

    Sync itself must not mutate Session/Revision/Undo. Ordinary render, zoom,
    or mode switches return ``no_update`` so uncommitted draft input is kept.
    """
    del triggered  # documented for call-site clarity; policy uses flags only
    if loaded_or_reconfigured:
        return committed_query_input_values(controller)
    if threshold_changed:
        _ticker, _period, thr, _le = committed_query_input_values(controller)
        return (no_update, no_update, thr, no_update)
    return (no_update, no_update, no_update, no_update)


def query_outputs_after_undo(
    controller: AnalysisController,
) -> tuple[Any, tuple[Any, Any, Any, Any]]:
    """Undo once; sync %ZZ only when committed threshold actually changed."""
    before = controller.zz_threshold
    controller.undo()
    changed = controller.zz_threshold != before
    outs = query_outputs_for_trigger(
        triggered="undo-btn",
        controller=controller,
        threshold_changed=changed,
        loaded_or_reconfigured=False,
    )
    return outs[2], outs


def _state_text(controller: AnalysisController) -> str:
    gui = controller.gui_state()
    persist = controller.persistence_status_zh()
    persist_part = f" | 暫存={persist}" if persist else ""
    if gui is None:
        return f"工作階段=— 修訂=— 復原深度=— 可復原=— 有編輯=—{persist_part}"
    net = f" | 網路={controller.network_error}" if controller.network_error else ""
    return (
        f"工作階段={gui.session_id} 修訂={gui.revision} "
        f"復原深度={gui.undo_depth} 可復原={gui.can_undo} "
        f"有編輯={gui.has_user_edits}{net}{persist_part}"
    )


def _mode_text(controller: AnalysisController) -> str:
    """Plain-text mode summary for tests; UI uses ``_mode_panel``."""
    label, _color, _hint = _MODE_BADGE[controller.edit_mode]
    drag = controller.drag_tool.value if controller.drag_tool else "關閉"
    return f"編輯={label} 拖曳={drag}"


def _mode_panel(controller: AnalysisController) -> html.Div:
    """Owner-facing mode badge and mode-specific restriction hint only."""
    label, color, hint = _MODE_BADGE[controller.edit_mode]
    drag = (
        "平移"
        if controller.drag_tool is DragTool.PAN
        else "縮放"
        if controller.drag_tool is DragTool.ZOOM
        else "關閉"
    )
    return html.Div(
        className="sa-mode-panel",
        children=[
            html.Div(
                style={
                    "display": "flex",
                    "alignItems": "center",
                    "gap": "12px",
                    "flexWrap": "wrap",
                },
                children=[
                    html.Span("目前編輯模式", style={"fontSize": "15px"}),
                    html.Span(
                        label,
                        style={
                            "backgroundColor": color,
                            "color": "#fff",
                            "fontWeight": "800",
                            "fontSize": "18px",
                            "padding": "6px 14px",
                            "borderRadius": "4px",
                            "letterSpacing": "0.02em",
                        },
                    ),
                    html.Span(f"拖曳：{drag}", style={"fontSize": "14px"}),
                ],
            ),
            html.Div(
                hint,
                style={
                    "marginTop": "6px",
                    "fontWeight": "600",
                    "color": color,
                    "fontSize": "15px",
                },
            ),
        ],
    )


def _feedback_text(controller: AnalysisController) -> str:
    fb = controller.feedback
    logger.info(
        "gui_feedback status=%s code=%s message=%s",
        fb.status,
        fb.code,
        fb.message,
    )
    mapped = feedback_text_zh(status=fb.status, code=fb.code, message=fb.message)
    if mapped is not None:
        return mapped
    return "操作未完成，請重試。"


def _pivot_table(
    controller: AnalysisController,
    *,
    selected_pivot_id: str = "",
) -> html.Div:
    rows = controller.pivot_table_rows()
    selected = (selected_pivot_id or "").strip()
    header = html.Tr(
        [
            html.Th(c, style={"position": "sticky", "top": 0, "background": "#f5f5f5"})
            for c in ("日期", "型別", "價格", "來源", "狀態", "選定")
        ]
    )
    if not rows:
        body: list[Any] = [html.Div("尚無極點", style={"padding": "6px", "fontSize": "12px"})]
        return html.Div(body)

    selected_label = "（尚未選定）"
    table_rows = []
    for row in rows:
        is_selected = row["pivot_id"] == selected
        if is_selected:
            selected_label = selected_pivot_label_zh(
                day=str(row["date"]),
                pivot_type=str(row["type"]),
                price=float(row["price"]),
                locked=bool(row.get("locked", False)),
            )
        row_style = {
            "backgroundColor": "#fff8e1" if is_selected else "transparent",
            "fontWeight": "700" if is_selected else "400",
        }
        btn_label = "目前選定" if is_selected else "選定"
        table_rows.append(
            html.Tr(
                [
                    html.Td(row["date"]),
                    html.Td(pivot_type_zh(str(row["type"]))),
                    html.Td(f"{row['price']:.4g}"),
                    html.Td(row["source"]),
                    html.Td(row["status"]),
                    html.Td(
                        html.Button(
                            btn_label,
                            id={"type": "pick-pivot", "index": row["pivot_id"]},
                            n_clicks=0,
                            style={"fontSize": "11px"},
                        )
                    ),
                ],
                style=row_style,
            )
        )
    return html.Div(
        style={"fontSize": "12px"},
        children=[
            html.Div(
                f"目前選定極點：{selected_label}",
                style={"marginBottom": "4px", "fontWeight": "600", "fontSize": "12px"},
            ),
            html.Table(
                [html.Thead(header), html.Tbody(table_rows)],
                style={"width": "100%", "borderCollapse": "collapse", "fontSize": "12px"},
            ),
        ],
    )


def _modal_overlay_style(controller: AnalysisController) -> dict[str, Any]:
    """Centered overlay style; hidden when no pending confirmation."""
    if controller.pending_modal is None:
        return dict(_MODAL_OVERLAY_HIDDEN)
    return dict(_MODAL_OVERLAY_VISIBLE)


def _modal_panel(controller: AnalysisController) -> html.Div:
    """Return modal inner content marker for tests (layout hosts real IDs)."""
    title, body, _options = _modal_view(controller)
    return html.Div([html.Div(title), html.Div(body)])


def _modal_view(controller: AnalysisController) -> tuple[str, str, list[dict[str, str]]]:
    modal = controller.pending_modal
    if modal is None:
        return "", "", []
    options: list[dict[str, str]] = []
    if modal.kind == "remove_alternatives":
        for i, alt in enumerate(modal.payload.get("alternatives", [])):
            kind = str(alt.get("kind", ""))
            label = str(alt.get("label", ""))
            if kind == "DEMOTE":
                options.append({"label": f"降級為自動：{label}", "value": str(i)})
            elif kind.startswith("PAIR"):
                options.append({"label": f"成對刪除：{label}", "value": str(i)})
            else:
                options.append({"label": f"{kind}：{label}", "value": str(i)})
    elif modal.kind == "ambiguous_pivot":
        for cand in modal.payload.get("candidates", []):
            options.append(
                {
                    "label": (
                        f"{cand['date']} {pivot_type_zh(str(cand['type']))} "
                        f"（價格 {cand['price']}）"
                    ),
                    "value": str(cand["pivot_id"]),
                }
            )
    # Single-confirm kinds: no dropdown — Confirm/Cancel buttons only.
    return modal.title, modal.body, options


def _graph_dragmode(controller: AnalysisController) -> str:
    if controller.drag_tool is DragTool.PAN:
        return "pan"
    if controller.drag_tool is DragTool.ZOOM:
        return "zoom"
    return "select"


def _xaxis_range_from_figure(figure: dict[str, Any] | None) -> tuple[float, float] | None:
    """Read category x-axis range from a figure dict, if present."""
    if not isinstance(figure, dict):
        return None
    layout = figure.get("layout")
    if not isinstance(layout, dict):
        return None
    xaxis = layout.get("xaxis")
    if not isinstance(xaxis, dict):
        return None
    if xaxis.get("autorange") is True:
        return None
    raw = xaxis.get("range")
    if isinstance(raw, (list, tuple)) and len(raw) >= 2:
        try:
            return float(raw[0]), float(raw[1])
        except (TypeError, ValueError):
            return None
    return None


def _sync_figure_visible_yscale(
    fig_dict: dict[str, Any],
    snapshot: MarketSnapshot | None,
    *,
    x_range: tuple[float, float] | None = None,
) -> str:
    """Fit Y axis/annotations to visible OHLC; return label text (view-only)."""
    if snapshot is None or not snapshot.bars:
        return format_visible_extremes_label(None)
    resolved = x_range if x_range is not None else _xaxis_range_from_figure(fig_dict)
    extremes = visible_ohlc_extremes(snapshot, x_range=resolved)
    if extremes is None:
        return format_visible_extremes_label(None)
    fig = go.Figure(fig_dict)
    apply_visible_y_autoscale(fig, extremes)
    updated = fig.to_dict()
    fig_dict["layout"] = updated.get("layout", fig_dict.get("layout", {}))
    # Preserve data/uirevision identity from the rebuilt figure.
    return format_visible_extremes_label(extremes)


def register_callbacks(app: Dash, controller: AnalysisController) -> None:
    """Register all Core GUI callbacks on ``app``."""
    app.clientside_callback(  # type: ignore[no-untyped-call]
        """
        function(n) {
            if (!window.__saHotkeysBound) {
                window.__saHotkeysBound = true;
                window.__saHotkeyN = 0;
                document.addEventListener('keydown', function(ev) {
                    const t = ev.target;
                    const tag = (t && t.tagName || '').toLowerCase();
                    if (tag === 'input' || tag === 'textarea' || tag === 'select') return;
                    if (t && t.isContentEditable) return;
                    if (ev.metaKey || ev.altKey) return;
                    let key = null;
                    if (ev.ctrlKey && (ev.key === 'z' || ev.key === 'Z')) key = 'CTRL_Z';
                    else if (!ev.ctrlKey && (ev.key === 'a' || ev.key === 'A')) key = 'A';
                    else if (!ev.ctrlKey && (ev.key === 'd' || ev.key === 'D')) key = 'D';
                    else if (!ev.ctrlKey && (ev.key === 'f' || ev.key === 'F')) key = 'F';
                    else if (!ev.ctrlKey && (ev.key === 's' || ev.key === 'S')) key = 'S';
                    else if (ev.key === 'Escape') key = 'ESC';
                    if (!key) return;
                    ev.preventDefault();
                    window.__saHotkeyN += 1;
                    if (window.dash_clientside && window.dash_clientside.set_props) {
                        window.dash_clientside.set_props('hotkey-store', {
                            data: {key: key, n: window.__saHotkeyN}
                        });
                    }
                }, true);
            }
            return window.dash_clientside.no_update;
        }
        """,
        Output("hotkey-store", "data", allow_duplicate=True),
        Input("boot-interval", "n_intervals"),
        prevent_initial_call=True,
    )

    @app.callback(
        Output("kline-graph", "figure"),
        Output("state-bar", "children"),
        Output("feedback-bar", "children"),
        Output("mode-bar", "children"),
        Output("pivot-table", "children"),
        Output("modal-overlay", "style"),
        Output("modal-title", "children"),
        Output("modal-body", "children"),
        Output("modal-choice", "options"),
        Output("modal-choice-wrap", "style"),
        Output("csv-download", "data"),
        Output("selected-pivot-id", "data"),
        Output("visible-range-bar", "children"),
        Output("ticker-input", "value"),
        Output("period-dropdown", "value"),
        Output("threshold-input", "value"),
        Output("le-window-input", "value"),
        Input("load-btn", "n_clicks"),
        Input("undo-btn", "n_clicks"),
        Input("reset-btn", "n_clicks"),
        Input("reconfigure-btn", "n_clicks"),
        Input("export-btn", "n_clicks"),
        Input("resave-btn", "n_clicks"),
        Input("lock-btn", "n_clicks"),
        Input("unlock-btn", "n_clicks"),
        Input("pair-add-btn", "n_clicks"),
        Input("kline-graph", "clickData"),
        Input("hotkey-store", "data"),
        Input("boot-interval", "n_intervals"),
        Input("modal-confirm", "n_clicks"),
        Input("modal-cancel", "n_clicks"),
        Input({"type": "pick-pivot", "index": ALL}, "n_clicks"),
        State("ticker-input", "value"),
        State("period-dropdown", "value"),
        State("threshold-input", "value"),
        State("le-window-input", "value"),
        State("kline-graph", "figure"),
        State("selected-pivot-id", "data"),
        State("pair-date-input", "value"),
        State("modal-choice", "value"),
        State("drag-guard-store", "data"),
        prevent_initial_call=False,
    )
    def _main_callback(
        _load: int,
        _undo: int,
        _reset: int,
        _reconf: int,
        _export: int,
        _resave: int,
        _lock: int,
        _unlock: int,
        _pair: int,
        click_data: dict[str, Any] | None,
        hotkey: dict[str, Any] | None,
        _boot: int | None,
        _modal_ok: int | None,
        _modal_cancel: int | None,
        _picks: list[int | None],
        ticker: str | None,
        period: str | None,
        threshold_pct: float | None,
        le_window: int | None,
        figure: dict[str, Any] | None,
        selected_pivot: str | None,
        pair_date: str | None,
        modal_choice: str | None,
        drag_guard: dict[str, Any] | None,
    ) -> tuple[Any, ...]:
        triggered = ctx.triggered_id
        download: Any = no_update
        selected = selected_pivot or ""
        threshold_changed = False
        loaded_or_reconfigured = False

        if triggered == "load-btn":
            loaded_or_reconfigured = controller.load_market(
                ticker=str(ticker or "2330.TW"),
                period=str(period or "1y"),
                threshold=_threshold_ratio(threshold_pct),
                le_window=int(le_window or 5),
            )
        elif triggered == "resave-btn":
            ok = controller.retry_save()
            if ok:
                controller.feedback.status = "SUCCESS"
                controller.feedback.code = "CHECKPOINT_SAVED"
                controller.feedback.message = "暫存已重新儲存。"
            elif controller.workspace is not None:
                controller.feedback.status = "ERROR"
                controller.feedback.code = "CHECKPOINT_SAVE_FAILED"
                controller.feedback.message = (
                    "暫存寫入失敗，記憶體狀態已保留；請稍後再按「重新儲存」。"
                )
        elif triggered == "undo-btn" or (
            triggered == "hotkey-store"
            and isinstance(hotkey, dict)
            and hotkey.get("key") == "CTRL_Z"
        ):
            before_thr = controller.zz_threshold
            controller.undo()
            threshold_changed = controller.zz_threshold != before_thr
        elif triggered == "reset-btn":
            controller.reset()
        elif triggered == "reconfigure-btn":
            loaded_or_reconfigured = controller.request_reconfigure(_threshold_ratio(threshold_pct))
        elif triggered == "export-btn":
            result = controller.export_csv()
            if result is not None:
                download = {
                    "content": result.csv_bytes.decode("utf-8-sig"),
                    "filename": result.filename,
                }
                controller.feedback.status = "SUCCESS"
                controller.feedback.code = "CSV_EXPORT"
                controller.feedback.message = "CSV 已匯出。"
        elif triggered == "lock-btn" and selected:
            controller.lock_unlock(selected, lock=True)
        elif triggered == "unlock-btn" and selected:
            controller.lock_unlock(selected, lock=False)
        elif triggered == "pair-add-btn" and pair_date:
            controller.request_pair_add(date.fromisoformat(str(pair_date).strip()))
        elif triggered == "kline-graph" and click_data:
            if isinstance(drag_guard, dict) and drag_guard.get("suppress"):
                logger.info("gui_click_suppressed_by_drag_guard")
            elif controller.pending_modal is not None:
                logger.info("gui_click_ignored_while_modal_open")
            else:
                points = click_data.get("points") or []
                if points:
                    point = points[0]
                    curve_number = int(point.get("curveNumber", 0))
                    controller.handle_click(
                        customdata=point.get("customdata"),
                        curve_number=curve_number,
                        figure=figure,
                    )
                    cd = point.get("customdata")
                    if (
                        classify_trace(curve_number, figure) == "zz_effective"
                        and isinstance(cd, dict)
                        and isinstance(cd.get("pivot_id"), str)
                    ):
                        selected = str(cd["pivot_id"])
        elif triggered == "hotkey-store" and isinstance(hotkey, dict):
            key = hotkey.get("key")
            if key == "A":
                controller.on_a_key()
            elif key == "D":
                controller.on_d_key()
            elif key == "F":
                controller.on_f_key()
            elif key == "S":
                controller.on_s_key()
            elif key == "ESC":
                controller.on_escape()
        elif triggered == "modal-confirm":
            modal_kind = (
                controller.pending_modal.kind if controller.pending_modal is not None else None
            )
            before_thr = controller.zz_threshold
            _confirm_modal(controller, modal_choice)
            if modal_kind in {"confirm_reconfigure", "confirm_reload"}:
                loaded_or_reconfigured = (
                    controller.pending_modal is None
                    and controller.workspace is not None
                    and controller.feedback.status == "SUCCESS"
                )
            elif controller.zz_threshold != before_thr:
                threshold_changed = True
        elif triggered == "modal-cancel":
            _cancel_modal(controller)
        elif isinstance(triggered, dict) and triggered.get("type") == "pick-pivot":
            selected = str(triggered.get("index") or selected)

        query_outs = query_outputs_for_trigger(
            triggered=triggered,
            controller=controller,
            threshold_changed=threshold_changed,
            loaded_or_reconfigured=loaded_or_reconfigured,
        )

        fig = controller.build_figure()
        fig_dict = fig.to_dict()
        fig_dict.setdefault("layout", {})["dragmode"] = _graph_dragmode(controller)
        # Preserve prior zoom window on rebuild (uirevision may not copy range into dict).
        prior_x = _xaxis_range_from_figure(figure)
        if prior_x is not None and triggered != "load-btn":
            fig_dict.setdefault("layout", {}).setdefault("xaxis", {})["range"] = list(prior_x)
            fig_dict["layout"]["xaxis"]["autorange"] = False
        visible_label = _sync_figure_visible_yscale(
            fig_dict,
            controller.snapshot,
            x_range=None if triggered == "load-btn" else prior_x,
        )
        title, body, options = _modal_view(controller)
        choice_style = {"marginBottom": "12px", "display": "block" if options else "none"}
        return (
            fig_dict,
            _state_text(controller),
            _feedback_text(controller),
            _mode_panel(controller),
            _pivot_table(controller, selected_pivot_id=selected),
            _modal_overlay_style(controller),
            title,
            body,
            options,
            choice_style,
            download,
            selected,
            visible_label,
            *query_outs,
        )

    @app.callback(
        Output("kline-graph", "figure", allow_duplicate=True),
        Output("visible-range-bar", "children", allow_duplicate=True),
        Input("kline-graph", "relayoutData"),
        State("kline-graph", "figure"),
        prevent_initial_call=True,
    )
    def _on_graph_relayout(
        relayout: dict[str, Any] | None,
        figure: dict[str, Any] | None,
    ) -> tuple[Any, Any]:
        """View-only Y AutoScale on pan/zoom/reset; no analysis mutation."""
        if not isinstance(figure, dict) or not figure.get("data"):
            return no_update, no_update
        # Ignore pure Y-axis drag/layout noise without X change or autorange reset.
        x_range = parse_xaxis_range_from_relayout(relayout)
        autorange_x = bool(isinstance(relayout, dict) and relayout.get("xaxis.autorange") is True)
        if x_range is None and not autorange_x:
            # Still accept combined ranges under nested keys after some Plotly versions.
            if not isinstance(relayout, dict):
                return no_update, no_update
            interesting = any(
                str(k).startswith("xaxis.range") or k in {"xaxis.autorange", "autosize"}
                for k in relayout
            )
            if not interesting:
                return no_update, no_update
        fig_dict = dict(figure)
        fig_dict["layout"] = dict(figure.get("layout") or {})
        if x_range is not None:
            fig_dict["layout"].setdefault("xaxis", {})
            if isinstance(fig_dict["layout"]["xaxis"], dict):
                xaxis = dict(fig_dict["layout"]["xaxis"])
                xaxis["range"] = list(x_range)
                xaxis["autorange"] = False
                fig_dict["layout"]["xaxis"] = xaxis
        elif autorange_x:
            fig_dict["layout"].setdefault("xaxis", {})
            if isinstance(fig_dict["layout"]["xaxis"], dict):
                xaxis = dict(fig_dict["layout"]["xaxis"])
                xaxis.pop("range", None)
                xaxis["autorange"] = True
                fig_dict["layout"]["xaxis"] = xaxis
            x_range = None
        label = _sync_figure_visible_yscale(fig_dict, controller.snapshot, x_range=x_range)
        return fig_dict, label


def _confirm_modal(controller: AnalysisController, choice: str | None) -> None:
    modal = controller.pending_modal
    if modal is None:
        return
    if modal.kind == "fill_permission":
        controller.confirm_fill_permission(allow=True)
    elif modal.kind == "pair_add":
        controller.confirm_pair_add(allow=True)
    elif modal.kind == "confirm_reconfigure":
        controller.reconfigure(Decimal(str(modal.payload["threshold"])))
    elif modal.kind == "confirm_reload":
        payload = modal.payload
        controller.pending_modal = None
        controller.load_market(
            ticker=str(payload["ticker"]),
            period=str(payload["period"]),
            threshold=Decimal(str(payload["threshold"])),
            le_window=int(payload["le_window"]),
            confirm_discard=True,
        )
    elif modal.kind == "remove_alternatives" and choice is not None:
        alts = modal.payload.get("alternatives", [])
        idx = int(choice)
        if 0 <= idx < len(alts):
            alt = alts[idx]
            controller.confirm_remove_alternative(
                kind=str(alt["kind"]),
                pivot_ids=list(alt["pivot_ids"]),
            )
    elif modal.kind == "ambiguous_pivot" and choice:
        controller.select_ambiguous_pivot(str(choice))


def _cancel_modal(controller: AnalysisController) -> None:
    modal = controller.pending_modal
    if modal is None:
        return
    if modal.kind == "fill_permission":
        controller.confirm_fill_permission(allow=False)
    elif modal.kind == "pair_add":
        controller.confirm_pair_add(allow=False)
    else:
        controller.pending_modal = None
        controller.feedback.status = "NO_OP"
        controller.feedback.code = "MODAL_CANCELLED"
        controller.feedback.message = "已取消，狀態未變更。"
