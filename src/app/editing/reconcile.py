"""Effective pivot derivation and smart fill (T06-B / D03-T06-B)."""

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
        existing: Prior pivot at the same key (AUTO/FILL upgrade keeps pivot_id).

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


def build_auto_fill_pivot(
    *,
    snapshot: MarketSnapshot,
    series_id: str,
    bar: Bar,
    pivot_type: PivotType,
    threshold: Decimal | None,
    algorithm_version: str,
) -> Pivot:
    """Build a derived AUTO_FILL pivot with deterministic pivot_id."""
    price = bar.high if pivot_type is PivotType.HIGH else bar.low
    pivot_id = f"{snapshot.snapshot_id}|{series_id}|{bar.bar_idx}|{pivot_type.value}"
    return Pivot(
        pivot_id=pivot_id,
        ticker=snapshot.ticker,
        snapshot_id=snapshot.snapshot_id,
        series_id=series_id,
        date=bar.date,
        bar_idx=bar.bar_idx,
        type=pivot_type,
        price=float(price),
        source=PivotSource.AUTO_FILL,
        status=PivotStatus.MANUAL,
        confirmed_at_date=None,
        window=None,
        threshold=threshold,
        algorithm_version=algorithm_version,
    )


def derive_base_pivots(
    auto_pivots: PivotSet,
    edit_events: tuple[EditCommand, ...],
    tombstones: tuple[str, ...],
    snapshot: MarketSnapshot,
    *,
    series_id: str,
    threshold: Decimal | None,
    algorithm_version: str,
) -> PivotSet:
    """Derive analysis-ordered base pivots (AUTO + direct MANUAL only)."""
    suppressed = set(tombstones)
    by_key: dict[tuple[Date, PivotType], Pivot] = {}

    for pivot in auto_pivots:
        if pivot.series_id != series_id:
            continue
        key = make_tombstone_key(series_id, pivot.date, pivot.type)
        if key in suppressed:
            continue
        by_key[(pivot.date, pivot.type)] = pivot

    auto_by_key: dict[tuple[Date, PivotType], Pivot] = {
        (pivot.date, pivot.type): pivot for pivot in auto_pivots if pivot.series_id == series_id
    }

    for event in edit_events:
        if event.series_id != series_id:
            continue
        if event.operation is EditOperation.ADD:
            if event.date is None or event.type is None:
                continue
            _apply_manual_add_to_base(
                by_key,
                suppressed=suppressed,
                snapshot=snapshot,
                series_id=series_id,
                day=event.date,
                pivot_type=event.type,
                threshold=threshold,
                algorithm_version=algorithm_version,
            )
            continue
        if event.operation is EditOperation.PAIR_ADD:
            if event.date is None:
                continue
            for pivot_type in (PivotType.HIGH, PivotType.LOW):
                _apply_manual_add_to_base(
                    by_key,
                    suppressed=suppressed,
                    snapshot=snapshot,
                    series_id=series_id,
                    day=event.date,
                    pivot_type=pivot_type,
                    threshold=threshold,
                    algorithm_version=algorithm_version,
                )
            continue
        if event.operation is EditOperation.DEMOTE:
            if event.date is None or event.type is None:
                continue
            slot = (event.date, event.type)
            key = make_tombstone_key(series_id, event.date, event.type)
            # Undo MANUAL overlay without creating a tombstone.
            if key in suppressed:
                by_key.pop(slot, None)
                continue
            restored = auto_by_key.get(slot)
            if restored is not None:
                by_key[slot] = restored
            else:
                by_key.pop(slot, None)

    effective = [
        pivot
        for pivot in by_key.values()
        if make_tombstone_key(series_id, pivot.date, pivot.type) not in suppressed
    ]
    return order_swing_pivots(effective, auto_pivots=auto_pivots)


def _apply_manual_add_to_base(
    by_key: dict[tuple[Date, PivotType], Pivot],
    *,
    suppressed: set[str],
    snapshot: MarketSnapshot,
    series_id: str,
    day: Date,
    pivot_type: PivotType,
    threshold: Decimal | None,
    algorithm_version: str,
) -> None:
    """Insert or upgrade one MANUAL pivot into the base map."""
    key = make_tombstone_key(series_id, day, pivot_type)
    if key in suppressed:
        return
    existing = by_key.get((day, pivot_type))
    manual = build_manual_pivot(
        snapshot=snapshot,
        series_id=series_id,
        day=day,
        pivot_type=pivot_type,
        threshold=threshold,
        algorithm_version=algorithm_version,
        existing=existing,
    )
    if manual is not None:
        by_key[(day, pivot_type)] = manual


def order_swing_pivots(
    pivots: list[Pivot],
    *,
    auto_pivots: PivotSet,
) -> PivotSet:
    """Order pivots by ``bar_idx`` with structure-inferred same-bar dual order.

    Same-bar HIGH+LOW: if both remain ``source=AUTO`` from the original auto set,
    preserve auto emission order; otherwise order from the previous pivot
    (prev HIGH → LOW,HIGH; prev LOW → HIGH,LOW). Manual duals with no previous
    pivot keep a provisional order; validation rejects them.
    """
    if not pivots:
        return ()

    by_bar: dict[int, list[Pivot]] = {}
    for pivot in pivots:
        by_bar.setdefault(pivot.bar_idx, []).append(pivot)

    auto_order: dict[tuple[Date, PivotType], int] = {}
    for index, pivot in enumerate(auto_pivots):
        auto_order[(pivot.date, pivot.type)] = index

    ordered: list[Pivot] = []
    for bar_idx in sorted(by_bar):
        group = by_bar[bar_idx]
        if len(group) == 1:
            ordered.append(group[0])
            continue
        highs = [pivot for pivot in group if pivot.type is PivotType.HIGH]
        lows = [pivot for pivot in group if pivot.type is PivotType.LOW]
        if len(highs) != 1 or len(lows) != 1 or len(group) != 2:
            ordered.extend(sorted(group, key=lambda item: 0 if item.type is PivotType.HIGH else 1))
            continue
        high = highs[0]
        low = lows[0]
        native = (
            high.source is PivotSource.AUTO
            and low.source is PivotSource.AUTO
            and (high.date, PivotType.HIGH) in auto_order
            and (low.date, PivotType.LOW) in auto_order
        )
        if native:
            if auto_order[(high.date, PivotType.HIGH)] < auto_order[(low.date, PivotType.LOW)]:
                ordered.extend([high, low])
            else:
                ordered.extend([low, high])
        elif not ordered or ordered[-1].type is PivotType.HIGH:
            ordered.extend([low, high])
        else:
            ordered.extend([high, low])
    return tuple(ordered)


def _canonical_extremum_bar(
    bars: tuple[Bar, ...],
    *,
    left_idx: int,
    right_idx: int,
    fill_type: PivotType,
) -> Bar | None:
    """Return the earliest canonical extremum bar in the open interval."""
    if middle_bar_count(left_idx, right_idx) <= 0:
        return None
    best: Bar | None = None
    for bar in bars:
        if bar.bar_idx <= left_idx or bar.bar_idx >= right_idx:
            continue
        if best is None:
            best = bar
            continue
        if fill_type is PivotType.LOW:
            if bar.low < best.low or (bar.low == best.low and bar.bar_idx < best.bar_idx):
                best = bar
        elif bar.high > best.high or (bar.high == best.high and bar.bar_idx < best.bar_idx):
            best = bar
    return best


def smart_fill_gaps(
    base: PivotSet,
    snapshot: MarketSnapshot,
    *,
    series_id: str,
    tombstones: tuple[str, ...],
    threshold: Decimal | None,
    algorithm_version: str,
    fill_eligibility: tuple[str, ...] = (),
) -> tuple[PivotSet, str | None, tuple[str, ...]]:
    """Insert one AUTO_FILL per same-type adjacent gap.

    ``tombstones`` suppress Base and default Fill Eligibility. Keys listed in
    ``fill_eligibility`` may become AUTO_FILL even when still tombstoned for
    Base (Historical Intent scheme B). Does not restore suppressed Base anchors.

    Returns:
        ``(filled_pivots, conflict_code_or_None, blocked_fill_keys)``.
        On ``TOMBSTONE_BLOCKS_FILL``, ``blocked_fill_keys`` lists every
        canonical key blocked in this pass (may be multiple gaps).
    """
    if len(base) < 2:
        return base, None, ()

    suppressed = set(tombstones)
    eligible = set(fill_eligibility)
    planned: list[tuple[Pivot, Pivot, PivotType, Bar]] = []
    blocked_keys: list[str] = []
    for index in range(len(base) - 1):
        left = base[index]
        right = base[index + 1]
        if left.type is not right.type:
            continue
        if middle_bar_count(left.bar_idx, right.bar_idx) <= 0:
            return (), "ALTERNATION_CONFLICT", ()
        fill_type = PivotType.LOW if left.type is PivotType.HIGH else PivotType.HIGH
        extremum = _canonical_extremum_bar(
            snapshot.bars,
            left_idx=left.bar_idx,
            right_idx=right.bar_idx,
            fill_type=fill_type,
        )
        if extremum is None:
            return (), "ALTERNATION_CONFLICT", ()
        key = make_tombstone_key(series_id, extremum.date, fill_type)
        if key in suppressed and key not in eligible:
            if key not in blocked_keys:
                blocked_keys.append(key)
            continue
        planned.append((left, right, fill_type, extremum))
    if blocked_keys:
        return (), "TOMBSTONE_BLOCKS_FILL", tuple(blocked_keys)

    fills_by_right_idx = {
        right.bar_idx: (fill_type, extremum) for _left, right, fill_type, extremum in planned
    }
    result: list[Pivot] = [base[0]]
    for index in range(len(base) - 1):
        right = base[index + 1]
        planned_fill = fills_by_right_idx.get(right.bar_idx)
        if planned_fill is not None and base[index].type is right.type:
            fill_type, extremum = planned_fill
            result.append(
                build_auto_fill_pivot(
                    snapshot=snapshot,
                    series_id=series_id,
                    bar=extremum,
                    pivot_type=fill_type,
                    threshold=threshold,
                    algorithm_version=algorithm_version,
                )
            )
        result.append(right)
    return tuple(result), None, ()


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
    """Derive **base** pivots only (AUTO + direct MANUAL; no smart fill).

    This preserves the T06-A-shaped helper responsibility: events and
    tombstones are applied, but ``AUTO_FILL`` is never inserted here.
    Callers that need full smart reconciliation **with** conflict codes must
    use :func:`reconcile_effective_pivots` (as ``apply_edit`` does).

    A legal empty base (no auto pivots and no surviving ADD events) returns
    ``()``. That empty result must not be confused with a smart-fill
    ``CONFLICT``, which is only reported by :func:`reconcile_effective_pivots`.
    """
    return derive_base_pivots(
        auto_pivots,
        edit_events,
        tombstones,
        snapshot,
        series_id=series_id,
        threshold=threshold,
        algorithm_version=algorithm_version,
    )


def reconcile_effective_pivots(
    auto_pivots: PivotSet,
    edit_events: tuple[EditCommand, ...],
    tombstones: tuple[str, ...],
    snapshot: MarketSnapshot,
    *,
    series_id: str,
    threshold: Decimal | None,
    algorithm_version: str,
    fill_eligibility: tuple[str, ...] = (),
) -> tuple[PivotSet, str | None, tuple[str, ...]]:
    """Build Effective pivots.

    Returns:
        ``(pivots, conflict_code_or_None, blocked_fill_keys)``.
    """
    base = derive_base_pivots(
        auto_pivots,
        edit_events,
        tombstones,
        snapshot,
        series_id=series_id,
        threshold=threshold,
        algorithm_version=algorithm_version,
    )
    filled, fill_conflict, blocked = smart_fill_gaps(
        base,
        snapshot,
        series_id=series_id,
        tombstones=tombstones,
        threshold=threshold,
        algorithm_version=algorithm_version,
        fill_eligibility=fill_eligibility,
    )
    if fill_conflict is not None:
        return (), fill_conflict, blocked
    conflict = validate_swing_sequence(filled)
    if conflict is not None:
        return (), conflict, ()
    return filled, None, ()


def _price_direction_conflict(left: Pivot, right: Pivot) -> str | None:
    """Return ZERO_AMPLITUDE / PRICE_DIRECTION_CONFLICT, or None if OK."""
    if left.type is right.type:
        return "ALTERNATION_CONFLICT"
    if left.type is PivotType.HIGH and right.type is PivotType.LOW:
        if left.price == right.price:
            return "ZERO_AMPLITUDE"
        if left.price < right.price:
            return "PRICE_DIRECTION_CONFLICT"
        return None
    if left.type is PivotType.LOW and right.type is PivotType.HIGH:
        if left.price == right.price:
            return "ZERO_AMPLITUDE"
        if left.price > right.price:
            return "PRICE_DIRECTION_CONFLICT"
        return None
    return "ALTERNATION_CONFLICT"


def validate_swing_sequence(pivots: PivotSet) -> str | None:
    """Return a conflict code if the sequence is illegal, else None.

    Same-bar opposite types are legal when structure-ordered (C06) and priced
    correctly. EV is **not** checked here. Residual same-type adjacency with or
    without middle bars is ``ALTERNATION_CONFLICT`` after smart fill.
    """
    for index in range(len(pivots) - 1):
        left = pivots[index]
        right = pivots[index + 1]
        if left.bar_idx == right.bar_idx:
            if left.type is right.type:
                return "ALTERNATION_CONFLICT"
            if index == 0:
                # Manual same-bar dual may not start a sequence; native AUTO may.
                if not (left.source is PivotSource.AUTO and right.source is PivotSource.AUTO):
                    return "SAME_BAR_OPPOSITE_TYPE"
            else:
                prev = pivots[index - 1]
                if prev.type is PivotType.HIGH and not (
                    left.type is PivotType.LOW and right.type is PivotType.HIGH
                ):
                    return "SAME_BAR_OPPOSITE_TYPE"
                if prev.type is PivotType.LOW and not (
                    left.type is PivotType.HIGH and right.type is PivotType.LOW
                ):
                    return "SAME_BAR_OPPOSITE_TYPE"
            price_code = _price_direction_conflict(left, right)
            if price_code is not None:
                return price_code
            continue
        if left.bar_idx > right.bar_idx:
            return "ORDER_CONFLICT"
        if left.type is right.type:
            return "ALTERNATION_CONFLICT"
        price_code = _price_direction_conflict(left, right)
        if price_code is not None:
            return price_code
    return None
