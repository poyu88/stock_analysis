"""Factory for the single Dash application (SPEC §9)."""

from __future__ import annotations

from pathlib import Path

from dash import Dash

from app.application.controller import AnalysisController
from app.ui.callbacks import committed_query_input_values, register_callbacks
from app.ui.layout import build_layout

_ASSETS = Path(__file__).resolve().parent / "assets"


def create_app(
    *,
    controller: AnalysisController | None = None,
    restore_checkpoint: bool = True,
) -> Dash:
    """Create the T13-A Dash app without starting a server.

    Args:
        controller: Optional injected controller (tests); default creates a new one.
        restore_checkpoint: When True and controller has no workspace, try P2 restore.

    Returns:
        Configured ``Dash`` instance. Caller starts the server explicitly.
    """
    ctrl = controller if controller is not None else AnalysisController()
    if restore_checkpoint and ctrl.workspace is None:
        ctrl.try_restore_on_boot()
    app = Dash(
        __name__,
        assets_folder=str(_ASSETS),
        suppress_callback_exceptions=True,
        title="stock_analysis — pivot editor",
    )
    ticker, period, threshold_percent, le_window = committed_query_input_values(ctrl)
    app.layout = build_layout(
        ticker=ticker,
        period=period,
        threshold_percent=threshold_percent,
        le_window=le_window,
    )
    register_callbacks(app, ctrl)
    # Stash for tests / debugging (not a second engine).
    app.analysis_controller = ctrl  # type: ignore[attr-defined]
    return app
