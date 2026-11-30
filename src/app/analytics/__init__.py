"""Analytics package (local extrema, zigzag, indicators).

Importing this package must not download market data or start UI servers.

Version constants:
    ``ALGORITHM_VERSION`` remains the T04-compatible alias for
    ``local-extrema-v1``. Prefer ``LOCAL_EXTREMA_ALGORITHM_VERSION`` or
    ``ZIGZAG_ALGORITHM_VERSION`` (OR-T05-N3). Do not treat package-level
    ``ALGORITHM_VERSION`` as a ZigZag or generic analytics version.
"""

from __future__ import annotations

from app.analytics.extrema import (
    ALGORITHM_VERSION,
    PivotSet,
    detect_local_extrema,
    local_extrema_series_id,
    make_local_extrema_config,
)
from app.analytics.extrema import (
    ALGORITHM_VERSION as LOCAL_EXTREMA_ALGORITHM_VERSION,
)
from app.analytics.zigzag import (
    ALGORITHM_VERSION as ZIGZAG_ALGORITHM_VERSION,
)
from app.analytics.zigzag import (
    detect_zigzag,
    make_zigzag_config,
    zigzag_series_id,
)

__all__ = [
    "ALGORITHM_VERSION",
    "LOCAL_EXTREMA_ALGORITHM_VERSION",
    "ZIGZAG_ALGORITHM_VERSION",
    "PivotSet",
    "detect_local_extrema",
    "detect_zigzag",
    "local_extrema_series_id",
    "make_local_extrema_config",
    "make_zigzag_config",
    "zigzag_series_id",
]
