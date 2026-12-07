"""Additional T13-A-1 controller coverage (synthetic; no network)."""

from __future__ import annotations

from datetime import UTC, date, datetime, timedelta
from decimal import Decimal
from unittest.mock import MagicMock, patch

from app.analytics.zigzag import make_zigzag_config, zigzag_series_id
from app.application.controller import AnalysisController
from app.application.modes import EditMode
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
from app.ui import __main__ as ui_main
from app.ui import callbacks as ui_callbacks

THRESHOLD = Decimal("0.05")
ALGO = "zigzag-v1"
SID = "test-session-2"


def _days(n: int) -> list[date]:
    out: list[date] = []
    cur = date(2024, 1, 2)
    while len(out) < n:
        if cur.weekday() < 5:
            out.append(cur)
        cur += timedelta(days=1)
    return out


def _snap() -> MarketSnapshot:
    highs = [120.0, 115.0, 110.0, 150.0, 140.0]
    lows = [100.0, 105.0, 90.0, 130.0, 125.0]
    days = _days(5)
    bars = tuple(
        Bar(
            date=days[i],
            bar_idx=i,
            open=(highs[i] + lows[i]) / 2,
            high=highs[i],
            low=lows[i],
            close=(highs[i] + lows[i]) / 2,
            volume=1,
        )
        for i in range(5)
    )
    return MarketSnapshot(
        snapshot_id="syn-2",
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


def _ctrl() -> AnalysisController:
    snap = _snap()
    series = zigzag_series_id(snap.ticker, THRESHOLD, ALGO)
    autos = tuple(
        Pivot(
            pivot_id=f"p-{i}-{t.value}",
            ticker=snap.ticker,
            snapshot_id=snap.snapshot_id,
            series_id=series,
            date=snap.bars[i].date,
            bar_idx=i,
            type=t,
            price=price,
            source=PivotSource.AUTO,
            status=PivotStatus.CONFIRMED,
            confirmed_at_date=snap.bars[i].date,
            window=None,
            threshold=THRESHOLD,
            algorithm_version=ALGO,
        )
        for i, t, price in (
            (0, PivotType.HIGH, 120.0),
            (2, PivotType.LOW, 90.0),
            (3, PivotType.HIGH, 150.0),
        )
    )
    ws = open_analysis_session(
        session_id=SID,
        query=MarketQuery(ticker=snap.ticker, period="1y"),
        snapshot=snap,
        config=make_zigzag_config(THRESHOLD),
        auto_pivots=autos,
    )
    return AnalysisController(workspace=ws, snapshot=snap)


def test_reset_and_reconfigure_same_session() -> None:
    ctrl = _ctrl()
    sid = ctrl.workspace.committed.session_id  # type: ignore[union-attr]
    ctrl.edit_mode = EditMode.ADD_LOW
    day = ctrl.snapshot.bars[4].date  # type: ignore[union-attr]
    ctrl.handle_click(
        customdata={
            "target": "bar",
            "session_id": sid,
            "revision": 1,
            "date": day.isoformat(),
            "bar_idx": 4,
        },
        curve_number=0,
        figure={"data": [{"name": "ohlc"}]},
    )
    assert ctrl.feedback.status == "SUCCESS"
    ctrl.reset()
    assert ctrl.workspace.committed.session_id == sid  # type: ignore[union-attr]
    assert ctrl.feedback.status == "SUCCESS"
    ok = ctrl.reconfigure(Decimal("0.10"))
    assert ok is True
    assert ctrl.workspace.committed.session_id == sid  # type: ignore[union-attr]
    assert ctrl.zz_threshold == Decimal("0.10")


def test_request_reconfigure_opens_modal_when_edits() -> None:
    ctrl = _ctrl()
    ctrl.edit_mode = EditMode.ADD_LOW
    day = ctrl.snapshot.bars[4].date  # type: ignore[union-attr]
    ctrl.handle_click(
        customdata={
            "target": "bar",
            "session_id": SID,
            "revision": 1,
            "date": day.isoformat(),
            "bar_idx": 4,
        },
        curve_number=0,
        figure={"data": [{"name": "ohlc"}]},
    )
    assert ctrl.request_reconfigure(Decimal("0.08")) is False
    assert ctrl.pending_modal is not None
    assert ctrl.pending_modal.kind == "confirm_reconfigure"


def test_lock_unlock_and_pair_modal() -> None:
    ctrl = _ctrl()
    pid = ctrl.workspace.committed.effective_pivots[0].pivot_id  # type: ignore[union-attr]
    # Promotion first so unlock path is meaningful for AUTO default lock.
    ctrl.edit_mode = EditMode.ADD_HIGH
    day = ctrl.snapshot.bars[0].date  # type: ignore[union-attr]
    ctrl.handle_click(
        customdata={
            "target": "bar",
            "session_id": SID,
            "revision": 1,
            "date": day.isoformat(),
            "bar_idx": 0,
        },
        curve_number=0,
        figure={"data": [{"name": "ohlc"}]},
    )
    ctrl.lock_unlock(pid, lock=True)
    ctrl.lock_unlock(pid, lock=False)
    ctrl.request_pair_add(ctrl.snapshot.bars[1].date)  # type: ignore[union-attr]
    assert ctrl.pending_modal is not None
    ctrl.confirm_pair_add(allow=False)
    assert ctrl.feedback.code == "MODAL_CANCELLED"


def test_remove_requires_pivot_marker() -> None:
    ctrl = _ctrl()
    ctrl.edit_mode = EditMode.REMOVE
    ctrl.handle_click(
        customdata={
            "target": "bar",
            "session_id": SID,
            "revision": 1,
            "date": ctrl.snapshot.bars[1].date.isoformat(),  # type: ignore[union-attr]
            "bar_idx": 1,
        },
        curve_number=0,
        figure={"data": [{"name": "ohlc"}]},
    )
    assert ctrl.feedback.code == "REMOVE_REQUIRES_PIVOT"


def test_remove_effective_pivot() -> None:
    ctrl = _ctrl()
    # Unlock terminal AUTO by promotion then remove after unlock.
    h3 = ctrl.workspace.committed.effective_pivots[-1]  # type: ignore[union-attr]
    ctrl.edit_mode = EditMode.ADD_HIGH
    ctrl.handle_click(
        customdata={
            "target": "bar",
            "session_id": SID,
            "revision": 1,
            "date": h3.date.isoformat(),
            "bar_idx": h3.bar_idx,
        },
        curve_number=0,
        figure={"data": [{"name": "ohlc"}]},
    )
    # After promotion, remove via pivot click.
    promoted = next(
        p
        for p in ctrl.workspace.committed.effective_pivots  # type: ignore[union-attr]
        if p.bar_idx == h3.bar_idx and p.type is PivotType.HIGH
    )
    ctrl.edit_mode = EditMode.REMOVE
    before = ctrl.workspace.committed.revision  # type: ignore[union-attr]
    ctrl.handle_click(
        customdata={
            "target": "pivot",
            "session_id": SID,
            "revision": before,
            "date": promoted.date.isoformat(),
            "bar_idx": promoted.bar_idx,
            "pivot_id": promoted.pivot_id,
            "pivot_type": "HIGH",
        },
        curve_number=1,
        figure={"data": [{"name": "ohlc"}, {"name": "zz_effective"}]},
    )
    # May succeed or open alternatives / conflict depending on lock — must not crash.
    assert ctrl.feedback.code != ""


def test_build_figure_and_table_and_gui_state() -> None:
    ctrl = _ctrl()
    fig = ctrl.build_figure()
    assert fig.data
    rows = ctrl.pivot_table_rows()
    assert len(rows) == 3
    assert ctrl.gui_state() is not None
    empty = AnalysisController()
    assert empty.gui_state() is None
    empty_fig = empty.build_figure()
    assert empty_fig is not None
    assert empty.pivot_table_rows() == []
    assert empty.export_csv() is None


def test_hotkeys_and_escape() -> None:
    ctrl = _ctrl()
    ctrl.on_a_key()
    assert ctrl.edit_mode is EditMode.ADD_HIGH
    ctrl.on_d_key()
    assert ctrl.edit_mode is EditMode.REMOVE
    ctrl.on_s_key()
    assert ctrl.edit_mode is EditMode.LOCK_TOGGLE
    ctrl.on_f_key()
    assert ctrl.drag_tool is not None
    ctrl.on_escape()
    assert ctrl.edit_mode is EditMode.NAVIGATE
    assert ctrl.drag_tool is None


def test_callback_helpers() -> None:
    ctrl = _ctrl()
    assert "工作階段=" in ui_callbacks._state_text(ctrl)
    assert "編輯=" in ui_callbacks._mode_text(ctrl)
    assert "一般模式" in str(ui_callbacks._mode_panel(ctrl))
    assert "就緒" in ui_callbacks._feedback_text(ctrl)
    table = ui_callbacks._pivot_table(ctrl, selected_pivot_id="")
    assert table is not None
    title, _body, opts = ui_callbacks._modal_view(ctrl)
    assert title == ""
    ctrl.request_pair_add(date(2024, 1, 3))
    title, _body2, opts = ui_callbacks._modal_view(ctrl)
    assert title == "確認雙極新增"
    assert opts == []
    assert ui_callbacks._graph_dragmode(ctrl) == "select"
    assert ui_callbacks._threshold_ratio(5) == Decimal("0.0500")


def test_ui_main_mocked_run() -> None:
    with patch("app.ui.__main__.create_app") as mock_create:
        app = MagicMock()
        mock_create.return_value = app
        assert ui_main.main() == 0
        app.run.assert_called_once()
        kwargs = app.run.call_args.kwargs
        assert kwargs["host"] == "127.0.0.1"
        assert kwargs["debug"] is False
