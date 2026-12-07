"""T13-A-1 Y-axis AutoScale and visible OHLC high/low (view-only)."""

from __future__ import annotations

from datetime import UTC, date, datetime, timedelta
from decimal import Decimal

from app.application.controller import AnalysisController
from app.domain.models import Bar, MarketSnapshot
from app.ui.layout import build_layout
from app.visualization.kline import (
    apply_visible_y_autoscale,
    build_kline_figure,
    format_visible_extremes_label,
    parse_xaxis_range_from_relayout,
    visible_ohlc_extremes,
)


def _bar(day: date, bar_idx: int, *, high: float, low: float) -> Bar:
    mid = (high + low) / 2.0
    return Bar(
        date=day,
        bar_idx=bar_idx,
        open=mid,
        high=high,
        low=low,
        close=mid,
        volume=1000,
    )


def _snapshot() -> MarketSnapshot:
    days = []
    cursor = date(2024, 1, 2)
    while len(days) < 6:
        if cursor.weekday() < 5:
            days.append(cursor)
        cursor += timedelta(days=1)
    # Distinct extremes: global high at idx 1, global low at idx 4;
    # mid-window high at idx 2, mid-window low at idx 3.
    highs = [100.0, 130.0, 120.0, 110.0, 105.0, 115.0]
    lows = [90.0, 95.0, 100.0, 85.0, 70.0, 88.0]
    bars = tuple(_bar(days[i], i, high=highs[i], low=lows[i]) for i in range(6))
    return MarketSnapshot(
        snapshot_id="snap-yscale",
        ticker="2330.TW",
        exchange_tz="Asia/Taipei",
        currency="TWD",
        provider="synthetic",
        fetched_at=datetime(2024, 6, 1, 0, 0, tzinfo=UTC),
        actual_start=bars[0].date,
        actual_end=bars[-1].date,
        adjustment_mode="raw",
        bars=bars,
        quality_flags=("SESSION_VALIDATED", "SYNTHETIC"),
    )


def test_layout_exposes_visible_range_extremes_bar() -> None:
    raw = str(build_layout())
    assert "visible-range-bar" in raw


def test_visible_ohlc_extremes_full_range_uses_real_high_low() -> None:
    snap = _snapshot()
    extremes = visible_ohlc_extremes(snap, x_range=None)
    assert extremes is not None
    assert extremes.high == 130.0
    assert extremes.low == 70.0
    assert extremes.high_date == snap.bars[1].date.isoformat()
    assert extremes.low_date == snap.bars[4].date.isoformat()


def test_visible_ohlc_extremes_window_ignores_outside_bars() -> None:
    snap = _snapshot()
    # Category indices 2..3 only → high 120, low 85 (not global 130/70).
    extremes = visible_ohlc_extremes(snap, x_range=(1.5, 3.5))
    assert extremes is not None
    assert extremes.high == 120.0
    assert extremes.low == 85.0
    assert extremes.high_date == snap.bars[2].date.isoformat()
    assert extremes.low_date == snap.bars[3].date.isoformat()


def test_visible_ohlc_extremes_independent_of_zz_pivots() -> None:
    """Extremes come from OHLC bars only — not from pivot overlays."""
    snap = _snapshot()
    extremes = visible_ohlc_extremes(snap, x_range=(0.0, 5.0))
    assert extremes is not None
    # Even if a fictional pivot were higher, extremes stay at bar OHLC.
    assert extremes.high == max(b.high for b in snap.bars)
    assert extremes.low == min(b.low for b in snap.bars)


def test_build_figure_fits_y_to_full_ohlc_extremes() -> None:
    snap = _snapshot()
    fig = build_kline_figure(snap, ())
    extremes = visible_ohlc_extremes(snap, x_range=None)
    assert extremes is not None
    lo, hi = fig.layout.yaxis.range
    assert lo < extremes.low
    assert hi > extremes.high
    texts = [str(a.text) for a in (fig.layout.annotations or ())]
    assert any("最高" in t and "130" in t for t in texts)
    assert any("最低" in t and "70" in t for t in texts)


def test_apply_visible_y_autoscale_sets_padded_range_and_annotations() -> None:
    snap = _snapshot()
    fig = build_kline_figure(snap, ())
    extremes = visible_ohlc_extremes(snap, x_range=(1.5, 3.5))
    assert extremes is not None
    apply_visible_y_autoscale(fig, extremes, pad_ratio=0.05)
    yaxis = fig.layout.yaxis
    assert yaxis.autorange is False
    lo, hi = yaxis.range
    assert lo < extremes.low
    assert hi > extremes.high
    texts = [str(a.text) for a in (fig.layout.annotations or ())]
    assert any("最高" in t and "120" in t for t in texts)
    assert any("最低" in t and "85" in t for t in texts)


def test_format_visible_extremes_label_zh() -> None:
    snap = _snapshot()
    extremes = visible_ohlc_extremes(snap, x_range=None)
    label = format_visible_extremes_label(extremes)
    assert "最高" in label
    assert "最低" in label
    assert "130" in label
    assert "70" in label
    assert format_visible_extremes_label(None) == "可視最高／最低：—"


def test_parse_xaxis_range_from_relayout_variants() -> None:
    assert parse_xaxis_range_from_relayout(None) is None
    assert parse_xaxis_range_from_relayout({"xaxis.autorange": True}) is None
    assert parse_xaxis_range_from_relayout({"xaxis.range": [2.0, 4.0]}) == (2.0, 4.0)
    assert parse_xaxis_range_from_relayout({"xaxis.range[0]": 1.0, "xaxis.range[1]": 3.0}) == (
        1.0,
        3.0,
    )


def test_view_autoscale_does_not_change_revision_or_undo() -> None:
    ctrl = AnalysisController()
    assert ctrl.load_market(
        ticker="2330.TW",
        period="1y",
        threshold=Decimal("0.05"),
        le_window=5,
    )
    assert ctrl.workspace is not None
    rev0 = ctrl.workspace.committed.revision
    depth0 = ctrl.gui_state().undo_depth  # type: ignore[union-attr]
    assert ctrl.snapshot is not None
    extremes = visible_ohlc_extremes(ctrl.snapshot, x_range=(10.0, 40.0))
    fig = ctrl.build_figure()
    if extremes is not None:
        apply_visible_y_autoscale(fig, extremes)
    assert ctrl.workspace.committed.revision == rev0
    assert ctrl.gui_state().undo_depth == depth0  # type: ignore[union-attr]


def test_sync_figure_visible_yscale_from_prior_xaxis_range() -> None:
    from app.ui import callbacks as ui_callbacks

    snap = _snapshot()
    fig = build_kline_figure(snap, ())
    fig_dict = fig.to_dict()
    # Simulate user zoom on category axis covering indices 2..3.
    fig_dict.setdefault("layout", {}).setdefault("xaxis", {})["range"] = [1.5, 3.5]
    label = ui_callbacks._sync_figure_visible_yscale(fig_dict, snap)
    assert "120" in label
    assert "85" in label
    yrange = fig_dict["layout"]["yaxis"]["range"]
    assert yrange[0] < 85.0
    assert yrange[1] > 120.0
