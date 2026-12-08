"""T13-A-2 D1: GUI query fields sync with committed Session (minimal)."""

from __future__ import annotations

from dataclasses import replace
from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest
from dash import no_update
from tests.test_t13a2_checkpoint import THRESHOLD, _commit_add_low, _seeded

from app.application.controller import AnalysisController
from app.domain.models import MarketQuery
from app.editing.workspace import SessionWorkspace
from app.ui import callbacks as ui_callbacks
from app.ui.create_app import create_app
from app.ui.layout import build_layout


def _walk(node: Any) -> list[Any]:
    found = [node]
    children = getattr(node, "children", None)
    if children is None:
        return found
    if not isinstance(children, (list, tuple)):
        children = [children]
    for child in children:
        found.extend(_walk(child))
    return found


def _by_id(nodes: list[Any], component_id: str) -> Any:
    for node in nodes:
        if getattr(node, "id", None) == component_id:
            return node
    raise AssertionError(f"component id not found: {component_id}")


def _seed_nondefault(path: Path) -> AnalysisController:
    """Checkpoint with non-default period / %ZZ / LE (ticker stays synthetic)."""
    ctrl = _seeded(path)
    assert ctrl.workspace is not None
    committed = ctrl.workspace.committed
    new_query = MarketQuery(ticker=committed.active_query.ticker, period="2y")
    ctrl.workspace = SessionWorkspace(
        committed=replace(committed, active_query=new_query),
        undo_stack=ctrl.workspace.undo_stack,
    )
    ctrl.le_window = 7
    assert ctrl.reconfigure(Decimal("0.06")) is True
    assert ctrl.zz_threshold == Decimal("0.06")
    assert ctrl.workspace.committed.active_query.period == "2y"
    assert path.is_file()
    return ctrl


def test_d1_undo_reconfigure_persist_restart_gui_shows_committed_percent(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """5%→6%→Undo→close→restart: layout %ZZ matches committed 5%."""
    path = tmp_path / "session_checkpoint.json"
    ctrl = _seeded(path)
    assert ctrl.reconfigure(Decimal("0.06")) is True
    thr_out, _outs = ui_callbacks.query_outputs_after_undo(ctrl)
    assert thr_out == pytest.approx(5.0)
    assert ctrl.zz_threshold == THRESHOLD
    assert path.is_file()
    monkeypatch.setenv("STOCK_ANALYSIS_CHECKPOINT_PATH", str(path))
    app = create_app()
    nodes = _walk(app.layout)
    assert float(_by_id(nodes, "threshold-input").value) == pytest.approx(5.0)


def test_d1_create_app_layout_mirrors_restored_nondefault_params(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    path = tmp_path / "session_checkpoint.json"
    _seed_nondefault(path)
    monkeypatch.setenv("STOCK_ANALYSIS_CHECKPOINT_PATH", str(path))
    app = create_app()
    ctrl = app.analysis_controller  # type: ignore[attr-defined]
    assert ctrl.restored_from_checkpoint is True
    assert ctrl.zz_threshold == Decimal("0.06")
    assert ctrl.le_window == 7
    assert ctrl.workspace is not None
    assert ctrl.workspace.committed.active_query.period == "2y"

    nodes = _walk(app.layout)
    assert _by_id(nodes, "ticker-input").value == "2330.TW"
    assert _by_id(nodes, "period-dropdown").value == "2y"
    assert float(_by_id(nodes, "threshold-input").value) == pytest.approx(6.0)
    assert int(_by_id(nodes, "le-window-input").value) == 7


def test_d1_undo_reconfigure_emits_threshold_percent_sync(tmp_path: Path) -> None:
    path = tmp_path / "session_checkpoint.json"
    ctrl = _seeded(path)
    assert ctrl.reconfigure(Decimal("0.06")) is True
    before_rev = ctrl.workspace.committed.revision  # type: ignore[union-attr]
    thr_out, all_outs = ui_callbacks.query_outputs_after_undo(ctrl)
    assert thr_out == pytest.approx(5.0)
    assert all_outs[0] is no_update  # ticker untouched on undo
    assert all_outs[1] is no_update
    assert all_outs[2] == pytest.approx(5.0)
    assert all_outs[3] is no_update
    assert ctrl.zz_threshold == THRESHOLD
    assert ctrl.workspace is not None
    assert ctrl.workspace.committed.revision == before_rev + 1


def test_d1_undo_without_threshold_change_does_not_overwrite_inputs(
    tmp_path: Path,
) -> None:
    path = tmp_path / "session_checkpoint.json"
    ctrl = _seeded(path)
    _commit_add_low(ctrl)
    before_thr = ctrl.zz_threshold
    thr_out, all_outs = ui_callbacks.query_outputs_after_undo(ctrl)
    assert thr_out is no_update
    assert all(item is no_update for item in all_outs)
    assert ctrl.zz_threshold == before_thr


def test_d1_mode_or_render_transition_does_not_sync_query_inputs() -> None:
    outs = ui_callbacks.query_outputs_for_trigger(
        triggered="hotkey-store",
        controller=AnalysisController(),
        threshold_changed=False,
        loaded_or_reconfigured=False,
    )
    assert outs == (no_update, no_update, no_update, no_update)


def test_d1_build_layout_accepts_explicit_query_defaults() -> None:
    tree = build_layout(
        ticker="2454.TW",
        period="3y",
        threshold_percent=8.5,
        le_window=9,
    )
    nodes = _walk(tree)
    assert _by_id(nodes, "ticker-input").value == "2454.TW"
    assert _by_id(nodes, "period-dropdown").value == "3y"
    assert float(_by_id(nodes, "threshold-input").value) == pytest.approx(8.5)
    assert int(_by_id(nodes, "le-window-input").value) == 9
