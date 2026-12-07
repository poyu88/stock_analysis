"""T08 K-line figure factory tests (FR-02 / SPEC §8.1; synthetic only).

Browser behaviour remains T13-A. This suite does not claim full V02 PASS.
"""

from __future__ import annotations

from datetime import UTC, date, datetime, timedelta
from decimal import Decimal

import pytest

from app.domain.models import (
    Bar,
    MarketSnapshot,
    Pivot,
    PivotSource,
    PivotStatus,
    PivotType,
)
from app.visualization.kline import KlineClickContext, build_kline_figure


def _bar(day: date, bar_idx: int, *, high: float, low: float, close: float) -> Bar:
    open_ = (high + low) / 2.0
    return Bar(
        date=day,
        bar_idx=bar_idx,
        open=open_,
        high=high,
        low=low,
        close=close,
        volume=1000,
    )


def _trading_days(start: date, count: int) -> list[date]:
    days: list[date] = []
    cursor = start
    while len(days) < count:
        if cursor.weekday() < 5:
            days.append(cursor)
        cursor += timedelta(days=1)
    return days


def _snapshot(
    n: int = 5, *, ticker: str = "2330.TW", snapshot_id: str = "snap-t08"
) -> MarketSnapshot:
    days = _trading_days(date(2024, 1, 2), n)
    # Ensure Fri→Mon gap exists in calendar without inserting weekend bars.
    bars = tuple(_bar(days[i], i, high=100.0 + i, low=90.0 + i, close=95.0 + i) for i in range(n))
    return MarketSnapshot(
        snapshot_id=snapshot_id,
        ticker=ticker,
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


def _empty_snapshot() -> MarketSnapshot:
    return MarketSnapshot(
        snapshot_id="snap-empty",
        ticker="2330.TW",
        exchange_tz="Asia/Taipei",
        currency="TWD",
        provider="synthetic",
        fetched_at=datetime(2024, 6, 1, 0, 0, tzinfo=UTC),
        actual_start=None,
        actual_end=None,
        adjustment_mode="raw",
        bars=(),
        quality_flags=("NO_DATA", "SYNTHETIC"),
    )


def _pivot(
    snap: MarketSnapshot,
    *,
    bar_idx: int,
    pivot_type: PivotType,
    source: PivotSource,
    status: PivotStatus,
    series_id: str = "2330.TW|ZIGZAG|t0.05|zigzag-v1",
    price: float | None = None,
) -> Pivot:
    bar = snap.bars[bar_idx]
    resolved = (
        price if price is not None else (bar.high if pivot_type is PivotType.HIGH else bar.low)
    )
    return Pivot(
        pivot_id=f"{snap.snapshot_id}|{series_id}|{bar_idx}|{pivot_type.value}",
        ticker=snap.ticker,
        snapshot_id=snap.snapshot_id,
        series_id=series_id,
        date=bar.date,
        bar_idx=bar_idx,
        type=pivot_type,
        price=resolved,
        source=source,
        status=status,
        confirmed_at_date=bar.date if status is PivotStatus.CONFIRMED else None,
        window=None,
        threshold=Decimal("0.05"),
        algorithm_version="zigzag-v1",
    )


def _trace_by_name(fig: object, name: str) -> object:
    """Resolve a trace by machine layer id (``meta.layer``) or legacy ``name``."""
    matches = []
    for trace in fig.data:
        meta = getattr(trace, "meta", None) or {}
        layer = meta.get("layer") if isinstance(meta, dict) else None
        if layer == name or getattr(trace, "name", None) == name:
            matches.append(trace)
    assert len(matches) == 1, f"expected one trace for layer {name!r}, got {len(matches)}"
    return matches[0]


def test_ohlc_matches_snapshot_and_no_weekend_bars() -> None:
    snap = _snapshot(5)
    fig = build_kline_figure(snap, ())
    candle = _trace_by_name(fig, "ohlc")
    xs = list(candle.x)
    assert xs == [b.date.isoformat() for b in snap.bars]
    assert list(candle.open) == [b.open for b in snap.bars]
    assert list(candle.high) == [b.high for b in snap.bars]
    assert list(candle.low) == [b.low for b in snap.bars]
    assert list(candle.close) == [b.close for b in snap.bars]
    # Synthetic weekdays only — no fabricated Sat/Sun category labels.
    assert all(date.fromisoformat(x).weekday() < 5 for x in xs)


def test_layers_distinguishable_auto_effective_le() -> None:
    snap = _snapshot(5)
    auto = (
        _pivot(
            snap,
            bar_idx=1,
            pivot_type=PivotType.HIGH,
            source=PivotSource.AUTO,
            status=PivotStatus.CONFIRMED,
        ),
        _pivot(
            snap,
            bar_idx=3,
            pivot_type=PivotType.LOW,
            source=PivotSource.AUTO,
            status=PivotStatus.CONFIRMED,
        ),
    )
    effective = (
        _pivot(
            snap,
            bar_idx=1,
            pivot_type=PivotType.HIGH,
            source=PivotSource.MANUAL,
            status=PivotStatus.MANUAL,
        ),
        _pivot(
            snap,
            bar_idx=3,
            pivot_type=PivotType.LOW,
            source=PivotSource.AUTO_FILL,
            status=PivotStatus.MANUAL,
        ),
    )
    le_series = "2330.TW|LOCAL_EXTREMA|w5|local-extrema-v1"
    reference = (
        _pivot(
            snap,
            bar_idx=2,
            pivot_type=PivotType.HIGH,
            source=PivotSource.AUTO,
            status=PivotStatus.CONFIRMED,
            series_id=le_series,
            price=snap.bars[2].high,
        ),
    )
    fig = build_kline_figure(
        snap,
        effective,
        auto_pivots=auto,
        reference_pivots=reference,
    )
    layers: set[str] = set()
    for trace in fig.data:
        meta = getattr(trace, "meta", None)
        layer = meta.get("layer") if isinstance(meta, dict) else None
        layers.add(str(layer or trace.name))
    assert {"ohlc", "zz_auto", "zz_effective", "le_reference"} <= layers


def test_source_and_provisional_styles_differ() -> None:
    snap = _snapshot(6)
    effective = (
        _pivot(
            snap,
            bar_idx=0,
            pivot_type=PivotType.LOW,
            source=PivotSource.AUTO,
            status=PivotStatus.CONFIRMED,
        ),
        _pivot(
            snap,
            bar_idx=2,
            pivot_type=PivotType.HIGH,
            source=PivotSource.MANUAL,
            status=PivotStatus.MANUAL,
        ),
        _pivot(
            snap,
            bar_idx=4,
            pivot_type=PivotType.LOW,
            source=PivotSource.AUTO_FILL,
            status=PivotStatus.MANUAL,
        ),
        _pivot(
            snap,
            bar_idx=5,
            pivot_type=PivotType.HIGH,
            source=PivotSource.AUTO,
            status=PivotStatus.PROVISIONAL,
        ),
    )
    fig = build_kline_figure(snap, effective)
    eff = _trace_by_name(fig, "zz_effective")
    colors = list(eff.marker.color)
    symbols = list(eff.marker.symbol)
    assert len(set(colors)) >= 3
    assert len(set(symbols)) >= 2
    # Provisional marker distinct from confirmed AUTO at index 0 vs 3.
    assert symbols[0] != symbols[3] or colors[0] != colors[3]


def test_pivot_prices_are_true_ohlc_not_offset() -> None:
    snap = _snapshot(4)
    p = _pivot(
        snap,
        bar_idx=1,
        pivot_type=PivotType.HIGH,
        source=PivotSource.MANUAL,
        status=PivotStatus.MANUAL,
        price=snap.bars[1].high,
    )
    fig = build_kline_figure(snap, (p,))
    eff = _trace_by_name(fig, "zz_effective")
    assert list(eff.y) == [snap.bars[1].high]
    # Guard: factory must not bake a display offset into y.
    assert abs(eff.y[0] - snap.bars[1].high) < 1e-12


def test_customdata_without_context_does_not_fabricate_session() -> None:
    snap = _snapshot(3)
    p = _pivot(
        snap,
        bar_idx=1,
        pivot_type=PivotType.LOW,
        source=PivotSource.AUTO,
        status=PivotStatus.CONFIRMED,
    )
    fig = build_kline_figure(snap, (p,))
    candle = _trace_by_name(fig, "ohlc")
    bar_cd = candle.customdata[0]
    assert bar_cd["target"] == "bar"
    assert bar_cd["snapshot_id"] == snap.snapshot_id
    assert bar_cd["date"] == snap.bars[0].date.isoformat()
    assert bar_cd["bar_idx"] == 0
    assert bar_cd["session_id"] is None
    assert bar_cd["revision"] is None

    eff = _trace_by_name(fig, "zz_effective")
    pivot_cd = eff.customdata[0]
    assert pivot_cd["target"] == "pivot"
    assert pivot_cd["session_id"] is None
    assert pivot_cd["revision"] is None
    assert pivot_cd["series_id"] == p.series_id
    assert pivot_cd["pivot_id"] == p.pivot_id
    assert pivot_cd["pivot_type"] == "LOW"
    assert "price" not in pivot_cd


def test_customdata_with_click_context_uses_real_identity() -> None:
    snap = _snapshot(3)
    p = _pivot(
        snap,
        bar_idx=2,
        pivot_type=PivotType.HIGH,
        source=PivotSource.MANUAL,
        status=PivotStatus.MANUAL,
    )
    ctx = KlineClickContext(session_id="sess-real-1", revision=7)
    fig = build_kline_figure(snap, (p,), click_context=ctx)
    candle = _trace_by_name(fig, "ohlc")
    assert candle.customdata[2]["session_id"] == "sess-real-1"
    assert candle.customdata[2]["revision"] == 7
    eff = _trace_by_name(fig, "zz_effective")
    assert eff.customdata[0]["session_id"] == "sess-real-1"
    assert eff.customdata[0]["revision"] == 7
    assert eff.customdata[0]["snapshot_id"] == snap.snapshot_id


def test_same_bar_dual_pivots_preserve_order_and_identity() -> None:
    snap = _snapshot(4)
    # Engine structure order for prior LOW anchor → HIGH then LOW on same bar (C06).
    dual = (
        _pivot(
            snap,
            bar_idx=2,
            pivot_type=PivotType.HIGH,
            source=PivotSource.MANUAL,
            status=PivotStatus.MANUAL,
            price=snap.bars[2].high,
        ),
        _pivot(
            snap,
            bar_idx=2,
            pivot_type=PivotType.LOW,
            source=PivotSource.MANUAL,
            status=PivotStatus.MANUAL,
            price=snap.bars[2].low,
        ),
    )
    fig = build_kline_figure(snap, dual)
    eff = _trace_by_name(fig, "zz_effective")
    assert list(eff.x) == [snap.bars[2].date.isoformat()] * 2
    assert list(eff.y) == [snap.bars[2].high, snap.bars[2].low]
    assert [cd["pivot_id"] for cd in eff.customdata] == [dual[0].pivot_id, dual[1].pivot_id]
    assert [cd["pivot_type"] for cd in eff.customdata] == ["HIGH", "LOW"]


def test_empty_snapshot_returns_empty_figure_without_fake_bars() -> None:
    fig = build_kline_figure(_empty_snapshot(), ())
    candle = _trace_by_name(fig, "ohlc")
    assert list(candle.x) == []
    assert list(candle.open) == []


def test_uirevision_changes_with_ticker_or_session() -> None:
    snap_a = _snapshot(3, ticker="2330.TW", snapshot_id="snap-a")
    snap_b = _snapshot(3, ticker="3105.TWO", snapshot_id="snap-b")
    fig_a = build_kline_figure(snap_a, (), click_context=KlineClickContext("s1", 1))
    fig_b = build_kline_figure(snap_b, (), click_context=KlineClickContext("s1", 1))
    fig_c = build_kline_figure(snap_a, (), click_context=KlineClickContext("s2", 1))
    assert fig_a.layout.uirevision != fig_b.layout.uirevision
    assert fig_a.layout.uirevision != fig_c.layout.uirevision


def test_indicators_argument_accepted_without_rendering_requirement() -> None:
    snap = _snapshot(2)
    fig = build_kline_figure(snap, (), indicators={"ma5": [1, 2]})
    assert _trace_by_name(fig, "ohlc") is not None


def test_red_up_green_down_candle_colors() -> None:
    snap = _snapshot(2)
    fig = build_kline_figure(snap, ())
    candle = _trace_by_name(fig, "ohlc")
    assert candle.increasing.line.color.lower() in {"red", "#c62828", "#ef5350", "#d32f2f"}
    assert candle.decreasing.line.color.lower() in {"green", "#2e7d32", "#26a69a", "#388e3c"}


def test_click_context_rejects_blank_session_or_negative_revision() -> None:
    with pytest.raises(ValueError, match="session_id"):
        KlineClickContext(session_id="  ", revision=0)
    with pytest.raises(ValueError, match="revision"):
        KlineClickContext(session_id="ok", revision=-1)
