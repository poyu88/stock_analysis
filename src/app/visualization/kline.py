"""K-line figure factory (M08 / T08; SPEC §8.1).

Renders Plotly candlesticks and pivot overlays. Does not detect pivots, apply
edits, or commit sessions — Application supplies layer inputs and optional
``click_context``.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Any

import plotly.graph_objects as go

from app.domain.models import MarketSnapshot, Pivot, PivotSource, PivotStatus, PivotType

PivotSet = tuple[Pivot, ...]

# Taiwan market convention: red up / green down.
_INCREASING_COLOR = "#c62828"
_DECREASING_COLOR = "#2e7d32"

_TRACE_OHLC = "ohlc"
_TRACE_ZZ_AUTO = "zz_auto"
_TRACE_ZZ_EFFECTIVE = "zz_effective"
_TRACE_LE_REFERENCE = "le_reference"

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

    Returns:
        Plotly ``Figure`` with named traces and view ``uirevision``.
    """
    del indicators  # P0: MA/HV overlays are T15.
    fig = go.Figure()
    dates = [bar.date.isoformat() for bar in snapshot.bars]

    fig.add_trace(
        go.Candlestick(
            name=_TRACE_OHLC,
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
            _pivot_line_trace(auto_pivots, name=_TRACE_ZZ_AUTO, click_context=click_context)
        )

    if pivots:
        fig.add_trace(
            _effective_scatter_trace(tuple(pivots), click_context=click_context),
        )

    if reference_pivots:
        fig.add_trace(
            _pivot_scatter_trace(
                reference_pivots,
                name=_TRACE_LE_REFERENCE,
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
        yaxis={"title": "Price"},
        legend={"orientation": "h"},
        margin={"l": 40, "r": 20, "t": 30, "b": 40},
    )
    return fig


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
        (f"{bar.date.isoformat()}<br>O={bar.open} H={bar.high} L={bar.low} C={bar.close}")
        for bar in snapshot.bars
    ]


def _pivot_customdata(
    pivot: Pivot,
    click_context: KlineClickContext | None,
) -> dict[str, Any]:
    session_id, revision = _session_fields(click_context)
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
    }


def _pivot_xy_customdata(
    pivots: Sequence[Pivot],
    click_context: KlineClickContext | None,
) -> tuple[list[str], list[float], list[dict[str, Any]]]:
    xs: list[str] = []
    ys: list[float] = []
    custom: list[dict[str, Any]] = []
    for pivot in pivots:
        xs.append(pivot.date.isoformat())
        ys.append(float(pivot.price))
        custom.append(_pivot_customdata(pivot, click_context))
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
) -> go.Scatter:
    xs, ys, custom = _pivot_xy_customdata(pivots, click_context)
    colors: list[str] = []
    symbols: list[str] = []
    for pivot in pivots:
        color, symbol = _marker_style(pivot)
        colors.append(color)
        symbols.append(symbol)
    return go.Scatter(
        name=_TRACE_ZZ_EFFECTIVE,
        x=xs,
        y=ys,
        mode="lines+markers",
        line={"color": "#37474f", "width": 1},
        marker={"color": colors, "symbol": symbols, "size": 10},
        customdata=custom,
        hovertemplate=(
            "%{x}<br>price=%{y}<br>"
            "id=%{customdata.pivot_id}<br>"
            "type=%{customdata.pivot_type}<extra>zz_effective</extra>"
        ),
    )


def _pivot_line_trace(
    pivots: Sequence[Pivot],
    *,
    name: str,
    click_context: KlineClickContext | None,
) -> go.Scatter:
    xs, ys, custom = _pivot_xy_customdata(pivots, click_context)
    return go.Scatter(
        name=name,
        x=xs,
        y=ys,
        mode="lines+markers",
        line={"color": _AUTO_LAYER_COLOR, "width": 1, "dash": "dot"},
        marker={"color": _AUTO_LAYER_COLOR, "symbol": "circle", "size": 7},
        customdata=custom,
        hovertemplate="%{x}<br>price=%{y}<extra>%{fullData.name}</extra>",
    )


def _pivot_scatter_trace(
    pivots: Sequence[Pivot],
    *,
    name: str,
    color: str,
    symbol: str,
    click_context: KlineClickContext | None,
) -> go.Scatter:
    xs, ys, custom = _pivot_xy_customdata(pivots, click_context)
    return go.Scatter(
        name=name,
        x=xs,
        y=ys,
        mode="markers",
        marker={"color": color, "symbol": symbol, "size": 9, "opacity": 0.85},
        customdata=custom,
        hovertemplate="%{x}<br>price=%{y}<extra>%{fullData.name}</extra>",
    )
