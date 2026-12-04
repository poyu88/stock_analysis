"""Visualization factories (M08).

Importing this package must not download market data or start a Dash server.
"""

from __future__ import annotations

from app.visualization.kline import KlineClickContext, build_kline_figure

__all__ = [
    "KlineClickContext",
    "build_kline_figure",
]
