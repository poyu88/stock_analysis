"""Factory for the single Dash application (SPEC §9)."""

from __future__ import annotations

from pathlib import Path

from dash import Dash

from app.application.controller import AnalysisController
from app.ui.callbacks import register_callbacks
from app.ui.layout import build_layout

_ASSETS = Path(__file__).resolve().parent / "assets"


def create_app(*, controller: AnalysisController | None = None) -> Dash:
    """Create the T13-A Dash app without starting a server.

    Args:
        controller: Optional injected controller (tests); default creates a new one.

    Returns:
        Configured ``Dash`` instance. Caller starts the server explicitly.
    """
    ctrl = controller if controller is not None else AnalysisController()
    app = Dash(
        __name__,
        assets_folder=str(_ASSETS),
        suppress_callback_exceptions=True,
        title="stock_analysis — pivot editor",
    )
    app.layout = build_layout()
    register_callbacks(app, ctrl)
    # Stash for tests / debugging (not a second engine).
    app.analysis_controller = ctrl  # type: ignore[attr-defined]
    return app
