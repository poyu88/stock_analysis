"""Analytics package (local extrema, zigzag, indicators).

Importing this package must not download market data or start UI servers.
"""

from __future__ import annotations

from app.analytics.extrema import (
    ALGORITHM_VERSION,
    PivotSet,
    detect_local_extrema,
    local_extrema_series_id,
    make_local_extrema_config,
)

__all__ = [
    "ALGORITHM_VERSION",
    "PivotSet",
    "detect_local_extrema",
    "local_extrema_series_id",
    "make_local_extrema_config",
]
