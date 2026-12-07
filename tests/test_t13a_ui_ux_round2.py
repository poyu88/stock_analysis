"""A-1 GUI polish round-2: single hint bar, hover privacy, LE adopt, Chinese feedback."""

from __future__ import annotations

from datetime import UTC, date, datetime
from decimal import Decimal
from typing import Any
from unittest.mock import MagicMock

from app.analytics.zigzag import make_zigzag_config
from app.application.click import resolve_graph_click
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
from app.ui import callbacks as ui_callbacks
from app.ui.layout import build_layout
from app.visualization.kline import KlineClickContext, build_kline_figure

THRESHOLD = Decimal("0.05")
ALGO = "zigzag-v1"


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


def _snap() -> MarketSnapshot:
    bars = tuple(
        Bar(
            date=date(2024, 1, 2 + i),
            bar_idx=i,
            open=100.0,
            high=110.0 + i,
            low=90.0,
            close=105.0,
            volume=1,
        )
        for i in range(3)
    )
    return MarketSnapshot(
        snapshot_id="snap-r2",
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


def _pivot(snap: MarketSnapshot, bar_idx: int, ptype: PivotType, price: float) -> Pivot:
    series = f"{snap.ticker}|ZIGZAG|t{THRESHOLD}|{ALGO}"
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


def test_layout_has_single_hotkey_hint_not_duplicated() -> None:
    texts = [
        c for n in _walk(build_layout()) if isinstance((c := getattr(n, "children", None)), str)
    ]
    joined = "\n".join(texts)
    assert joined.count("快捷鍵：") == 1
    assert "無快捷鍵" in joined
    assert "鎖定／解鎖僅能透過下方按鈕" not in joined


def test_effective_hover_omits_internal_ids_keeps_customdata() -> None:
    snap = _snap()
    pivot = _pivot(snap, 0, PivotType.HIGH, 110.0)
    fig = build_kline_figure(
        snap,
        (pivot,),
        click_context=KlineClickContext("sess", 1),
        locked_pivot_ids=frozenset({pivot.pivot_id}),
    )
    eff = next(
        t for t in fig.data if (getattr(t, "meta", None) or {}).get("layer") == "zz_effective"
    )
    ht = eff.hovertemplate or ""
    assert "pivot_id" not in ht
    assert "algorithm_version" not in ht
    assert pivot.pivot_id not in ht
    assert "%{customdata.source}" in ht
    assert "鎖定" in ht
    assert eff.customdata[0]["pivot_id"] == pivot.pivot_id


def test_feedback_is_chinese_without_raw_error_code() -> None:
    ctrl = AnalysisController()
    ctrl.feedback.status = "ERROR"
    ctrl.feedback.code = "LAYER_NOT_EDITABLE"
    ctrl.feedback.message = "trace 'le_reference' is not an editable target (N4)"
    text = ui_callbacks._feedback_text(ctrl)
    assert "LAYER_NOT_EDITABLE" not in text
    assert "N4" not in text
    assert "圖層" in text
    assert "合法" in text or "參考" in text or "K 線" in text


def test_le_click_in_add_high_adopts_date_for_zz_add() -> None:
    """Owner evidence: ADD HIGH + LE click adopts date for ZZ ADD (not UI dead-end)."""
    snap = _snap()
    autos = (
        _pivot(snap, 0, PivotType.HIGH, 110.0),
        _pivot(snap, 1, PivotType.LOW, 90.0),
    )
    ws = open_analysis_session(
        session_id="s-le-adopt",
        query=MarketQuery(ticker=snap.ticker, period="1y"),
        snapshot=snap,
        config=make_zigzag_config(THRESHOLD),
        auto_pivots=autos,
    )
    ctrl = AnalysisController(workspace=ws, snapshot=snap, reference_pivots=())
    ctrl.edit_mode = EditMode.ADD_HIGH
    ctrl._apply_add = MagicMock()  # type: ignore[method-assign]
    day = snap.bars[2].date
    figure = {
        "data": [
            {"meta": {"layer": "ohlc"}},
            {"meta": {"layer": "le_reference"}},
        ]
    }
    ctrl.handle_click(
        customdata={
            "target": "pivot",
            "session_id": "s-le-adopt",
            "revision": 1,
            "date": day.isoformat(),
            "bar_idx": 2,
            "pivot_id": "le-only",
            "pivot_type": "HIGH",
        },
        curve_number=1,
        figure=figure,
    )
    ctrl._apply_add.assert_called_once_with(day, PivotType.HIGH)

    raw = resolve_graph_click(
        customdata={
            "target": "pivot",
            "session_id": "s-le-adopt",
            "revision": 1,
            "date": day.isoformat(),
            "bar_idx": 2,
            "pivot_id": "le-only",
        },
        curve_number=1,
        figure=figure,
        effective_pivots=(),
        expected_session_id="s-le-adopt",
        expected_revision=1,
    )
    assert raw.code == "BAR_CANDIDATE"
    assert raw.date == day
    assert raw.pivot_id is None
