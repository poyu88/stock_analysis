"""Dash callbacks wiring AnalysisController (T13-A-1)."""

from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Any

from dash import ALL, Dash, Input, Output, State, ctx, html, no_update

from app.application.controller import AnalysisController
from app.application.modes import DragTool


def _threshold_ratio(percent_value: float | int | None) -> Decimal:
    raw = Decimal(str(percent_value if percent_value is not None else 5))
    return (raw / Decimal("100")).quantize(Decimal("0.0001"))


def _state_text(controller: AnalysisController) -> str:
    gui = controller.gui_state()
    if gui is None:
        return "session=— revision=— undo=— edits=—"
    net = f" | network={controller.network_error}" if controller.network_error else ""
    return (
        f"session={gui.session_id} revision={gui.revision} "
        f"undo_depth={gui.undo_depth} can_undo={gui.can_undo} "
        f"has_user_edits={gui.has_user_edits}{net}"
    )


def _mode_text(controller: AnalysisController) -> str:
    drag = controller.drag_tool.value if controller.drag_tool else "OFF"
    hints = "A cycle · D remove · F pan/zoom · Ctrl+Z undo · Esc"
    return f"edit={controller.edit_mode.value} drag={drag}  |  {hints}"


def _feedback_text(controller: AnalysisController) -> str:
    fb = controller.feedback
    return f"{fb.status} [{fb.code}] {fb.message}"


def _pivot_table(controller: AnalysisController) -> html.Table | html.Div:
    rows = controller.pivot_table_rows()
    if not rows:
        return html.Div("No pivots")
    header = html.Tr([html.Th(c) for c in ("date", "type", "price", "source", "status", "pick")])
    body = [
        html.Tr(
            [
                html.Td(row["date"]),
                html.Td(row["type"]),
                html.Td(f"{row['price']:.4g}"),
                html.Td(row["source"]),
                html.Td(row["status"]),
                html.Td(
                    html.Button(
                        "use",
                        id={"type": "pick-pivot", "index": row["pivot_id"]},
                        n_clicks=0,
                    )
                ),
            ]
        )
        for row in rows
    ]
    return html.Table([html.Thead(header), html.Tbody(body)])


def _modal_view(controller: AnalysisController) -> tuple[str, str, list[dict[str, str]]]:
    modal = controller.pending_modal
    if modal is None:
        return "", "", []
    options: list[dict[str, str]] = []
    if modal.kind == "remove_alternatives":
        for i, alt in enumerate(modal.payload.get("alternatives", [])):
            options.append({"label": f"{alt['kind']}: {alt['label']}", "value": str(i)})
    elif modal.kind == "ambiguous_pivot":
        for cand in modal.payload.get("candidates", []):
            options.append(
                {
                    "label": f"{cand['type']} @ {cand['date']} ({cand['price']})",
                    "value": str(cand["pivot_id"]),
                }
            )
    elif modal.kind in {
        "fill_permission",
        "confirm_reload",
        "confirm_reconfigure",
        "pair_add",
    }:
        options.append({"label": "Confirm", "value": "confirm"})
    return modal.title, modal.body, options


def _graph_dragmode(controller: AnalysisController) -> str:
    if controller.drag_tool is DragTool.PAN:
        return "pan"
    if controller.drag_tool is DragTool.ZOOM:
        return "zoom"
    return "select"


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
        Output("modal-title", "children"),
        Output("modal-body", "children"),
        Output("modal-choice", "options"),
        Output("csv-download", "data"),
        Output("selected-pivot-id", "value"),
        Input("load-btn", "n_clicks"),
        Input("undo-btn", "n_clicks"),
        Input("reset-btn", "n_clicks"),
        Input("reconfigure-btn", "n_clicks"),
        Input("export-btn", "n_clicks"),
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
        State("selected-pivot-id", "value"),
        State("pair-date-input", "value"),
        State("modal-choice", "value"),
        prevent_initial_call=False,
    )
    def _main_callback(
        _load: int,
        _undo: int,
        _reset: int,
        _reconf: int,
        _export: int,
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
    ) -> tuple[Any, ...]:
        triggered = ctx.triggered_id
        download: Any = no_update
        selected = selected_pivot or ""

        if triggered == "load-btn":
            controller.load_market(
                ticker=str(ticker or "2330.TW"),
                period=str(period or "1y"),
                threshold=_threshold_ratio(threshold_pct),
                le_window=int(le_window or 5),
            )
        elif triggered == "undo-btn" or (
            triggered == "hotkey-store"
            and isinstance(hotkey, dict)
            and hotkey.get("key") == "CTRL_Z"
        ):
            controller.undo()
        elif triggered == "reset-btn":
            controller.reset()
        elif triggered == "reconfigure-btn":
            controller.request_reconfigure(_threshold_ratio(threshold_pct))
        elif triggered == "export-btn":
            result = controller.export_csv()
            if result is not None:
                download = {
                    "content": result.csv_bytes.decode("utf-8-sig"),
                    "filename": result.filename,
                }
                controller.feedback.status = "SUCCESS"
                controller.feedback.code = "CSV_EXPORT"
                controller.feedback.message = (
                    f"exported {result.row_count} rows rev={result.revision}"
                )
        elif triggered == "lock-btn" and selected:
            controller.lock_unlock(selected, lock=True)
        elif triggered == "unlock-btn" and selected:
            controller.lock_unlock(selected, lock=False)
        elif triggered == "pair-add-btn" and pair_date:
            controller.request_pair_add(date.fromisoformat(str(pair_date).strip()))
        elif triggered == "kline-graph" and click_data:
            points = click_data.get("points") or []
            if points:
                point = points[0]
                controller.handle_click(
                    customdata=point.get("customdata"),
                    curve_number=int(point.get("curveNumber", 0)),
                    figure=figure,
                )
                cd = point.get("customdata")
                if isinstance(cd, dict) and isinstance(cd.get("pivot_id"), str):
                    selected = str(cd["pivot_id"])
        elif triggered == "hotkey-store" and isinstance(hotkey, dict):
            key = hotkey.get("key")
            if key == "A":
                controller.on_a_key()
            elif key == "D":
                controller.on_d_key()
            elif key == "F":
                controller.on_f_key()
            elif key == "ESC":
                controller.on_escape()
        elif triggered == "modal-confirm":
            _confirm_modal(controller, modal_choice)
        elif triggered == "modal-cancel":
            _cancel_modal(controller)
        elif isinstance(triggered, dict) and triggered.get("type") == "pick-pivot":
            selected = str(triggered.get("index") or selected)

        fig = controller.build_figure()
        fig_dict = fig.to_dict()
        fig_dict.setdefault("layout", {})["dragmode"] = _graph_dragmode(controller)
        title, body, options = _modal_view(controller)
        return (
            fig_dict,
            _state_text(controller),
            _feedback_text(controller),
            _mode_text(controller),
            _pivot_table(controller),
            title,
            body,
            options,
            download,
            selected,
        )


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
        controller.on_escape()
        return
    if modal.kind == "fill_permission":
        controller.confirm_fill_permission(allow=False)
    elif modal.kind == "pair_add":
        controller.confirm_pair_add(allow=False)
    else:
        controller.on_escape()
