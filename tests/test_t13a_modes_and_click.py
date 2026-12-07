"""T13-A-1 unit tests: tool modes and N4/N5 click resolution."""

from __future__ import annotations

from datetime import UTC, date, datetime
from decimal import Decimal

from app.analytics.zigzag import zigzag_series_id
from app.application.click import resolve_graph_click
from app.application.modes import (
    DragTool,
    EditMode,
    apply_a_key,
    apply_d_key,
    apply_escape,
    apply_f_key,
    apply_s_key,
)
from app.domain.models import (
    MarketSnapshot,
    Pivot,
    PivotSource,
    PivotStatus,
    PivotType,
)

THRESHOLD = Decimal("0.05")
ALGO = "zigzag-v1"


def test_a_key_cycles_add_high_add_low_navigate() -> None:
    assert apply_a_key(EditMode.NAVIGATE) is EditMode.ADD_HIGH
    assert apply_a_key(EditMode.ADD_HIGH) is EditMode.ADD_LOW
    assert apply_a_key(EditMode.ADD_LOW) is EditMode.NAVIGATE
    assert apply_a_key(EditMode.REMOVE) is EditMode.ADD_HIGH


def test_d_key_toggles_remove_and_cuts_from_add() -> None:
    assert apply_d_key(EditMode.NAVIGATE) is EditMode.REMOVE
    assert apply_d_key(EditMode.REMOVE) is EditMode.NAVIGATE
    assert apply_d_key(EditMode.ADD_HIGH) is EditMode.REMOVE
    assert apply_d_key(EditMode.ADD_LOW) is EditMode.REMOVE


def test_s_key_toggles_lock_toggle() -> None:
    assert apply_s_key(EditMode.NAVIGATE) is EditMode.LOCK_TOGGLE
    assert apply_s_key(EditMode.LOCK_TOGGLE) is EditMode.NAVIGATE
    assert apply_s_key(EditMode.ADD_HIGH) is EditMode.LOCK_TOGGLE
    assert apply_s_key(EditMode.REMOVE) is EditMode.LOCK_TOGGLE


def test_f_key_toggles_pan_zoom_without_edit_side_effects() -> None:
    assert apply_f_key(None) is DragTool.PAN
    assert apply_f_key(DragTool.PAN) is DragTool.ZOOM
    assert apply_f_key(DragTool.ZOOM) is DragTool.PAN


def test_escape_returns_navigate_and_clears_drag() -> None:
    mode, drag = apply_escape()
    assert mode is EditMode.NAVIGATE
    assert drag is None


def _pivot(day: date, bar_idx: int, ptype: PivotType, pivot_id: str) -> Pivot:
    series = zigzag_series_id("2330.TW", THRESHOLD, ALGO)
    return Pivot(
        pivot_id=pivot_id,
        ticker="2330.TW",
        snapshot_id="snap",
        series_id=series,
        date=day,
        bar_idx=bar_idx,
        type=ptype,
        price=100.0,
        source=PivotSource.AUTO,
        status=PivotStatus.CONFIRMED,
        confirmed_at_date=day,
        window=None,
        threshold=THRESHOLD,
        algorithm_version=ALGO,
    )


def test_n4_overlay_resolves_bar_candidate_without_pivot_id() -> None:
    figure = {"data": [{"name": "zz_auto"}, {"name": "le_reference"}]}
    for curve, _name in ((0, "zz_auto"), (1, "le_reference")):
        result = resolve_graph_click(
            customdata={
                "target": "pivot",
                "session_id": "s1",
                "revision": 1,
                "date": "2024-01-02",
                "bar_idx": 0,
                "pivot_id": "p1",
            },
            curve_number=curve,
            figure=figure,
            effective_pivots=(),
            expected_session_id="s1",
            expected_revision=1,
        )
        assert result.status == "ok"
        assert result.code == "BAR_CANDIDATE"
        assert result.date == date(2024, 1, 2)
        assert result.pivot_id is None


def test_n4_stale_revision_rejected() -> None:
    result = resolve_graph_click(
        customdata={
            "target": "bar",
            "session_id": "s1",
            "revision": 1,
            "date": "2024-01-02",
            "bar_idx": 0,
        },
        curve_number=0,
        figure={"data": [{"name": "ohlc"}]},
        effective_pivots=(),
        expected_session_id="s1",
        expected_revision=2,
    )
    assert result.status == "reject"
    assert result.code == "STALE_REVISION"


def test_n5_ambiguous_same_bar_requires_choice() -> None:
    day = date(2024, 1, 3)
    pivots = (
        _pivot(day, 1, PivotType.HIGH, "h1"),
        _pivot(day, 1, PivotType.LOW, "l1"),
    )
    result = resolve_graph_click(
        customdata={
            "target": "pivot",
            "session_id": "s1",
            "revision": 1,
            "date": day.isoformat(),
            "bar_idx": 1,
        },
        curve_number=0,
        figure={"data": [{"name": "zz_effective"}]},
        effective_pivots=pivots,
        expected_session_id="s1",
        expected_revision=1,
    )
    assert result.status == "ambiguous"
    assert result.code == "SAME_BAR_AMBIGUOUS"
    assert len(result.candidates) == 2


def test_n5_unique_pivot_id_resolves_directly() -> None:
    day = date(2024, 1, 3)
    pivots = (
        _pivot(day, 1, PivotType.HIGH, "h1"),
        _pivot(day, 1, PivotType.LOW, "l1"),
    )
    result = resolve_graph_click(
        customdata={
            "target": "pivot",
            "session_id": "s1",
            "revision": 1,
            "date": day.isoformat(),
            "bar_idx": 1,
            "pivot_id": "l1",
            "pivot_type": "LOW",
        },
        curve_number=0,
        figure={"data": [{"name": "zz_effective"}]},
        effective_pivots=pivots,
        expected_session_id="s1",
        expected_revision=1,
    )
    assert result.status == "ok"
    assert result.pivot_id == "l1"
    assert result.pivot_type is PivotType.LOW


def test_empty_snapshot_helper_not_required_for_import() -> None:
    # Smoke: MarketSnapshot empty shell used by controller figure path.
    snap = MarketSnapshot(
        snapshot_id="empty",
        ticker="NONE",
        exchange_tz="Asia/Taipei",
        currency="TWD",
        provider="none",
        fetched_at=datetime(2024, 1, 1, tzinfo=UTC),
        actual_start=None,
        actual_end=None,
        adjustment_mode="raw",
        bars=(),
        quality_flags=("EMPTY",),
    )
    assert snap.bars == ()
