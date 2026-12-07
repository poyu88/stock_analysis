"""Visualization factories (M08).

Importing this package must not download market data or start a Dash server.
"""

from __future__ import annotations

from app.visualization.kline import (
    KlineClickContext,
    VisibleOhlcExtremes,
    apply_visible_y_autoscale,
    build_kline_figure,
    format_visible_extremes_label,
    parse_xaxis_range_from_relayout,
    visible_ohlc_extremes,
)

__all__ = [
    "KlineClickContext",
    "VisibleOhlcExtremes",
    "apply_visible_y_autoscale",
    "build_kline_figure",
    "format_visible_extremes_label",
    "parse_xaxis_range_from_relayout",
    "visible_ohlc_extremes",
]
