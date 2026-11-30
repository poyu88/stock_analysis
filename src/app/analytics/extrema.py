"""Fixed-window local extrema detection (T04 / M03b / FR-03).

Implements Owner-approved D02-T04 rules using pure Python sequence comparison.
Does not download market data or depend on scipy.
"""

from __future__ import annotations

from datetime import date as Date

from app.domain.errors import DomainError
from app.domain.models import (
    AnalysisConfig,
    AnalysisMethod,
    Bar,
    MarketSnapshot,
    Pivot,
    PivotSource,
    PivotStatus,
    PivotType,
)
from app.market.session import require_analysis_ready_snapshot

ALGORITHM_VERSION = "local-extrema-v1"

PivotSet = tuple[Pivot, ...]

_TYPE_SORT_ORDER = {
    PivotType.HIGH: 0,
    PivotType.LOW: 1,
}


def make_local_extrema_config(window: int) -> AnalysisConfig:
    """Build a LOCAL_EXTREMA AnalysisConfig with the T04 algorithm version.

    Args:
        window: Positive integer; left/right neighbour count (span ``2*window+1``).

    Returns:
        Validated ``AnalysisConfig`` for local extrema.
    """
    return AnalysisConfig(
        method=AnalysisMethod.LOCAL_EXTREMA,
        window=window,
        threshold=None,
        override_ranges=(),
        algorithm_version=ALGORITHM_VERSION,
    )


def local_extrema_series_id(ticker: str, window: int, algorithm_version: str) -> str:
    """Build a deterministic series_id for a local-extrema parameter set.

    Args:
        ticker: Instrument ticker.
        window: Extrema window parameter.
        algorithm_version: Algorithm version string.

    Returns:
        Stable series identifier including method and window.
    """
    return f"{ticker}|LOCAL_EXTREMA|w{window}|{algorithm_version}"


def local_extrema_pivot_id(
    snapshot_id: str,
    series_id: str,
    bar_idx: int,
    pivot_type: PivotType,
) -> str:
    """Build a deterministic pivot_id unique within a snapshot/series.

    Args:
        snapshot_id: Market snapshot identifier.
        series_id: Analysis series identifier.
        bar_idx: Effective bar index.
        pivot_type: HIGH or LOW.

    Returns:
        Stable pivot identifier.
    """
    return f"{snapshot_id}|{series_id}|{bar_idx}|{pivot_type.value}"


def detect_local_extrema(snapshot: MarketSnapshot, config: AnalysisConfig) -> PivotSet:
    """Detect fixed-window local highs and lows on an analysis-ready snapshot.

    Rules (D02-T04, Owner 2026-11-30):

    * ``window=n`` compares each candidate against ``n`` effective bars on each
      side (full span ``2n+1``).
    * HIGH uses ``Bar.high`` with ``>=``; LOW uses ``Bar.low`` with ``<=``.
    * Left side incomplete (``bar_idx < n``): no candidate.
    * Left complete, right incomplete: emit ``PROVISIONAL`` if all available
      neighbours satisfy the comparator; ``confirmed_at_date`` is ``None``.
    * Both sides complete: emit ``CONFIRMED`` with
      ``confirmed_at_date = bars[i+n].date``.
    * Equal-price platforms keep every qualifying bar; no H/L alternation.
    * Insufficient data yields an empty tuple (not invented pivots).

    Args:
        snapshot: Analysis-ready ``MarketSnapshot``.
        config: Must be ``LOCAL_EXTREMA`` with a positive ``window``.

    Returns:
        Deterministically sorted ``tuple[Pivot, ...]`` (by ``bar_idx``, then
        HIGH before LOW).

    Raises:
        DomainError: Non analysis-ready snapshot, invalid config method, or
            ``algorithm_version`` that does not match this implementation.
    """
    require_analysis_ready_snapshot(snapshot)
    if config.method is not AnalysisMethod.LOCAL_EXTREMA:
        raise DomainError(
            code="INVALID_STRUCTURE",
            message="detect_local_extrema requires AnalysisMethod.LOCAL_EXTREMA",
            affected=("method",),
            retryable=False,
        )
    if config.algorithm_version != ALGORITHM_VERSION:
        raise DomainError(
            code="INVALID_VALUE",
            message=(
                "algorithm_version must match implemented local extrema "
                f"version {ALGORITHM_VERSION!r}"
            ),
            affected=("algorithm_version",),
            retryable=False,
        )
    # AnalysisConfig enforces a positive window for LOCAL_EXTREMA.
    assert config.window is not None
    window = config.window
    bars = snapshot.bars
    if not bars:
        return ()

    series_id = local_extrema_series_id(
        snapshot.ticker,
        window,
        config.algorithm_version,
    )
    highs = [bar.high for bar in bars]
    lows = [bar.low for bar in bars]
    pivots: list[Pivot] = []

    for index, bar in enumerate(bars):
        high_status = _evaluate_candidate(highs, index, window, is_high=True)
        if high_status is not None:
            pivots.append(
                _build_pivot(
                    snapshot=snapshot,
                    series_id=series_id,
                    bar=bar,
                    pivot_type=PivotType.HIGH,
                    price=bar.high,
                    status=high_status,
                    confirmed_at=_confirmed_at(bars, index, window, high_status),
                    window=window,
                    algorithm_version=config.algorithm_version,
                )
            )
        low_status = _evaluate_candidate(lows, index, window, is_high=False)
        if low_status is not None:
            pivots.append(
                _build_pivot(
                    snapshot=snapshot,
                    series_id=series_id,
                    bar=bar,
                    pivot_type=PivotType.LOW,
                    price=bar.low,
                    status=low_status,
                    confirmed_at=_confirmed_at(bars, index, window, low_status),
                    window=window,
                    algorithm_version=config.algorithm_version,
                )
            )

    pivots.sort(key=lambda pivot: (pivot.bar_idx, _TYPE_SORT_ORDER[pivot.type]))
    return tuple(pivots)


def _evaluate_candidate(
    values: list[float],
    index: int,
    window: int,
    *,
    is_high: bool,
) -> PivotStatus | None:
    """Return CONFIRMED/PROVISIONAL if ``index`` is a local extremum, else None."""
    if index < window:
        return None

    right_available = len(values) - 1 - index
    candidate = values[index]

    for offset in range(1, window + 1):
        left = values[index - offset]
        if is_high:
            if not candidate >= left:
                return None
        elif not candidate <= left:
            return None

    for offset in range(1, min(window, right_available) + 1):
        right = values[index + offset]
        if is_high:
            if not candidate >= right:
                return None
        elif not candidate <= right:
            return None

    if right_available >= window:
        return PivotStatus.CONFIRMED
    return PivotStatus.PROVISIONAL


def _confirmed_at(
    bars: tuple[Bar, ...],
    index: int,
    window: int,
    status: PivotStatus,
) -> Date | None:
    """Confirmation date is the right-hand n-th effective bar date."""
    if status is not PivotStatus.CONFIRMED:
        return None
    return bars[index + window].date


def _build_pivot(
    *,
    snapshot: MarketSnapshot,
    series_id: str,
    bar: Bar,
    pivot_type: PivotType,
    price: float,
    status: PivotStatus,
    confirmed_at: Date | None,
    window: int,
    algorithm_version: str,
) -> Pivot:
    """Assemble a Pivot with deterministic identifiers."""
    pivot_id = local_extrema_pivot_id(
        snapshot.snapshot_id,
        series_id,
        bar.bar_idx,
        pivot_type,
    )
    return Pivot(
        pivot_id=pivot_id,
        ticker=snapshot.ticker,
        snapshot_id=snapshot.snapshot_id,
        series_id=series_id,
        date=bar.date,
        bar_idx=bar.bar_idx,
        type=pivot_type,
        price=price,
        source=PivotSource.AUTO,
        status=status,
        confirmed_at_date=confirmed_at,
        window=window,
        threshold=None,
        algorithm_version=algorithm_version,
    )
