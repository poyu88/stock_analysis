"""K-line figure factory (M08 / T08; SPEC §8.1).

Renders Plotly candlesticks and pivot overlays. Does not detect pivots, apply
edits, or commit sessions — Application supplies layer inputs and optional
``click_context``.
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Any

import plotly.graph_objects as go

from app.domain.models import MarketSnapshot, Pivot, PivotSource, PivotStatus, PivotType

PivotSet = tuple[Pivot, ...]

_DEFAULT_Y_PAD_RATIO = 0.05


@dataclass(frozen=True)
class VisibleOhlcExtremes:
    """OHLC high/low within the currently visible x-axis window.

    Attributes:
        high: Maximum bar High in the visible window.
        low: Minimum bar Low in the visible window.
        high_date: ISO date of the bar that owns ``high``.
        low_date: ISO date of the bar that owns ``low``.
    """

    high: float
    low: float
    high_date: str
    low_date: str


# Taiwan market convention: red up / green down.
_INCREASING_COLOR = "#c62828"
_DECREASING_COLOR = "#2e7d32"

_TRACE_OHLC = "ohlc"
_TRACE_ZZ_AUTO = "zz_auto"
_TRACE_ZZ_EFFECTIVE = "zz_effective"
_TRACE_LE_REFERENCE = "le_reference"

# Owner-facing legend labels (machine layer id stays in ``meta.layer`` for N4).
_LAYER_LABEL: Mapping[str, str] = {
    _TRACE_OHLC: "K線",
    _TRACE_ZZ_AUTO: "ZZ AUTO（唯讀）",
    _TRACE_ZZ_EFFECTIVE: "ZZ 有效（可編輯）",
    _TRACE_LE_REFERENCE: "LE 參考（唯讀）",
}

_SOURCE_COLOR: Mapping[PivotSource, str] = {
    PivotSource.AUTO: "#1565c0",
    PivotSource.MANUAL: "#ef6c00",
    PivotSource.AUTO_FILL: "#6a1b9a",
    PivotSource.LOCAL_OVERRIDE: "#5d4037",
}

_SOURCE_SYMBOL: Mapping[PivotSource, str] = {
    PivotSource.AUTO: "circle",
    PivotSource.MANUAL: "diamond",
    PivotSource.AUTO_FILL: "square",
    PivotSource.LOCAL_OVERRIDE: "hexagon",
}

_PROVISIONAL_SYMBOL = "star"
_AUTO_LAYER_COLOR = "#90caf9"
_LE_LAYER_COLOR = "#78909c"


@dataclass(frozen=True)
class KlineClickContext:
    """Committed session identity for interactive customdata (T13-A).

    Attributes:
        session_id: Active analysis session id (must not be fabricated).
        revision: Committed revision used to render the figure.
    """

    session_id: str
    revision: int

    def __post_init__(self) -> None:
        """Reject empty session identifiers."""
        if not self.session_id.strip():
            msg = "session_id must be a non-empty string"
            raise ValueError(msg)
        if self.revision < 0:
            msg = "revision must be >= 0"
            raise ValueError(msg)


def build_kline_figure(
    snapshot: MarketSnapshot,
    pivots: Sequence[Pivot] = (),
    indicators: object | None = None,
    *,
    auto_pivots: Sequence[Pivot] | None = None,
    reference_pivots: Sequence[Pivot] | None = None,
    click_context: KlineClickContext | None = None,
    locked_pivot_ids: frozenset[str] | None = None,
) -> go.Figure:
    """Build a candlestick figure with optional ZZ/LE pivot overlays.

    Args:
        snapshot: Analysis-ready market snapshot (bars may be empty).
        pivots: ZZ Effective sequence (primary edit series); may be empty.
        indicators: Reserved for T15; ignored in P0 T08.
        auto_pivots: Optional ZZ immutable AUTO overlay.
        reference_pivots: Optional Local Extrema read-only overlay.
        click_context: Optional real session/revision for interactive events.
            When omitted, ``session_id``/``revision`` in customdata are
            ``None`` (never fabricated).
        locked_pivot_ids: Optional Effective pivot ids currently LOCKED
            (Owner-facing hover only; customdata ids remain complete).

    Returns:
        Plotly ``Figure`` with named traces and view ``uirevision``.
    """
    del indicators  # P0: MA/HV overlays are T15.
    fig = go.Figure()
    dates = [bar.date.isoformat() for bar in snapshot.bars]
    locked = locked_pivot_ids or frozenset()

    fig.add_trace(
        go.Candlestick(
            name=_LAYER_LABEL[_TRACE_OHLC],
            meta={"layer": _TRACE_OHLC},
            x=dates,
            open=[bar.open for bar in snapshot.bars],
            high=[bar.high for bar in snapshot.bars],
            low=[bar.low for bar in snapshot.bars],
            close=[bar.close for bar in snapshot.bars],
            increasing_line_color=_INCREASING_COLOR,
            decreasing_line_color=_DECREASING_COLOR,
            customdata=_bar_customdata(snapshot, click_context),
            hovertext=_bar_hovertext(snapshot),
            hoverinfo="text",
        )
    )

    if auto_pivots:
        fig.add_trace(
            _pivot_line_trace(auto_pivots, layer=_TRACE_ZZ_AUTO, click_context=click_context)
        )

    if pivots:
        fig.add_trace(
            _effective_scatter_trace(
                tuple(pivots),
                click_context=click_context,
                locked_pivot_ids=locked,
            ),
        )

    if reference_pivots:
        fig.add_trace(
            _pivot_scatter_trace(
                reference_pivots,
                layer=_TRACE_LE_REFERENCE,
                color=_LE_LAYER_COLOR,
                symbol="triangle-up",
                click_context=click_context,
            )
        )

    session_part = click_context.session_id if click_context is not None else ""
    fig.update_layout(
        uirevision=f"{snapshot.ticker}|{snapshot.snapshot_id}|{session_part}",
        xaxis={
            "type": "category",
            "categoryorder": "array",
            "categoryarray": dates,
            "rangeslider": {"visible": False},
        },
        yaxis={"title": "價格", "autorange": True, "fixedrange": False},
        legend={
            "orientation": "h",
            "yanchor": "bottom",
            "y": 1.02,
            "xanchor": "left",
            "x": 0.0,
        },
        margin={"l": 48, "r": 72, "t": 56, "b": 56},
    )
    extremes = visible_ohlc_extremes(snapshot, x_range=None)
    if extremes is not None:
        apply_visible_y_autoscale(fig, extremes, pad_ratio=_DEFAULT_Y_PAD_RATIO)
    return fig


def visible_ohlc_extremes(
    snapshot: MarketSnapshot,
    *,
    x_range: tuple[float, float] | None = None,
) -> VisibleOhlcExtremes | None:
    """Return max High / min Low among bars in the visible category window.

    Uses real OHLC of visible trading bars only. Independent of ZZ/LE overlays.
    When ``x_range`` is ``None``, all bars are included (full / reset view).

    Args:
        snapshot: Market snapshot providing ordered bars.
        x_range: Optional Plotly category-axis range ``(x0, x1)`` (may be
            half-integers). Bars whose integer indices fall inside the
            inclusive index window are selected.

    Returns:
        Extremes for the visible window, or ``None`` when no bars qualify.
    """
    bars = snapshot.bars
    if not bars:
        return None
    if x_range is None:
        window = bars
    else:
        x0, x1 = x_range
        lo = min(x0, x1)
        hi = max(x0, x1)
        i_start = max(0, math.ceil(lo - 1e-9))
        i_end = min(len(bars) - 1, math.floor(hi + 1e-9))
        if i_start > i_end:
            return None
        window = bars[i_start : i_end + 1]
    if not window:
        return None
    high_bar = max(window, key=lambda b: b.high)
    low_bar = min(window, key=lambda b: b.low)
    return VisibleOhlcExtremes(
        high=float(high_bar.high),
        low=float(low_bar.low),
        high_date=high_bar.date.isoformat(),
        low_date=low_bar.date.isoformat(),
    )


def apply_visible_y_autoscale(
    fig: go.Figure,
    extremes: VisibleOhlcExtremes,
    *,
    pad_ratio: float = _DEFAULT_Y_PAD_RATIO,
) -> None:
    """Fit the price axis to visible OHLC extremes and annotate high/low.

    View-only: mutates the figure layout; does not touch analysis state.

    Args:
        fig: Plotly figure to update in place.
        extremes: Visible-window OHLC extremes.
        pad_ratio: Fractional padding above/below the extreme span.
    """
    span = extremes.high - extremes.low
    pad = span * pad_ratio if span > 0 else max(abs(extremes.high) * pad_ratio, 1.0)
    y0 = extremes.low - pad
    y1 = extremes.high + pad
    fig.update_layout(
        yaxis={"title": "價格", "autorange": False, "range": [y0, y1], "fixedrange": False},
    )
    # Replace prior view-extreme annotations only.
    kept = [
        ann
        for ann in (fig.layout.annotations or ())
        if getattr(ann, "name", None) not in {"visible_high", "visible_low"}
    ]
    kept.extend(
        [
            go.layout.Annotation(
                name="visible_high",
                x=1.0,
                xref="paper",
                y=extremes.high,
                yref="y",
                text=f"最高 {extremes.high:g}",
                showarrow=False,
                xanchor="left",
                yanchor="middle",
                font={"size": 11, "color": "#c62828"},
                bgcolor="rgba(255,255,255,0.75)",
            ),
            go.layout.Annotation(
                name="visible_low",
                x=1.0,
                xref="paper",
                y=extremes.low,
                yref="y",
                text=f"最低 {extremes.low:g}",
                showarrow=False,
                xanchor="left",
                yanchor="middle",
                font={"size": 11, "color": "#2e7d32"},
                bgcolor="rgba(255,255,255,0.75)",
            ),
        ]
    )
    fig.update_layout(annotations=kept)


def format_visible_extremes_label(extremes: VisibleOhlcExtremes | None) -> str:
    """Format Traditional Chinese label for the visible high/low strip.

    Args:
        extremes: Visible extremes, or ``None`` when unavailable.

    Returns:
        Owner-facing Traditional Chinese summary string.
    """
    if extremes is None:
        return "可視最高／最低：—"
    return (
        f"可視最高：{extremes.high:g}（{extremes.high_date}）　"
        f"可視最低：{extremes.low:g}（{extremes.low_date}）"
    )


def parse_xaxis_range_from_relayout(
    relayout: Mapping[str, Any] | None,
) -> tuple[float, float] | None:
    """Extract category x-axis range from Plotly ``relayoutData``.

    Args:
        relayout: Dash/Plotly relayout payload, or ``None``.

    Returns:
        ``(x0, x1)`` when a finite range is present; ``None`` when the axis
        is autoranged/reset or the payload lacks a usable range.
    """
    if not relayout:
        return None
    if relayout.get("xaxis.autorange") is True:
        return None
    if "xaxis.range" in relayout:
        raw = relayout["xaxis.range"]
        if isinstance(raw, (list, tuple)) and len(raw) >= 2:
            return float(raw[0]), float(raw[1])
    if "xaxis.range[0]" in relayout and "xaxis.range[1]" in relayout:
        return float(relayout["xaxis.range[0]"]), float(relayout["xaxis.range[1]"])
    return None


def _session_fields(
    click_context: KlineClickContext | None,
) -> tuple[str | None, int | None]:
    if click_context is None:
        return None, None
    return click_context.session_id, click_context.revision


def _bar_customdata(
    snapshot: MarketSnapshot,
    click_context: KlineClickContext | None,
) -> list[dict[str, Any]]:
    session_id, revision = _session_fields(click_context)
    rows: list[dict[str, Any]] = []
    for bar in snapshot.bars:
        rows.append(
            {
                "target": "bar",
                "session_id": session_id,
                "revision": revision,
                "snapshot_id": snapshot.snapshot_id,
                "date": bar.date.isoformat(),
                "bar_idx": bar.bar_idx,
            }
        )
    return rows


def _bar_hovertext(snapshot: MarketSnapshot) -> list[str]:
    return [
        (f"{bar.date.isoformat()}<br>O={bar.open}<br>H={bar.high}<br>L={bar.low}<br>C={bar.close}")
        for bar in snapshot.bars
    ]


def _pivot_customdata(
    pivot: Pivot,
    click_context: KlineClickContext | None,
    *,
    locked: bool | None = None,
) -> dict[str, Any]:
    session_id, revision = _session_fields(click_context)
    source = pivot.source.value if isinstance(pivot.source, PivotSource) else str(pivot.source)
    status = pivot.status.value if isinstance(pivot.status, PivotStatus) else str(pivot.status)
    if locked is True:
        lock_label = "鎖定"
    elif locked is False:
        lock_label = "未鎖定"
    else:
        lock_label = "—"
    return {
        "target": "pivot",
        "session_id": session_id,
        "revision": revision,
        "snapshot_id": pivot.snapshot_id,
        "date": pivot.date.isoformat(),
        "bar_idx": pivot.bar_idx,
        "series_id": pivot.series_id,
        "pivot_id": pivot.pivot_id,
        "pivot_type": pivot.type.value if isinstance(pivot.type, PivotType) else str(pivot.type),
        "source": source,
        "status": status,
        "lock_label": lock_label,
    }


def _pivot_xy_customdata(
    pivots: Sequence[Pivot],
    click_context: KlineClickContext | None,
    *,
    locked_pivot_ids: frozenset[str] | None = None,
) -> tuple[list[str], list[float], list[dict[str, Any]]]:
    xs: list[str] = []
    ys: list[float] = []
    custom: list[dict[str, Any]] = []
    for pivot in pivots:
        xs.append(pivot.date.isoformat())
        ys.append(float(pivot.price))
        locked: bool | None = None
        if locked_pivot_ids is not None:
            locked = pivot.pivot_id in locked_pivot_ids
        custom.append(_pivot_customdata(pivot, click_context, locked=locked))
    return xs, ys, custom


def _marker_style(pivot: Pivot) -> tuple[str, str]:
    source = pivot.source if isinstance(pivot.source, PivotSource) else PivotSource(pivot.source)
    status = pivot.status if isinstance(pivot.status, PivotStatus) else PivotStatus(pivot.status)
    color = _SOURCE_COLOR.get(source, "#424242")
    if status is PivotStatus.PROVISIONAL:
        return color, _PROVISIONAL_SYMBOL
    return color, _SOURCE_SYMBOL.get(source, "circle")


def _effective_scatter_trace(
    pivots: PivotSet,
    *,
    click_context: KlineClickContext | None,
    locked_pivot_ids: frozenset[str] | None = None,
) -> go.Scatter:
    xs, ys, custom = _pivot_xy_customdata(pivots, click_context, locked_pivot_ids=locked_pivot_ids)
    colors: list[str] = []
    symbols: list[str] = []
    for pivot in pivots:
        color, symbol = _marker_style(pivot)
        colors.append(color)
        symbols.append(symbol)
    return go.Scatter(
        name=_LAYER_LABEL[_TRACE_ZZ_EFFECTIVE],
        meta={"layer": _TRACE_ZZ_EFFECTIVE},
        x=xs,
        y=ys,
        mode="lines+markers",
        line={"color": "#37474f", "width": 1},
        marker={"color": colors, "symbol": symbols, "size": 10},
        customdata=custom,
        hovertemplate=(
            "%{x}<br>"
            "型別=%{customdata.pivot_type}<br>"
            "價格=%{y}<br>"
            "來源=%{customdata.source}<br>"
            "狀態=%{customdata.status}<br>"
            "鎖定=%{customdata.lock_label}"
            "<extra>ZZ 有效（可編輯）</extra>"
        ),
    )


def _pivot_line_trace(
    pivots: Sequence[Pivot],
    *,
    layer: str,
    click_context: KlineClickContext | None,
) -> go.Scatter:
    xs, ys, custom = _pivot_xy_customdata(pivots, click_context)
    label = _LAYER_LABEL.get(layer, layer)
    return go.Scatter(
        name=label,
        meta={"layer": layer},
        x=xs,
        y=ys,
        mode="lines+markers",
        line={"color": _AUTO_LAYER_COLOR, "width": 1, "dash": "dot"},
        marker={"color": _AUTO_LAYER_COLOR, "symbol": "circle", "size": 7},
        customdata=custom,
        hovertemplate=(
            "%{x}<br>價格=%{y}<br>ZZ AUTO 原始序列（唯讀）" + "<extra>%{fullData.name}</extra>"
        ),
    )


def _pivot_scatter_trace(
    pivots: Sequence[Pivot],
    *,
    layer: str,
    color: str,
    symbol: str,
    click_context: KlineClickContext | None,
) -> go.Scatter:
    xs, ys, custom = _pivot_xy_customdata(pivots, click_context)
    label = _LAYER_LABEL.get(layer, layer)
    return go.Scatter(
        name=label,
        meta={"layer": layer},
        x=xs,
        y=ys,
        mode="markers",
        marker={"color": color, "symbol": symbol, "size": 9, "opacity": 0.85},
        customdata=custom,
        hovertemplate=(
            "%{x}<br>價格=%{y}<br>"
            "LE 局部極值參考點（唯讀）<br>"
            "不可作為可編輯 ZigZag 點位"
            "<extra>%{fullData.name}</extra>"
        ),
    )
