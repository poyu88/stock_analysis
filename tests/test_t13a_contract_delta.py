"""T13-A-1 contract delta: unified ADD bar resolve, LOCK_TOGGLE, click under PAN."""

from __future__ import annotations

from datetime import UTC, date, datetime
from decimal import Decimal
from unittest.mock import MagicMock

from app.analytics.zigzag import make_zigzag_config
from app.application.click import resolve_graph_click
from app.application.controller import AnalysisController
from app.application.modes import DragTool, EditMode, apply_s_key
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

THRESHOLD = Decimal("0.05")
ALGO = "zigzag-v1"
SID = "s-delta"


def _snap() -> MarketSnapshot:
    bars = tuple(
        Bar(
            date=date(2026, 4, 14 + i),
            bar_idx=i,
            open=100.0,
            high=110.0 + 10 * i,
            low=90.0,
            close=105.0,
            volume=1,
        )
        for i in range(3)
    )
    # bar 1 = 2026-04-15 high 120 for synthetic; real case uses 2100
    return MarketSnapshot(
        snapshot_id="snap-delta",
        ticker="2330.TW",
        exchange_tz="Asia/Taipei",
        currency="TWD",
        provider="synthetic",
        fetched_at=datetime(2026, 6, 1, tzinfo=UTC),
        actual_start=bars[0].date,
        actual_end=bars[-1].date,
        adjustment_mode="raw",
        bars=bars,
        quality_flags=("SYNTHETIC",),
    )


def _pivot(
    snap: MarketSnapshot,
    bar_idx: int,
    ptype: PivotType,
    price: float,
    *,
    series: str | None = None,
) -> Pivot:
    series_id = series or f"{snap.ticker}|ZIGZAG|t{THRESHOLD}|{ALGO}"
    return Pivot(
        pivot_id=f"{snap.snapshot_id}|{series_id}|{bar_idx}|{ptype.value}",
        ticker=snap.ticker,
        snapshot_id=snap.snapshot_id,
        series_id=series_id,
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


def _ctrl() -> AnalysisController:
    snap = _snap()
    autos = (
        _pivot(snap, 0, PivotType.HIGH, 110.0),
        _pivot(snap, 2, PivotType.LOW, 90.0),
    )
    ws = open_analysis_session(
        session_id=SID,
        query=MarketQuery(ticker=snap.ticker, period="1y"),
        snapshot=snap,
        config=make_zigzag_config(THRESHOLD),
        auto_pivots=autos,
    )
    return AnalysisController(workspace=ws, snapshot=snap, reference_pivots=())


def test_apply_s_key_toggles_lock_mode() -> None:
    assert apply_s_key(EditMode.NAVIGATE) is EditMode.LOCK_TOGGLE
    assert apply_s_key(EditMode.LOCK_TOGGLE) is EditMode.NAVIGATE
    assert apply_s_key(EditMode.ADD_HIGH) is EditMode.LOCK_TOGGLE


def test_overlay_hit_resolves_bar_candidate_not_layer_block() -> None:
    figure = {
        "data": [
            {"meta": {"layer": "ohlc"}},
            {"meta": {"layer": "le_reference"}},
            {"meta": {"layer": "zz_auto"}},
        ]
    }
    for curve in (1, 2):
        result = resolve_graph_click(
            customdata={
                "target": "pivot",
                "session_id": SID,
                "revision": 1,
                "date": "2026-04-15",
                "bar_idx": 1,
                "pivot_id": "overlay-id-must-not-be-used-as-zz",
                "pivot_type": "HIGH",
                "series_id": "2330.TW|LOCAL_EXTREMA|w5|local-extrema-v1",
            },
            curve_number=curve,
            figure=figure,
            effective_pivots=(),
            expected_session_id=SID,
            expected_revision=1,
        )
        assert result.status == "ok"
        assert result.code == "BAR_CANDIDATE"
        assert result.date == date(2026, 4, 15)
        assert result.pivot_id is None


def test_add_high_from_le_and_auto_and_ohlc_unified() -> None:
    day = date(2026, 4, 15)
    for curve, layer in (
        (0, "ohlc"),
        (1, "le_reference"),
        (2, "zz_auto"),
    ):
        ctrl = _ctrl()
        ctrl.edit_mode = EditMode.ADD_HIGH
        ctrl.drag_tool = DragTool.PAN  # must NOT block single-click edit
        ctrl._apply_add = MagicMock()  # type: ignore[method-assign]
        figure = {
            "data": [
                {"meta": {"layer": "ohlc"}},
                {"meta": {"layer": "le_reference"}},
                {"meta": {"layer": "zz_auto"}},
            ]
        }
        cd: dict[str, object] = {
            "target": "bar" if layer == "ohlc" else "pivot",
            "session_id": SID,
            "revision": 1,
            "date": day.isoformat(),
            "bar_idx": 1,
        }
        if layer != "ohlc":
            cd["pivot_id"] = "overlay-x"
            cd["series_id"] = "LE_OR_AUTO"
        ctrl.handle_click(customdata=cd, curve_number=curve, figure=figure)
        ctrl._apply_add.assert_called_once_with(day, PivotType.HIGH)


def test_lock_toggle_click_effective_calls_lock_unlock() -> None:
    ctrl = _ctrl()
    ctrl.edit_mode = EditMode.LOCK_TOGGLE
    ctrl.drag_tool = DragTool.ZOOM
    target = ctrl.workspace.committed.effective_pivots[0]  # type: ignore[union-attr]
    ctrl.lock_unlock = MagicMock()  # type: ignore[method-assign]
    figure = {"data": [{"meta": {"layer": "zz_effective"}}]}
    ctrl.handle_click(
        customdata={
            "target": "pivot",
            "session_id": SID,
            "revision": 1,
            "date": target.date.isoformat(),
            "bar_idx": target.bar_idx,
            "pivot_id": target.pivot_id,
            "pivot_type": target.type.value,
        },
        curve_number=0,
        figure=figure,
    )
    assert ctrl.lock_unlock.called
    kwargs = ctrl.lock_unlock.call_args
    assert kwargs[0][0] == target.pivot_id


def test_remove_rejects_overlay_without_using_overlay_pivot_id() -> None:
    ctrl = _ctrl()
    ctrl.edit_mode = EditMode.REMOVE
    ctrl._apply_remove = MagicMock()  # type: ignore[method-assign]
    figure = {"data": [{"meta": {"layer": "le_reference"}}]}
    ctrl.handle_click(
        customdata={
            "target": "pivot",
            "session_id": SID,
            "revision": 1,
            "date": "2026-04-15",
            "bar_idx": 1,
            "pivot_id": "le-id",
        },
        curve_number=0,
        figure=figure,
    )
    ctrl._apply_remove.assert_not_called()
    assert ctrl.feedback.code in {"LAYER_NOT_EDITABLE", "REMOVE_REQUIRES_PIVOT"}


def test_customdata_list_same_length_as_pivot_schema_is_accepted() -> None:
    keys = [
        "target",
        "session_id",
        "revision",
        "snapshot_id",
        "date",
        "bar_idx",
        "series_id",
        "pivot_id",
        "pivot_type",
        "source",
        "status",
        "lock_label",
    ]
    values = [
        "pivot",
        SID,
        1,
        "snap",
        "2026-04-15",
        1,
        "2330.TW|LOCAL_EXTREMA|w5|x",
        "le-id",
        "HIGH",
        "AUTO",
        "CONFIRMED",
        "—",
    ]
    result = resolve_graph_click(
        customdata=values,
        curve_number=0,
        figure={"data": [{"meta": {"layer": "le_reference"}}]},
        effective_pivots=(),
        expected_session_id=SID,
        expected_revision=1,
    )
    assert result.status == "ok"
    assert result.code == "BAR_CANDIDATE"
    assert result.date == date(2026, 4, 15)
    assert list(keys)  # schema documented for zip defense
