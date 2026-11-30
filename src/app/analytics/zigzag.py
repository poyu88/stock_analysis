"""ZigZag reversal detection (T05 / M03c / FR-04).

Implements Owner-approved D02-T05 rules using a pure Python O(n) state machine.
Does not download market data, depend on scipy, or call local extrema.
"""

from __future__ import annotations

from datetime import date as Date
from decimal import Decimal, localcontext
from enum import Enum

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

ALGORITHM_VERSION = "zigzag-v1"

PivotSet = tuple[Pivot, ...]

_ONE = Decimal("1")
_MIN_DECIMAL_PREC = 28


class _Trend(Enum):
    """Internal ZigZag direction state."""

    NEUTRAL = 0
    UP = 1
    DOWN = -1


def _operand_prec(*values: Decimal) -> int:
    """Return Decimal precision large enough to preserve operand distinctions."""
    digit_total = sum(len(value.as_tuple().digits) for value in values)
    return max(_MIN_DECIMAL_PREC, digit_total + 4)


def make_zigzag_config(threshold: Decimal) -> AnalysisConfig:
    """Build a ZIGZAG AnalysisConfig with the T05 algorithm version.

    Args:
        threshold: Internal ratio Decimal in ``[0.005, 0.30]`` (0.05 means 5%).

    Returns:
        Validated ``AnalysisConfig`` for ZigZag.
    """
    return AnalysisConfig(
        method=AnalysisMethod.ZIGZAG,
        window=None,
        threshold=threshold,
        override_ranges=(),
        algorithm_version=ALGORITHM_VERSION,
    )


def normalize_threshold_token(threshold: Decimal) -> str:
    """Return a stable threshold token for series_id.

    Equal mathematical ratios (e.g. ``0.05`` vs ``0.0500``) share one token.
    Unequal Decimals keep distinct tokens even when ambient/fixed normalize
    precision would otherwise collapse them (exact coefficient trailing-zero
    strip; no context rounding).

    Args:
        threshold: Finite Decimal ratio.

    Returns:
        Non-scientific decimal string without redundant trailing zeros.
    """
    if not threshold.is_finite():
        msg = "threshold token requires a finite Decimal"
        raise ValueError(msg)
    sign, digits, raw_exponent = threshold.as_tuple()
    # Finite Decimals always expose an int exponent (not NaN/Infinity markers).
    assert isinstance(raw_exponent, int)
    exponent = raw_exponent
    digs = list(digits)
    while len(digs) > 1 and digs[-1] == 0:
        digs.pop()
        exponent += 1

    if exponent >= 0:
        text = "".join(str(digit) for digit in digs) + ("0" * exponent)
    else:
        place = -exponent
        if len(digs) <= place:
            digs = [0] * (place - len(digs)) + digs
            int_digits = [0]
            frac_digits = digs
        else:
            split_at = len(digs) - place
            int_digits = digs[:split_at]
            frac_digits = digs[split_at:]
        text = (
            "".join(str(digit) for digit in int_digits)
            + "."
            + "".join(str(digit) for digit in frac_digits)
        )
    if sign:
        return f"-{text}"
    return text


def zigzag_series_id(ticker: str, threshold: Decimal, algorithm_version: str) -> str:
    """Build a deterministic series_id for a ZigZag parameter set.

    Args:
        ticker: Instrument ticker.
        threshold: ZigZag reversal ratio.
        algorithm_version: Algorithm version string.

    Returns:
        Stable series identifier including method and normalized threshold.
    """
    token = normalize_threshold_token(threshold)
    return f"{ticker}|ZIGZAG|t{token}|{algorithm_version}"


def zigzag_pivot_id(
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


def detect_zigzag(snapshot: MarketSnapshot, config: AnalysisConfig) -> PivotSet:
    """Detect ZigZag highs/lows on an analysis-ready snapshot.

    Rules (D02-T05, Owner 2026-11-30): see SPEC §5.2.

    Args:
        snapshot: Analysis-ready ``MarketSnapshot``.
        config: Must be ``ZIGZAG`` with threshold and matching algorithm version.

    Returns:
        ``tuple[Pivot, ...]`` in state-machine ``bar_idx`` order (alternating).

    Raises:
        DomainError: Non analysis-ready snapshot, invalid config method, or
            ``algorithm_version`` that does not match this implementation.
    """
    require_analysis_ready_snapshot(snapshot)
    if config.method is not AnalysisMethod.ZIGZAG:
        raise DomainError(
            code="INVALID_STRUCTURE",
            message="detect_zigzag requires AnalysisMethod.ZIGZAG",
            affected=("method",),
            retryable=False,
        )
    if config.algorithm_version != ALGORITHM_VERSION:
        raise DomainError(
            code="INVALID_VALUE",
            message=(
                f"algorithm_version must match implemented ZigZag version {ALGORITHM_VERSION!r}"
            ),
            affected=("algorithm_version",),
            retryable=False,
        )
    assert config.threshold is not None
    threshold = config.threshold
    bars = snapshot.bars
    if len(bars) < 2:
        return ()

    series_id = zigzag_series_id(
        snapshot.ticker,
        threshold,
        config.algorithm_version,
    )
    pivots: list[Pivot] = []

    high_idx = 0
    low_idx = 0
    last_high = bars[0].high
    last_low = bars[0].low
    trend = _Trend.NEUTRAL

    for index in range(1, len(bars)):
        bar = bars[index]
        if trend is _Trend.NEUTRAL:
            trend, high_idx, low_idx, last_high, last_low = _step_neutral(
                bars=bars,
                index=index,
                bar=bar,
                threshold=threshold,
                high_idx=high_idx,
                low_idx=low_idx,
                last_high=last_high,
                last_low=last_low,
                snapshot=snapshot,
                series_id=series_id,
                algorithm_version=config.algorithm_version,
                pivots=pivots,
            )
        elif trend is _Trend.UP:
            trend, high_idx, low_idx, last_high, last_low = _step_up(
                bars=bars,
                index=index,
                bar=bar,
                threshold=threshold,
                high_idx=high_idx,
                low_idx=low_idx,
                last_high=last_high,
                last_low=last_low,
                snapshot=snapshot,
                series_id=series_id,
                algorithm_version=config.algorithm_version,
                pivots=pivots,
            )
        else:
            trend, high_idx, low_idx, last_high, last_low = _step_down(
                bars=bars,
                index=index,
                bar=bar,
                threshold=threshold,
                high_idx=high_idx,
                low_idx=low_idx,
                last_high=last_high,
                last_low=last_low,
                snapshot=snapshot,
                series_id=series_id,
                algorithm_version=config.algorithm_version,
                pivots=pivots,
            )

    if trend is _Trend.UP:
        pivots.append(
            _build_pivot(
                snapshot=snapshot,
                series_id=series_id,
                bar=bars[high_idx],
                pivot_type=PivotType.HIGH,
                price=last_high,
                status=PivotStatus.PROVISIONAL,
                confirmed_at=None,
                threshold=threshold,
                algorithm_version=config.algorithm_version,
            )
        )
    elif trend is _Trend.DOWN:
        pivots.append(
            _build_pivot(
                snapshot=snapshot,
                series_id=series_id,
                bar=bars[low_idx],
                pivot_type=PivotType.LOW,
                price=last_low,
                status=PivotStatus.PROVISIONAL,
                confirmed_at=None,
                threshold=threshold,
                algorithm_version=config.algorithm_version,
            )
        )

    return tuple(pivots)


def _price_dec(price: float) -> Decimal:
    return Decimal(str(price))


def _meets_up_from_trough(trough: float, high: float, threshold: Decimal) -> bool:
    """True when High reaches upward move from trough (neutral up or DOWN→UP)."""
    trough_d = _price_dec(trough)
    high_d = _price_dec(high)
    with localcontext() as ctx:
        ctx.prec = _operand_prec(trough_d, high_d, threshold)
        return high_d >= trough_d * (_ONE + threshold)


def _meets_down_from_peak(peak: float, low: float, threshold: Decimal) -> bool:
    """True when Low reaches downward move from peak (neutral down or UP→DOWN)."""
    peak_d = _price_dec(peak)
    low_d = _price_dec(low)
    with localcontext() as ctx:
        ctx.prec = _operand_prec(peak_d, low_d, threshold)
        return low_d <= peak_d * (_ONE - threshold)


def _update_neutral_candidates(
    *,
    bar: Bar,
    index: int,
    high_idx: int,
    low_idx: int,
    last_high: float,
    last_low: float,
) -> tuple[int, int, float, float]:
    if bar.high > last_high:
        last_high = bar.high
        high_idx = index
    if bar.low < last_low:
        last_low = bar.low
        low_idx = index
    return high_idx, low_idx, last_high, last_low


def _step_neutral(
    *,
    bars: tuple[Bar, ...],
    index: int,
    bar: Bar,
    threshold: Decimal,
    high_idx: int,
    low_idx: int,
    last_high: float,
    last_low: float,
    snapshot: MarketSnapshot,
    series_id: str,
    algorithm_version: str,
    pivots: list[Pivot],
) -> tuple[_Trend, int, int, float, float]:
    up = _meets_up_from_trough(last_low, bar.high, threshold)
    down = _meets_down_from_peak(last_high, bar.low, threshold)
    new_lower_low = bar.low < last_low
    new_higher_high = bar.high > last_high

    # Dual-direction or start-extremum ambiguity → defer, update candidates.
    if (up and down) or (up and new_lower_low) or (down and new_higher_high):
        high_idx, low_idx, last_high, last_low = _update_neutral_candidates(
            bar=bar,
            index=index,
            high_idx=high_idx,
            low_idx=low_idx,
            last_high=last_high,
            last_low=last_low,
        )
        return _Trend.NEUTRAL, high_idx, low_idx, last_high, last_low

    if up:
        pivots.append(
            _build_pivot(
                snapshot=snapshot,
                series_id=series_id,
                bar=bars[low_idx],
                pivot_type=PivotType.LOW,
                price=last_low,
                status=PivotStatus.CONFIRMED,
                confirmed_at=bar.date,
                threshold=threshold,
                algorithm_version=algorithm_version,
            )
        )
        return _Trend.UP, index, low_idx, bar.high, last_low

    if down:
        pivots.append(
            _build_pivot(
                snapshot=snapshot,
                series_id=series_id,
                bar=bars[high_idx],
                pivot_type=PivotType.HIGH,
                price=last_high,
                status=PivotStatus.CONFIRMED,
                confirmed_at=bar.date,
                threshold=threshold,
                algorithm_version=algorithm_version,
            )
        )
        return _Trend.DOWN, high_idx, index, last_high, bar.low

    high_idx, low_idx, last_high, last_low = _update_neutral_candidates(
        bar=bar,
        index=index,
        high_idx=high_idx,
        low_idx=low_idx,
        last_high=last_high,
        last_low=last_low,
    )
    return _Trend.NEUTRAL, high_idx, low_idx, last_high, last_low


def _step_up(
    *,
    bars: tuple[Bar, ...],
    index: int,
    bar: Bar,
    threshold: Decimal,
    high_idx: int,
    low_idx: int,
    last_high: float,
    last_low: float,
    snapshot: MarketSnapshot,
    series_id: str,
    algorithm_version: str,
    pivots: list[Pivot],
) -> tuple[_Trend, int, int, float, float]:
    if bar.high > last_high:
        return _Trend.UP, index, low_idx, bar.high, last_low
    if _meets_down_from_peak(last_high, bar.low, threshold):
        pivots.append(
            _build_pivot(
                snapshot=snapshot,
                series_id=series_id,
                bar=bars[high_idx],
                pivot_type=PivotType.HIGH,
                price=last_high,
                status=PivotStatus.CONFIRMED,
                confirmed_at=bar.date,
                threshold=threshold,
                algorithm_version=algorithm_version,
            )
        )
        return _Trend.DOWN, high_idx, index, last_high, bar.low
    return _Trend.UP, high_idx, low_idx, last_high, last_low


def _step_down(
    *,
    bars: tuple[Bar, ...],
    index: int,
    bar: Bar,
    threshold: Decimal,
    high_idx: int,
    low_idx: int,
    last_high: float,
    last_low: float,
    snapshot: MarketSnapshot,
    series_id: str,
    algorithm_version: str,
    pivots: list[Pivot],
) -> tuple[_Trend, int, int, float, float]:
    if bar.low < last_low:
        return _Trend.DOWN, high_idx, index, last_high, bar.low
    if _meets_up_from_trough(last_low, bar.high, threshold):
        pivots.append(
            _build_pivot(
                snapshot=snapshot,
                series_id=series_id,
                bar=bars[low_idx],
                pivot_type=PivotType.LOW,
                price=last_low,
                status=PivotStatus.CONFIRMED,
                confirmed_at=bar.date,
                threshold=threshold,
                algorithm_version=algorithm_version,
            )
        )
        return _Trend.UP, index, low_idx, bar.high, last_low
    return _Trend.DOWN, high_idx, low_idx, last_high, last_low


def _build_pivot(
    *,
    snapshot: MarketSnapshot,
    series_id: str,
    bar: Bar,
    pivot_type: PivotType,
    price: float,
    status: PivotStatus,
    confirmed_at: Date | None,
    threshold: Decimal,
    algorithm_version: str,
) -> Pivot:
    """Assemble a Pivot with deterministic identifiers."""
    pivot_id = zigzag_pivot_id(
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
        window=None,
        threshold=threshold,
        algorithm_version=algorithm_version,
    )
