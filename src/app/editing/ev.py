"""Exceptional Volatility qualification (T06-C / D03-T06-C).

EV gates **manual creation** of new same-bar dual pivots only. It is not a
global swing validator and does not alter T04/T05 auto detection.
"""

from __future__ import annotations

from datetime import date as Date
from statistics import median

from app.domain.models import MarketSnapshot

# SPEC §6.3.2 frozen constants (not AnalysisConfig).
EV_LOOKBACK_N = 20
EV_RELATIVE_K = 2.0
EV_ABS_THRESHOLD = 0.08


def daily_range_ratio(*, high: float, low: float, previous_close: float) -> float:
    """Return ``(High - Low) / previous_close`` (Intraday Range)."""
    return (high - low) / previous_close


def is_ev_qualified(snapshot: MarketSnapshot, day: Date) -> bool:
    """Return whether ``day`` qualifies for manual same-bar dual creation.

    Rules (SPEC §6.3.2):
    - No valid previous close → not qualified.
    - ``absolute_ok`` if ``daily_range >= 0.08``.
    - ``relative_ok`` if at least 20 prior ranges exist, median ≠ 0, and
      ``daily_range >= 2 * median``; otherwise relative is disabled.
    - Qualified iff absolute OR relative (when enabled).
    - Lookback excludes the target bar and all future bars.
    """
    bars = snapshot.bars
    target_idx: int | None = None
    for index, bar in enumerate(bars):
        if bar.date == day:
            target_idx = index
            break
    if target_idx is None or target_idx < 1:
        return False

    previous_close = bars[target_idx - 1].close
    if previous_close <= 0:
        return False

    target = bars[target_idx]
    day_range = daily_range_ratio(
        high=target.high,
        low=target.low,
        previous_close=previous_close,
    )
    absolute_ok = day_range >= EV_ABS_THRESHOLD

    prior_ranges: list[float] = []
    for index in range(1, target_idx):
        prev_close = bars[index - 1].close
        if prev_close <= 0:
            continue
        prior_ranges.append(
            daily_range_ratio(
                high=bars[index].high,
                low=bars[index].low,
                previous_close=prev_close,
            )
        )

    relative_ok = False
    if len(prior_ranges) >= EV_LOOKBACK_N:
        normal = float(median(prior_ranges[-EV_LOOKBACK_N:]))
        if normal != 0:
            relative_ok = day_range >= EV_RELATIVE_K * normal

    return absolute_ok or relative_ok
