"""Effective pivot derivation and validation for T06-A (no smart fill)."""

from __future__ import annotations

from datetime import date as Date
from decimal import Decimal

from app.domain.models import (
    Bar,
    EditCommand,
    EditOperation,
    MarketSnapshot,
    Pivot,
    PivotSource,
    PivotStatus,
    PivotType,
)

PivotSet = tuple[Pivot, ...]


def make_tombstone_key(series_id: str, day: Date, pivot_type: PivotType) -> str:
    """Build a session-scoped deletion-suppression key.

    Args:
        series_id: Editable series identifier.
        day: Pivot calendar date.
        pivot_type: HIGH or LOW.

    Returns:
        ``series_id|YYYY-MM-DD|HIGH|LOW`` key string.
    """
    return f"{series_id}|{day.isoformat()}|{pivot_type.value}"


def middle_bar_count(left_bar_idx: int, right_bar_idx: int) -> int:
    """Return count of strict intermediate bar indices."""
    if right_bar_idx <= left_bar_idx + 1:
        return 0
    return right_bar_idx - left_bar_idx - 1


def _bars_by_date(snapshot: MarketSnapshot) -> dict[Date, Bar]:
    return {bar.date: bar for bar in snapshot.bars}


def build_manual_pivot(
    *,
    snapshot: MarketSnapshot,
    series_id: str,
    day: Date,
    pivot_type: PivotType,
    threshold: Decimal | None,
    algorithm_version: str,
    existing: Pivot | None = None,
) -> Pivot | None:
    """Create a MANUAL pivot from real OHLC for ``day``.

    Args:
        snapshot: Market snapshot.
        series_id: Editable series id.
        day: Target trading date.
        pivot_type: HIGH or LOW.
        threshold: Series threshold metadata.
        algorithm_version: Series algorithm version metadata.
        existing: Prior pivot at the same key (AUTO upgrade keeps pivot_id).

    Returns:
        MANUAL pivot, or None when ``day`` is absent from the snapshot.
    """
    bar = _bars_by_date(snapshot).get(day)
    if bar is None:
        return None
    price = bar.high if pivot_type is PivotType.HIGH else bar.low
    if (
        existing is not None
        and existing.bar_idx == bar.bar_idx
        and existing.type is pivot_type
        and existing.series_id == series_id
    ):
        pivot_id = existing.pivot_id
        thr = existing.threshold
        version = existing.algorithm_version
        window = existing.window
    else:
        pivot_id = f"{snapshot.snapshot_id}|{series_id}|{bar.bar_idx}|{pivot_type.value}"
        thr = threshold
        version = algorithm_version
        window = None
    return Pivot(
        pivot_id=pivot_id,
        ticker=snapshot.ticker,
        snapshot_id=snapshot.snapshot_id,
        series_id=series_id,
        date=day,
        bar_idx=bar.bar_idx,
        type=pivot_type,
        price=float(price),
        source=PivotSource.MANUAL,
        status=PivotStatus.MANUAL,
        confirmed_at_date=None,
        window=window,
        threshold=thr,
        algorithm_version=version,
    )


def derive_effective_pivots(
    auto_pivots: PivotSet,
    edit_events: tuple[EditCommand, ...],
    tombstones: tuple[str, ...],
    snapshot: MarketSnapshot,
    *,
    series_id: str,
    threshold: Decimal | None,
    algorithm_version: str,
) -> PivotSet:
    """Derive analysis-ordered effective pivots without smart fill.

    Args:
        auto_pivots: Immutable auto set for the editable series.
        edit_events: Successful edit intents (primary fact log).
        tombstones: Suppression keys derived from successful REMOVE.
        snapshot: Market snapshot providing real High/Low prices.
        series_id: Primary editable series id.
        threshold: Threshold stamped on brand-new MANUAL pivots.
        algorithm_version: Algorithm version for brand-new MANUAL pivots.

    Returns:
        Ordered effective pivot tuple.
    """
    suppressed = set(tombstones)
    by_key: dict[tuple[Date, PivotType], Pivot] = {}

    for pivot in auto_pivots:
        if pivot.series_id != series_id:
            continue
        key = make_tombstone_key(series_id, pivot.date, pivot.type)
        if key in suppressed:
            continue
        by_key[(pivot.date, pivot.type)] = pivot

    for event in edit_events:
        if event.series_id != series_id or event.operation is not EditOperation.ADD:
            continue
        if event.date is None or event.type is None:
            continue
        key = make_tombstone_key(series_id, event.date, event.type)
        if key in suppressed:
            continue
        existing = by_key.get((event.date, event.type))
        manual = build_manual_pivot(
            snapshot=snapshot,
            series_id=series_id,
            day=event.date,
            pivot_type=event.type,
            threshold=threshold,
            algorithm_version=algorithm_version,
            existing=existing,
        )
        if manual is not None:
            by_key[(event.date, event.type)] = manual

    effective = [
        pivot
        for pivot in by_key.values()
        if make_tombstone_key(series_id, pivot.date, pivot.type) not in suppressed
    ]
    effective.sort(key=lambda item: item.bar_idx)
    return tuple(effective)


def validate_swing_sequence(pivots: PivotSet) -> str | None:
    """Return a conflict code if the sequence is illegal for T06-A, else None.

    Args:
        pivots: Candidate effective sequence in analysis order.

    Returns:
        Conflict code string, or None when valid.
    """
    for index in range(len(pivots) - 1):
        left = pivots[index]
        right = pivots[index + 1]
        if left.bar_idx == right.bar_idx:
            if left.type is right.type:
                return "ALTERNATION_CONFLICT"
            return "SAME_BAR_OPPOSITE_TYPE"
        if left.bar_idx > right.bar_idx:
            return "ORDER_CONFLICT"
        if left.type is right.type:
            if middle_bar_count(left.bar_idx, right.bar_idx) > 0:
                return "NEEDS_SMART_FILL"
            return "ALTERNATION_CONFLICT"
        if left.type is PivotType.HIGH and right.type is PivotType.LOW:
            if left.price == right.price:
                return "ZERO_AMPLITUDE"
            if left.price < right.price:
                return "PRICE_DIRECTION_CONFLICT"
        elif left.type is PivotType.LOW and right.type is PivotType.HIGH:
            if left.price == right.price:
                return "ZERO_AMPLITUDE"
            if left.price > right.price:
                return "PRICE_DIRECTION_CONFLICT"
    return None
