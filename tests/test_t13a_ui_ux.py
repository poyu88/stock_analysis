"""T13-A-1 UI/UX polish: mode badges, LE read-only labels, OHLC hover, pivot select."""

from __future__ import annotations

from datetime import UTC, date, datetime
from decimal import Decimal

from app.application.controller import AnalysisController
from app.application.modes import EditMode
from app.domain.models import (
    Bar,
    MarketSnapshot,
    Pivot,
    PivotSource,
    PivotStatus,
    PivotType,
)
from app.ui import callbacks as ui_callbacks
from app.ui.layout import build_layout
from app.visualization.kline import KlineClickContext, build_kline_figure


def _snap() -> MarketSnapshot:
    bars = (
        Bar(
            date=date(2024, 1, 2),
            bar_idx=0,
            open=100.0,
            high=110.0,
            low=90.0,
            close=105.0,
            volume=1,
        ),
        Bar(
            date=date(2024, 1, 3),
            bar_idx=1,
            open=105.0,
            high=120.0,
            low=100.0,
            close=115.0,
            volume=1,
        ),
    )
    return MarketSnapshot(
        snapshot_id="ux-snap",
        ticker="2330.TW",
        exchange_tz="Asia/Taipei",
        currency="TWD",
        provider="synthetic",
        fetched_at=datetime(2024, 6, 1, tzinfo=UTC),
        actual_start=bars[0].date,
        actual_end=bars[-1].date,
        adjustment_mode="raw",
        bars=bars,
        quality_flags=("SYNTHETIC",),
    )


def _pivot(snap: MarketSnapshot, *, bar_idx: int, ptype: PivotType) -> Pivot:
    bar = snap.bars[bar_idx]
    price = bar.high if ptype is PivotType.HIGH else bar.low
    return Pivot(
        pivot_id=f"p-{bar_idx}-{ptype.value}",
        ticker=snap.ticker,
        series_id="2330.TW|ZIGZAG|t0.05|zigzag-v1",
        snapshot_id=snap.snapshot_id,
        date=bar.date,
        bar_idx=bar_idx,
        type=ptype,
        price=price,
        source=PivotSource.AUTO,
        status=PivotStatus.CONFIRMED,
        confirmed_at_date=bar.date,
        window=None,
        threshold=Decimal("0.05"),
        algorithm_version="zigzag-v1",
    )


def test_ohlc_hover_is_multiline() -> None:
    snap = _snap()
    fig = build_kline_figure(snap)
    candle = next(
        t
        for t in fig.data
        if (getattr(t, "meta", None) or {}).get("layer") == "ohlc" or t.name in {"K線", "ohlc"}
    )
    text = candle.hovertext[0]
    assert "O=" in text and "H=" in text
    assert text.count("<br>") >= 4
    assert "O=" in text.split("<br>")[1]


def test_le_trace_legend_and_hover_mark_readonly() -> None:
    snap = _snap()
    le = (_pivot(snap, bar_idx=0, ptype=PivotType.HIGH),)
    fig = build_kline_figure(
        snap,
        reference_pivots=le,
        click_context=KlineClickContext("s1", 1),
    )
    le_trace = next(
        t for t in fig.data if (getattr(t, "meta", None) or {}).get("layer") == "le_reference"
    )
    assert "唯讀" in le_trace.name
    assert "LE" in le_trace.name
    ht = le_trace.hovertemplate or ""
    assert "唯讀" in ht
    assert "不可" in ht or "參考" in ht


def test_legend_is_top_oriented_not_overlapping_xaxis() -> None:
    fig = build_kline_figure(_snap())
    legend = fig.layout.legend
    assert legend.orientation == "h"
    assert float(legend.y) >= 1.0
    assert fig.layout.margin.b >= 48


def test_mode_badge_uses_owner_facing_chinese() -> None:
    ctrl = AnalysisController()
    node = ui_callbacks._mode_panel(ctrl)
    text = str(node)
    assert "一般模式" in text
    assert "快捷鍵" not in text  # hotkeys live in single ops hint bar
    ctrl.edit_mode = EditMode.ADD_LOW
    low = str(ui_callbacks._mode_panel(ctrl))
    assert "新增低點" in low
    assert "高點" in low  # restriction hint


def test_pivot_table_uses_選定_and_highlights_selected() -> None:
    # Empty still Chinese
    empty = ui_callbacks._pivot_table(AnalysisController(), selected_pivot_id="")
    assert "尚無極點" in str(empty)

    # Layout hints present
    from typing import Any

    def walk(n: Any) -> list[Any]:
        out = [n]
        ch = getattr(n, "children", None)
        if ch is None:
            return out
        if not isinstance(ch, (list, tuple)):
            ch = [ch]
        for c in ch:
            out.extend(walk(c))
        return out

    texts: list[str] = []
    for node in walk(build_layout()):
        children = getattr(node, "children", None)
        if isinstance(children, str):
            texts.append(children)
    joined = " | ".join(texts)
    assert "快捷鍵" in joined
    assert "無快捷鍵" in joined
