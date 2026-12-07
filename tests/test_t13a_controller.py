"""T13-A-1 controller tests with synthetic snapshots (no network)."""

from __future__ import annotations

from datetime import UTC, date, datetime, timedelta
from decimal import Decimal

from app.analytics.zigzag import make_zigzag_config, zigzag_series_id
from app.application.controller import AnalysisController
from app.application.modes import DragTool, EditMode
from app.domain.models import (
    Bar,
    MarketQuery,
    MarketSnapshot,
    Pivot,
    PivotSource,
    PivotStatus,
    PivotType,
)
from app.editing.workspace import open_analysis_session
from app.ui.create_app import create_app

THRESHOLD = Decimal("0.05")
ALGO = "zigzag-v1"
SID = "test-session"


def _trading_days(start: date, count: int) -> list[date]:
    days: list[date] = []
    cursor = start
    while len(days) < count:
        if cursor.weekday() < 5:
            days.append(cursor)
        cursor += timedelta(days=1)
    return days


def _snapshot(highs: list[float], lows: list[float]) -> MarketSnapshot:
    days = _trading_days(date(2024, 1, 2), len(highs))
    bars = tuple(
        Bar(
            date=days[i],
            bar_idx=i,
            open=(highs[i] + lows[i]) / 2,
            high=highs[i],
            low=lows[i],
            close=(highs[i] + lows[i]) / 2,
            volume=1000,
        )
        for i in range(len(highs))
    )
    return MarketSnapshot(
        snapshot_id="synthetic-t13a",
        ticker="2330.TW",
        exchange_tz="Asia/Taipei",
        currency="TWD",
        provider="synthetic",
        fetched_at=datetime(2024, 6, 1, tzinfo=UTC),
        actual_start=bars[0].date,
        actual_end=bars[-1].date,
        adjustment_mode="raw",
        bars=bars,
        quality_flags=("SESSION_VALIDATED",),
    )


def _pivot(
    snap: MarketSnapshot,
    series: str,
    bar_idx: int,
    ptype: PivotType,
    price: float,
) -> Pivot:
    return Pivot(
        pivot_id=f"{snap.snapshot_id}|{series}|{bar_idx}|{ptype.value}",
        ticker=snap.ticker,
        snapshot_id=snap.snapshot_id,
        series_id=series,
        date=snap.bars[bar_idx].date,
        bar_idx=bar_idx,
        type=ptype,
        price=price,
        source=PivotSource.AUTO,
        status=PivotStatus.CONFIRMED,
        confirmed_at_date=snap.bars[bar_idx].date,
        window=None,
        threshold=THRESHOLD,
        algorithm_version=ALGO,
    )


def _seeded_controller() -> AnalysisController:
    snap = _snapshot(
        highs=[120.0, 115.0, 110.0, 150.0, 140.0],
        lows=[100.0, 105.0, 90.0, 130.0, 125.0],
    )
    series = zigzag_series_id(snap.ticker, THRESHOLD, ALGO)
    autos = (
        _pivot(snap, series, 0, PivotType.HIGH, 120.0),
        _pivot(snap, series, 2, PivotType.LOW, 90.0),
        _pivot(snap, series, 3, PivotType.HIGH, 150.0),
    )
    ws = open_analysis_session(
        session_id=SID,
        query=MarketQuery(ticker=snap.ticker, period="1y"),
        snapshot=snap,
        config=make_zigzag_config(THRESHOLD),
        auto_pivots=autos,
    )
    ctrl = AnalysisController(workspace=ws, snapshot=snap, reference_pivots=())
    return ctrl


def test_add_low_from_bar_click_commits() -> None:
    """ADD LOW after terminal HIGH@3 on bar 4 (same pattern as T07 U01)."""
    ctrl = _seeded_controller()
    ctrl.edit_mode = EditMode.ADD_LOW
    day = ctrl.snapshot.bars[4].date  # type: ignore[union-attr]
    fig = {
        "data": [
            {"name": "ohlc"},
            {"name": "zz_effective"},
        ]
    }
    before = ctrl.workspace.committed.revision  # type: ignore[union-attr]
    ctrl.handle_click(
        customdata={
            "target": "bar",
            "session_id": SID,
            "revision": before,
            "snapshot_id": "synthetic-t13a",
            "date": day.isoformat(),
            "bar_idx": 4,
        },
        curve_number=0,
        figure=fig,
    )
    assert ctrl.workspace is not None
    assert ctrl.feedback.status == "SUCCESS", ctrl.feedback
    assert ctrl.workspace.committed.revision == before + 1
    assert ctrl.edit_mode is EditMode.ADD_LOW  # continuous mode


def test_drag_tool_allows_single_click_edit() -> None:
    """R2: PAN/ZOOM mode itself must not block normal single-click edits."""
    ctrl = _seeded_controller()
    ctrl.edit_mode = EditMode.ADD_HIGH
    ctrl.drag_tool = DragTool.PAN
    before = ctrl.workspace.committed.revision  # type: ignore[union-attr]
    day = ctrl.snapshot.bars[1].date  # type: ignore[union-attr]
    ctrl.handle_click(
        customdata={
            "target": "bar",
            "session_id": SID,
            "revision": before,
            "date": day.isoformat(),
            "bar_idx": 1,
        },
        curve_number=0,
        figure={"data": [{"meta": {"layer": "ohlc"}}]},
    )
    # Edit path ran (engine may SUCCESS or CONFLICT); never DRAG_ACTIVE gate.
    assert ctrl.feedback.code != "DRAG_ACTIVE"
    assert ctrl.drag_tool is DragTool.PAN


def test_f_does_not_clear_edit_mode() -> None:
    ctrl = _seeded_controller()
    ctrl.edit_mode = EditMode.ADD_LOW
    ctrl.on_f_key()
    assert ctrl.drag_tool is DragTool.PAN
    assert ctrl.edit_mode is EditMode.ADD_LOW
    ctrl.on_a_key()
    # A cycles edit mode only; drag tool stays (R2 separation).
    assert ctrl.drag_tool is DragTool.PAN
    assert ctrl.edit_mode is EditMode.NAVIGATE


def test_undo_after_add() -> None:
    ctrl = _seeded_controller()
    ctrl.edit_mode = EditMode.ADD_LOW
    day = ctrl.snapshot.bars[4].date  # type: ignore[union-attr]
    rev0 = ctrl.workspace.committed.revision  # type: ignore[union-attr]
    ctrl.handle_click(
        customdata={
            "target": "bar",
            "session_id": SID,
            "revision": rev0,
            "date": day.isoformat(),
            "bar_idx": 4,
        },
        curve_number=0,
        figure={"data": [{"name": "ohlc"}]},
    )
    assert ctrl.feedback.status == "SUCCESS", ctrl.feedback
    assert ctrl.workspace.committed.revision == rev0 + 1  # type: ignore[union-attr]
    ctrl.undo()
    assert ctrl.workspace.committed.revision == rev0 + 2  # type: ignore[union-attr]
    assert len(ctrl.workspace.undo_stack) == 0  # type: ignore[union-attr]


def test_export_csv_uses_committed_revision() -> None:
    ctrl = _seeded_controller()
    result = ctrl.export_csv()
    assert result is not None
    assert result.revision == ctrl.workspace.committed.revision  # type: ignore[union-attr]
    assert result.session_id == SID
    assert result.csv_bytes.startswith(b"\xef\xbb\xbf") or b"ticker" in result.csv_bytes


def test_create_app_does_not_start_server_and_exposes_controller() -> None:
    app = create_app()
    assert app.layout is not None
    assert hasattr(app, "analysis_controller")
    # import app still must not load dash — tested separately via bootstrap


def test_import_app_still_avoids_dash() -> None:
    import importlib
    import sys

    import app as app_pkg

    before = set(sys.modules)
    importlib.reload(app_pkg)
    newly = set(sys.modules) - before
    assert "dash" not in newly
