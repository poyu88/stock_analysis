"""Apply pivot edit commands (T06-B Lock/Demote/Pair REMOVE evolution)."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, date, datetime

from app.analytics.zigzag import zigzag_series_id
from app.domain.errors import DomainError
from app.domain.models import (
    AnalysisMethod,
    EditCommand,
    EditOperation,
    EditResult,
    EditResultStatus,
    MarketSnapshot,
    Pivot,
    PivotSource,
    PivotStatus,
    PivotType,
    Session,
)
from app.editing.ev import is_ev_qualified
from app.editing.reconcile import (
    make_tombstone_key,
    reconcile_effective_pivots,
)
from app.market.session import require_analysis_ready_snapshot


@dataclass(frozen=True)
class RemoveAlternative:
    """Engine-validated alternative after single-point REMOVE_REQUIRES_SAME_PIVOT."""

    kind: str
    pivot_ids: tuple[str, ...]
    label: str
    dates: tuple[str, ...]
    types: tuple[str, ...]
    prices: tuple[float, ...]
    sources: tuple[str, ...]


def _error(code: str, message: str, *affected: str) -> EditResult:
    return EditResult(
        status=EditResultStatus.ERROR,
        code=code,
        message=message,
        affected=affected,
        session=None,
    )


def _conflict(code: str, message: str, *affected: str) -> EditResult:
    return EditResult(
        status=EditResultStatus.CONFLICT,
        code=code,
        message=message,
        affected=affected,
        session=None,
    )


def _no_op(code: str, message: str, *affected: str) -> EditResult:
    return EditResult(
        status=EditResultStatus.NO_OP,
        code=code,
        message=message,
        affected=affected,
        session=None,
    )


def _expected_series_id(session: Session) -> str | None:
    """Resolve the editable ZigZag series id from session config."""
    if session.config.method is not AnalysisMethod.ZIGZAG:
        return None
    if session.config.threshold is None:
        return None
    return zigzag_series_id(
        session.active_query.ticker,
        session.config.threshold,
        session.config.algorithm_version,
    )


def _find_effective_pivot(pivots: tuple[Pivot, ...], pivot_id: str) -> Pivot | None:
    for pivot in pivots:
        if pivot.pivot_id == pivot_id:
            return pivot
    return None


def _semantic_key(series_id: str, pivot: Pivot) -> str:
    return make_tombstone_key(series_id, pivot.date, pivot.type)


def pivot_is_locked(session: Session, pivot: Pivot, *, series_id: str) -> bool:
    """Return whether direct REMOVE is blocked by Lock (Source defaults apply)."""
    key = _semantic_key(series_id, pivot)
    if key in session.locked_keys:
        return True
    if key in session.unlocked_keys:
        return False
    # Direct MANUAL defaults UNLOCKED; AUTO / AUTO_FILL default LOCKED.
    return not (pivot.source is PivotSource.MANUAL and pivot.status is PivotStatus.MANUAL)


def _present_keys(series_id: str, pivots: tuple[Pivot, ...]) -> set[str]:
    return {_semantic_key(series_id, pivot) for pivot in pivots}


def _prune_keys(keys: tuple[str, ...], present: set[str]) -> tuple[str, ...]:
    return tuple(key for key in keys if key in present)


def _candidate_session(
    session: Session,
    *,
    events: tuple[EditCommand, ...],
    tombstones: tuple[str, ...],
    effective: tuple[Pivot, ...],
    unlocked_keys: tuple[str, ...],
    locked_keys: tuple[str, ...],
    fill_eligibility: tuple[str, ...],
) -> Session:
    return Session(
        session_id=session.session_id,
        active_query=session.active_query,
        snapshot_id=session.snapshot_id,
        config=session.config,
        auto_pivots=session.auto_pivots,
        edit_events=events,
        tombstones=tombstones,
        effective_pivots=effective,
        history=(),
        revision=session.revision + 1,
        trade_batch_id=session.trade_batch_id,
        unlocked_keys=unlocked_keys,
        locked_keys=locked_keys,
        fill_eligibility=fill_eligibility,
    )


def _reconcile(
    session: Session,
    snapshot: MarketSnapshot,
    *,
    series_id: str,
    events: tuple[EditCommand, ...],
    tombstones: tuple[str, ...],
    fill_eligibility: tuple[str, ...] | None = None,
) -> tuple[tuple[Pivot, ...], str | None, tuple[str, ...]]:
    eligibility = session.fill_eligibility if fill_eligibility is None else fill_eligibility
    return reconcile_effective_pivots(
        session.auto_pivots,
        events,
        tombstones,
        snapshot,
        series_id=series_id,
        threshold=session.config.threshold,
        algorithm_version=session.config.algorithm_version,
        fill_eligibility=eligibility,
    )


def _delta_summary(
    before: tuple[Pivot, ...],
    after: tuple[Pivot, ...],
) -> str:
    """Build a human-readable delta for SUCCESS messages."""
    before_ids = {pivot.pivot_id: pivot for pivot in before}
    after_ids = {pivot.pivot_id: pivot for pivot in after}
    added = sum(1 for pid in after_ids if pid not in before_ids)
    removed = sum(1 for pid in before_ids if pid not in after_ids)
    total_auto_fill_count = sum(1 for pivot in after if pivot.source is PivotSource.AUTO_FILL)
    return (
        f"added={added}, removed={removed}, "
        f"total_auto_fill_count={total_auto_fill_count}; "
        "candidate session only (T07 commits history)"
    )


def _format_blocked_keys(
    snapshot: MarketSnapshot,
    blocked_keys: tuple[str, ...],
) -> str:
    parts: list[str] = []
    bars = {bar.date.isoformat(): bar for bar in snapshot.bars}
    for key in blocked_keys:
        pieces = key.split("|")
        day_s = pieces[-2] if len(pieces) >= 2 else "?"
        typ = pieces[-1] if pieces else "?"
        bar = bars.get(day_s)
        if bar is None:
            parts.append(f"{day_s} {typ}")
            continue
        price = bar.high if typ == "HIGH" else bar.low
        parts.append(f"{day_s} {typ}@{price:g}")
    return "; ".join(parts)


def apply_edit(session: Session, command: EditCommand, snapshot: MarketSnapshot) -> EditResult:
    """Validate and produce an immutable edit *candidate* (T06-B / T06-C).

    Does **not** perform formal session commit, history push, or undo (T07).
    """
    if command.expected_revision != session.revision:
        return _error(
            "STALE_REVISION",
            "command.expected_revision does not match session.revision; "
            "this edit was not applied and the analysis is unchanged",
            "expected_revision",
            "revision",
        )

    if any(event.command_id == command.command_id for event in session.edit_events):
        return _no_op(
            "DUPLICATE_COMMAND",
            "command_id already applied successfully in this session; no changes made",
            "command_id",
        )

    supported = {
        EditOperation.ADD,
        EditOperation.PAIR_ADD,
        EditOperation.REMOVE,
        EditOperation.LOCK,
        EditOperation.UNLOCK,
        EditOperation.DEMOTE,
    }
    if command.operation not in supported:
        return _error(
            "UNSUPPORTED_OPERATION",
            f"operation {command.operation.value} is not supported in T06 editing; "
            "this edit was not applied",
            "operation",
        )

    if snapshot.snapshot_id != session.snapshot_id:
        return _error(
            "SNAPSHOT_MISMATCH",
            "snapshot.snapshot_id does not match session.snapshot_id; this edit was not applied",
            "snapshot_id",
        )

    if snapshot.ticker != session.active_query.ticker:
        return _error(
            "TICKER_MISMATCH",
            "snapshot.ticker does not match session.active_query.ticker; this edit was not applied",
            "ticker",
        )

    try:
        require_analysis_ready_snapshot(snapshot)
    except DomainError as exc:
        return _error(
            exc.code,
            f"{exc.message}; this edit was not applied",
            *exc.affected,
        )

    expected_series = _expected_series_id(session)
    if expected_series is None:
        return _error(
            "SERIES_NOT_EDITABLE",
            "session config does not identify an editable ZigZag series; this edit was not applied",
            "config",
        )

    if "LOCAL_EXTREMA" in command.series_id:
        return _error(
            "SERIES_NOT_EDITABLE",
            "Local Extrema series is read-only under D03-T06-A R1-B; this edit was not applied",
            "series_id",
        )
    if command.series_id != expected_series:
        return _error(
            "SERIES_MISMATCH",
            "command.series_id does not match the editable ZigZag series; "
            "this edit was not applied",
            "series_id",
        )

    if command.operation is EditOperation.ADD:
        return _apply_add(session, command, snapshot, series_id=expected_series)
    if command.operation is EditOperation.PAIR_ADD:
        return _apply_pair_add(session, command, snapshot, series_id=expected_series)
    if command.operation is EditOperation.REMOVE:
        if command.pair_pivot_id is not None:
            return _apply_pair_remove(session, command, snapshot, series_id=expected_series)
        return _apply_remove(session, command, snapshot, series_id=expected_series)
    if command.operation is EditOperation.DEMOTE:
        return _apply_demote(session, command, snapshot, series_id=expected_series)
    return _apply_lock_unlock(session, command, snapshot, series_id=expected_series)


def _is_original_auto_key(
    session: Session,
    *,
    series_id: str,
    day: date,
    pivot_type: PivotType | None,
) -> bool:
    """Return True when ``(day, type)`` exists on the immutable auto set (R2)."""
    if pivot_type is None:
        return False
    return any(
        pivot.series_id == series_id and pivot.date == day and pivot.type is pivot_type
        for pivot in session.auto_pivots
    )


def _apply_add(
    session: Session,
    command: EditCommand,
    snapshot: MarketSnapshot,
    *,
    series_id: str,
) -> EditResult:
    if command.date is None or command.type is None:
        return _error("INVALID_STRUCTURE", "ADD requires date and type", "date", "type")

    if command.date not in {bar.date for bar in snapshot.bars}:
        return _error(
            "INVALID_DATE",
            "ADD date is not present in snapshot bars; this edit was not applied",
            "date",
        )

    current, current_conflict, current_blocked = _reconcile(
        session,
        snapshot,
        series_id=series_id,
        events=session.edit_events,
        tombstones=session.tombstones,
    )
    if current_conflict is not None:
        # SPEC §6.2: return exact blocked extrema keys for fill-permission UI.
        affected: tuple[str, ...] = (
            current_blocked
            if current_conflict == "TOMBSTONE_BLOCKS_FILL" and current_blocked
            else ("effective_pivots",)
        )
        return _conflict(
            current_conflict,
            f"current effective sequence is inconsistent ({current_conflict}); "
            "this edit was not applied",
            *affected,
        )

    opposite = next(
        (
            pivot
            for pivot in current
            if pivot.date == command.date and pivot.type is not command.type
        ),
        None,
    )
    if opposite is not None:
        restoring_auto = _is_original_auto_key(
            session,
            series_id=series_id,
            day=command.date,
            pivot_type=command.type,
        )
        if not restoring_auto and not is_ev_qualified(snapshot, command.date):
            return _conflict(
                "SAME_BAR_OPPOSITE_TYPE",
                "the same trading bar already has the opposite pivot type "
                f"({opposite.type.value}); exceptional-volatility qualification "
                "is required to create a new same-bar dual manually; this edit "
                "was not applied and the analysis is unchanged",
                "date",
                "type",
            )

    existing = next(
        (pivot for pivot in current if pivot.date == command.date and pivot.type is command.type),
        None,
    )
    if (
        existing is not None
        and existing.source is PivotSource.MANUAL
        and existing.status is PivotStatus.MANUAL
    ):
        return _no_op(
            "ALREADY_MANUAL",
            "same-day same-type MANUAL pivot already present; no changes made",
            "date",
            "type",
        )

    clear_key = make_tombstone_key(series_id, command.date, command.type)
    candidate_tombstones = tuple(key for key in session.tombstones if key != clear_key)
    # OR-R4-01: only exact blocked keys for this ADD may be newly permitted.
    _probe_eff, probe_conflict, probe_blocked = _reconcile(
        session,
        snapshot,
        series_id=series_id,
        events=(*session.edit_events, command),
        tombstones=candidate_tombstones,
        fill_eligibility=session.fill_eligibility,
    )
    needed = set(probe_blocked) if probe_conflict == "TOMBSTONE_BLOCKS_FILL" else set()
    requested = set(command.allow_fill_keys)
    if requested - needed:
        return _conflict(
            "INVALID_ALLOW_FILL_KEYS",
            "allow_fill_keys includes keys that are not required canonical extrema "
            "for this ADD; this edit was not applied and the analysis is unchanged",
            "allow_fill_keys",
        )
    # Merge one-shot allow_fill_keys into session eligibility for this candidate.
    candidate_eligibility = tuple(
        dict.fromkeys((*session.fill_eligibility, *command.allow_fill_keys))
    )
    candidate_events = (*session.edit_events, command)
    effective, conflict, blocked = _reconcile(
        session,
        snapshot,
        series_id=series_id,
        events=candidate_events,
        tombstones=candidate_tombstones,
        fill_eligibility=candidate_eligibility,
    )
    if conflict is not None:
        if conflict == "TOMBSTONE_BLOCKS_FILL":
            detail = _format_blocked_keys(snapshot, blocked)
            return _conflict(
                conflict,
                (
                    "ADD rejected (TOMBSTONE_BLOCKS_FILL); this edit was not applied and "
                    "the analysis is unchanged. Required canonical extremum(s) blocked by "
                    f"historical deletion intent: [{detail}]. Confirm fill permission for "
                    "these exact keys and retry ADD atomically; Base suppression of old "
                    "AUTO/MANUAL anchors is unchanged."
                ),
                *blocked,
            )
        return _conflict(
            conflict,
            _conflict_message(conflict, operation="ADD"),
            "effective_pivots",
        )

    promoted = existing is not None and existing.source is PivotSource.AUTO_FILL
    auto_upgraded = existing is not None and existing.source is PivotSource.AUTO
    summary = _delta_summary(current, effective)
    if promoted:
        message = f"ADD applied: AUTO_FILL promoted to direct MANUAL at the same key; {summary}"
    elif auto_upgraded:
        message = f"ADD applied: AUTO upgraded to MANUAL; {summary}"
    else:
        message = f"ADD applied with smart reconciliation; {summary}"

    present = _present_keys(series_id, effective)
    unlocked = _prune_keys(session.unlocked_keys, present)
    locked = _prune_keys(session.locked_keys, present)
    # New/promoted MANUAL defaults UNLOCKED: drop from locked_keys if present.
    manual_key = make_tombstone_key(series_id, command.date, command.type)
    locked = tuple(key for key in locked if key != manual_key)
    fill_elig = _prune_keys(candidate_eligibility, present | set(candidate_eligibility))
    # Keep eligibility for keys still tombstoned (may not appear as pivots).
    still_needed = tuple(
        key for key in candidate_eligibility if key in candidate_tombstones or key in present
    )
    fill_elig = tuple(dict.fromkeys(still_needed))

    return EditResult(
        status=EditResultStatus.SUCCESS,
        code="OK",
        message=message,
        affected=("effective_pivots", "edit_events", "revision", "fill_eligibility"),
        session=_candidate_session(
            session,
            events=candidate_events,
            tombstones=candidate_tombstones,
            effective=effective,
            unlocked_keys=unlocked,
            locked_keys=locked,
            fill_eligibility=fill_elig,
        ),
    )


def _apply_pair_add(
    session: Session,
    command: EditCommand,
    snapshot: MarketSnapshot,
    *,
    series_id: str,
) -> EditResult:
    """Explicit same-bar HIGH+LOW atomic ADD (SPEC §6.3 Pair ADD)."""
    if command.date is None:
        return _error("INVALID_STRUCTURE", "PAIR_ADD requires date", "date")
    if command.type is not None:
        return _error(
            "INVALID_STRUCTURE",
            "PAIR_ADD must not set type",
            "type",
        )

    if command.date not in {bar.date for bar in snapshot.bars}:
        return _error(
            "INVALID_DATE",
            "PAIR_ADD date is not present in snapshot bars; this edit was not applied",
            "date",
        )

    current, current_conflict, _blocked = _reconcile(
        session,
        snapshot,
        series_id=series_id,
        events=session.edit_events,
        tombstones=session.tombstones,
    )
    if current_conflict is not None:
        return _conflict(
            current_conflict,
            f"current effective sequence is inconsistent ({current_conflict}); "
            "this edit was not applied",
            "effective_pivots",
        )

    for pivot_type in (PivotType.HIGH, PivotType.LOW):
        existing = next(
            (pivot for pivot in current if pivot.date == command.date and pivot.type is pivot_type),
            None,
        )
        if (
            existing is not None
            and existing.source is PivotSource.MANUAL
            and existing.status is PivotStatus.MANUAL
        ):
            return _conflict(
                "SAME_BAR_OPPOSITE_TYPE",
                "PAIR_ADD requires two new direct MANUAL targets; "
                f"{pivot_type.value} is already MANUAL on this bar; "
                "this edit was not applied and the analysis is unchanged",
                "date",
            )

    if not is_ev_qualified(snapshot, command.date):
        return _conflict(
            "SAME_BAR_OPPOSITE_TYPE",
            "PAIR_ADD requires exceptional-volatility qualification on the target "
            "bar; this edit was not applied and the analysis is unchanged",
            "date",
        )

    clear_high = make_tombstone_key(series_id, command.date, PivotType.HIGH)
    clear_low = make_tombstone_key(series_id, command.date, PivotType.LOW)
    candidate_tombstones = tuple(
        key for key in session.tombstones if key not in {clear_high, clear_low}
    )
    _probe_eff, probe_conflict, probe_blocked = _reconcile(
        session,
        snapshot,
        series_id=series_id,
        events=(*session.edit_events, command),
        tombstones=candidate_tombstones,
        fill_eligibility=session.fill_eligibility,
    )
    needed = set(probe_blocked) if probe_conflict == "TOMBSTONE_BLOCKS_FILL" else set()
    requested = set(command.allow_fill_keys)
    if requested - needed:
        return _conflict(
            "INVALID_ALLOW_FILL_KEYS",
            "allow_fill_keys includes keys that are not required canonical extrema "
            "for this PAIR_ADD; this edit was not applied and the analysis is unchanged",
            "allow_fill_keys",
        )
    candidate_eligibility = tuple(
        dict.fromkeys((*session.fill_eligibility, *command.allow_fill_keys))
    )
    candidate_events = (*session.edit_events, command)
    effective, conflict, blocked = _reconcile(
        session,
        snapshot,
        series_id=series_id,
        events=candidate_events,
        tombstones=candidate_tombstones,
        fill_eligibility=candidate_eligibility,
    )
    if conflict is not None:
        if conflict == "TOMBSTONE_BLOCKS_FILL":
            detail = _format_blocked_keys(snapshot, blocked)
            return _conflict(
                conflict,
                (
                    "PAIR_ADD rejected (TOMBSTONE_BLOCKS_FILL); this edit was not applied "
                    "and the analysis is unchanged. Required canonical extremum(s) "
                    f"blocked: [{detail}]."
                ),
                *blocked,
            )
        return _conflict(
            conflict,
            _conflict_message(conflict, operation="PAIR_ADD"),
            "effective_pivots",
        )

    # Ensure both MANUAL pivots exist on the bar (no silent same-bar AUTO_FILL).
    pair_manual = [
        pivot
        for pivot in effective
        if pivot.date == command.date
        and pivot.source is PivotSource.MANUAL
        and pivot.status is PivotStatus.MANUAL
    ]
    types_present = {pivot.type for pivot in pair_manual}
    if types_present != {PivotType.HIGH, PivotType.LOW}:
        return _conflict(
            "SAME_BAR_OPPOSITE_TYPE",
            "PAIR_ADD did not produce both direct MANUAL HIGH and LOW on the "
            "target bar; this edit was not applied and the analysis is unchanged",
            "date",
        )
    if any(
        pivot.source is PivotSource.AUTO_FILL for pivot in effective if pivot.date == command.date
    ):
        return _conflict(
            "SAME_BAR_OPPOSITE_TYPE",
            "PAIR_ADD must not introduce same-bar AUTO_FILL; this edit was not "
            "applied and the analysis is unchanged",
            "date",
        )

    summary = _delta_summary(current, effective)
    present = _present_keys(series_id, effective)
    unlocked = _prune_keys(session.unlocked_keys, present)
    locked = _prune_keys(session.locked_keys, present)
    for pivot_type in (PivotType.HIGH, PivotType.LOW):
        manual_key = make_tombstone_key(series_id, command.date, pivot_type)
        locked = tuple(key for key in locked if key != manual_key)
    still_needed = tuple(
        key for key in candidate_eligibility if key in candidate_tombstones or key in present
    )
    fill_elig = tuple(dict.fromkeys(still_needed))

    return EditResult(
        status=EditResultStatus.SUCCESS,
        code="OK",
        message=f"PAIR_ADD applied with smart reconciliation; {summary}",
        affected=("effective_pivots", "edit_events", "revision", "fill_eligibility"),
        session=_candidate_session(
            session,
            events=candidate_events,
            tombstones=candidate_tombstones,
            effective=effective,
            unlocked_keys=unlocked,
            locked_keys=locked,
            fill_eligibility=fill_elig,
        ),
    )


def _apply_remove(
    session: Session,
    command: EditCommand,
    snapshot: MarketSnapshot,
    *,
    series_id: str,
) -> EditResult:
    if command.pivot_id is None:
        return _error("INVALID_STRUCTURE", "REMOVE requires pivot_id", "pivot_id")

    current, current_conflict, _blocked = _reconcile(
        session,
        snapshot,
        series_id=series_id,
        events=session.edit_events,
        tombstones=session.tombstones,
    )
    if current_conflict is not None:
        return _conflict(
            current_conflict,
            f"current effective sequence is inconsistent ({current_conflict}); "
            "this edit was not applied",
            "effective_pivots",
        )

    target = _find_effective_pivot(current, command.pivot_id)
    if target is None:
        return _error(
            "PIVOT_NOT_FOUND",
            "pivot_id is not present in current effective pivots; this edit was not applied",
            "pivot_id",
        )
    if target.series_id != series_id:
        return _error(
            "SERIES_MISMATCH",
            "pivot_id does not belong to the editable series; this edit was not applied",
            "pivot_id",
            "series_id",
        )

    if pivot_is_locked(session, target, series_id=series_id):
        return _conflict(
            "PIVOT_LOCKED",
            "此轉折已鎖定（Locked），請先解除鎖定再刪除。"
            " This REMOVE was not applied; the analysis is unchanged",
            "pivot_id",
            "lock",
        )

    key = _semantic_key(series_id, target)
    if key in session.tombstones:
        candidate_tombstones = session.tombstones
    else:
        candidate_tombstones = (*session.tombstones, key)
    # New REMOVE intent supersedes prior fill eligibility for this key.
    candidate_eligibility = tuple(item for item in session.fill_eligibility if item != key)
    candidate_events = (*session.edit_events, command)
    effective, conflict, blocked = _reconcile(
        session,
        snapshot,
        series_id=series_id,
        events=candidate_events,
        tombstones=candidate_tombstones,
        fill_eligibility=candidate_eligibility,
    )
    if conflict is not None:
        if conflict == "TOMBSTONE_BLOCKS_FILL" and key in blocked:
            return _conflict(
                "REMOVE_REQUIRES_SAME_PIVOT",
                "無法刪除此轉折。此點仍為區間真正極值，刪除後仍需於相同位置重新智慧補點"
                "（Auto Fill），因此本次操作未生效。"
                f" blocked=[{_format_blocked_keys(snapshot, blocked)}]",
                "effective_pivots",
                "pivot_id",
            )
        if conflict == "TOMBSTONE_BLOCKS_FILL":
            detail = _format_blocked_keys(snapshot, blocked)
            return _conflict(
                conflict,
                (
                    "REMOVE rejected (TOMBSTONE_BLOCKS_FILL); this edit was not applied and "
                    "the analysis is unchanged. Required canonical extremum(s) blocked by "
                    f"another historical deletion intent: [{detail}]. "
                    "The engine does not choose a secondary extremum."
                ),
                "effective_pivots",
            )
        return _conflict(
            conflict,
            _conflict_message(conflict, operation="REMOVE"),
            "effective_pivots",
        )

    summary = _delta_summary(current, effective)
    present = _present_keys(series_id, effective)
    unlocked = _prune_keys(session.unlocked_keys, present)
    locked = _prune_keys(session.locked_keys, present)
    fill_elig = tuple(
        item for item in candidate_eligibility if item in candidate_tombstones or item in present
    )
    return EditResult(
        status=EditResultStatus.SUCCESS,
        code="OK",
        message=f"REMOVE applied with smart reconciliation; {summary}",
        affected=("effective_pivots", "edit_events", "tombstones", "revision"),
        session=_candidate_session(
            session,
            events=candidate_events,
            tombstones=candidate_tombstones,
            effective=effective,
            unlocked_keys=unlocked,
            locked_keys=locked,
            fill_eligibility=fill_elig,
        ),
    )


def _apply_lock_unlock(
    session: Session,
    command: EditCommand,
    snapshot: MarketSnapshot,
    *,
    series_id: str,
) -> EditResult:
    if command.pivot_id is None:
        return _error("INVALID_STRUCTURE", "LOCK/UNLOCK requires pivot_id", "pivot_id")

    current, current_conflict, _blocked = _reconcile(
        session,
        snapshot,
        series_id=series_id,
        events=session.edit_events,
        tombstones=session.tombstones,
    )
    if current_conflict is not None:
        return _conflict(
            current_conflict,
            f"current effective sequence is inconsistent ({current_conflict}); "
            "this edit was not applied",
            "effective_pivots",
        )

    target = _find_effective_pivot(current, command.pivot_id)
    if target is None:
        return _error(
            "PIVOT_NOT_FOUND",
            "pivot_id is not present in current effective pivots; this edit was not applied",
            "pivot_id",
        )

    key = _semantic_key(series_id, target)
    unlocked = list(session.unlocked_keys)
    locked = list(session.locked_keys)
    if command.operation is EditOperation.UNLOCK:
        if key in locked:
            locked = [item for item in locked if item != key]
        if key not in unlocked:
            unlocked.append(key)
        # MANUAL default is unlocked — storing in unlocked_keys is still fine for replay.
        message = (
            f"UNLOCK applied for {target.type.value}@{target.date.isoformat()} "
            f"price={target.price:g}; source unchanged ({target.source.value})"
        )
    else:
        if key in unlocked:
            unlocked = [item for item in unlocked if item != key]
        if key not in locked:
            locked.append(key)
        message = (
            f"LOCK applied for {target.type.value}@{target.date.isoformat()} "
            f"price={target.price:g}; source unchanged ({target.source.value})"
        )

    present = _present_keys(series_id, current)
    unlocked_t = _prune_keys(tuple(unlocked), present)
    locked_t = _prune_keys(tuple(locked), present)
    events = (*session.edit_events, command)
    return EditResult(
        status=EditResultStatus.SUCCESS,
        code="OK",
        message=message,
        affected=("unlocked_keys", "locked_keys", "edit_events", "revision"),
        session=_candidate_session(
            session,
            events=events,
            tombstones=session.tombstones,
            effective=current,
            unlocked_keys=unlocked_t,
            locked_keys=locked_t,
            fill_eligibility=session.fill_eligibility,
        ),
    )


def _was_promotion(
    session: Session,
    snapshot: MarketSnapshot,
    *,
    series_id: str,
    day: date,
    pivot_type: PivotType,
) -> bool:
    """True when last ADD for key upgraded an existing AUTO/AUTO_FILL at that key."""
    add_indexes = [
        index
        for index, event in enumerate(session.edit_events)
        if event.operation is EditOperation.ADD
        and event.series_id == series_id
        and event.date == day
        and event.type is pivot_type
    ]
    if not add_indexes:
        return False
    prefix = session.edit_events[: add_indexes[-1]]
    prior, conflict, _blocked = _reconcile(
        session,
        snapshot,
        series_id=series_id,
        events=prefix,
        tombstones=session.tombstones,
        fill_eligibility=session.fill_eligibility,
    )
    if conflict is not None:
        return False
    for pivot in prior:
        if pivot.date == day and pivot.type is pivot_type:
            return pivot.source in {PivotSource.AUTO, PivotSource.AUTO_FILL}
    return False


def _apply_demote(
    session: Session,
    command: EditCommand,
    snapshot: MarketSnapshot,
    *,
    series_id: str,
) -> EditResult:
    if command.pivot_id is None or command.date is None or command.type is None:
        return _error(
            "INVALID_STRUCTURE",
            "DEMOTE requires pivot_id, date, and type",
            "pivot_id",
            "date",
            "type",
        )

    current, current_conflict, _blocked = _reconcile(
        session,
        snapshot,
        series_id=series_id,
        events=session.edit_events,
        tombstones=session.tombstones,
    )
    if current_conflict is not None:
        return _conflict(
            current_conflict,
            f"current effective sequence is inconsistent ({current_conflict}); "
            "this edit was not applied",
            "effective_pivots",
        )

    target = _find_effective_pivot(current, command.pivot_id)
    if target is None:
        return _error(
            "PIVOT_NOT_FOUND",
            "pivot_id is not present in current effective pivots; this edit was not applied",
            "pivot_id",
        )
    if target.source is not PivotSource.MANUAL:
        return _conflict(
            "NOT_PROMOTION_TARGET",
            "DEMOTE requires a direct MANUAL pivot created by promotion; this edit was not applied",
            "pivot_id",
        )
    if pivot_is_locked(session, target, series_id=series_id):
        return _conflict(
            "PIVOT_LOCKED",
            "此轉折已鎖定（Locked），請先解除鎖定再解除人工錨點。"
            " This DEMOTE was not applied; the analysis is unchanged",
            "pivot_id",
            "lock",
        )
    if not _was_promotion(
        session,
        snapshot,
        series_id=series_id,
        day=target.date,
        pivot_type=target.type,
    ):
        return _conflict(
            "NOT_PROMOTION_TARGET",
            "DEMOTE is limited to MANUAL pivots with verifiable promotion history; "
            "direct ADD manuals are not demotable. This edit was not applied",
            "pivot_id",
        )

    demote_cmd = EditCommand(
        command_id=command.command_id,
        expected_revision=command.expected_revision,
        series_id=command.series_id,
        operation=EditOperation.DEMOTE,
        date=target.date,
        pivot_id=target.pivot_id,
        type=target.type,
        timestamp=command.timestamp,
    )
    candidate_events = (*session.edit_events, demote_cmd)
    effective, conflict, blocked = _reconcile(
        session,
        snapshot,
        series_id=series_id,
        events=candidate_events,
        tombstones=session.tombstones,
        fill_eligibility=session.fill_eligibility,
    )
    if conflict is not None:
        if conflict == "TOMBSTONE_BLOCKS_FILL":
            detail = _format_blocked_keys(snapshot, blocked)
            return _conflict(
                conflict,
                (
                    "DEMOTE rejected (TOMBSTONE_BLOCKS_FILL); this edit was not applied and "
                    f"the analysis is unchanged. Required fill blocked: [{detail}]."
                ),
                "effective_pivots",
            )
        return _conflict(
            conflict,
            _conflict_message(conflict, operation="DEMOTE"),
            "effective_pivots",
        )

    summary = _delta_summary(current, effective)
    present = _present_keys(series_id, effective)
    unlocked = _prune_keys(session.unlocked_keys, present)
    locked = _prune_keys(session.locked_keys, present)
    return EditResult(
        status=EditResultStatus.SUCCESS,
        code="OK",
        message=f"DEMOTE applied; manual anchor released with re-derivation; {summary}",
        affected=("effective_pivots", "edit_events", "revision"),
        session=_candidate_session(
            session,
            events=candidate_events,
            tombstones=session.tombstones,
            effective=effective,
            unlocked_keys=unlocked,
            locked_keys=locked,
            fill_eligibility=session.fill_eligibility,
        ),
    )


def _pair_members_valid(
    current: tuple[Pivot, ...],
    left: Pivot,
    right: Pivot,
) -> str | None:
    try:
        i_left = current.index(left)
        i_right = current.index(right)
    except ValueError:
        return "PAIR_REMOVE_INVALID"
    if abs(i_left - i_right) != 1:
        return "PAIR_REMOVE_INVALID"
    if left.source is not PivotSource.MANUAL or right.source is not PivotSource.MANUAL:
        return "PAIR_NOT_MANUAL"
    if left.type is right.type:
        return "PAIR_REMOVE_INVALID"
    return None


def _apply_pair_remove(
    session: Session,
    command: EditCommand,
    snapshot: MarketSnapshot,
    *,
    series_id: str,
) -> EditResult:
    if command.pivot_id is None or command.pair_pivot_id is None:
        return _error(
            "INVALID_STRUCTURE",
            "Pair REMOVE requires pivot_id and pair_pivot_id",
            "pivot_id",
            "pair_pivot_id",
        )

    current, current_conflict, _blocked = _reconcile(
        session,
        snapshot,
        series_id=series_id,
        events=session.edit_events,
        tombstones=session.tombstones,
    )
    if current_conflict is not None:
        return _conflict(
            current_conflict,
            f"current effective sequence is inconsistent ({current_conflict}); "
            "this edit was not applied",
            "effective_pivots",
        )

    first = _find_effective_pivot(current, command.pivot_id)
    second = _find_effective_pivot(current, command.pair_pivot_id)
    if first is None or second is None:
        return _error(
            "PIVOT_NOT_FOUND",
            "pair REMOVE pivot_id(s) not present in current effective pivots; "
            "this edit was not applied",
            "pivot_id",
            "pair_pivot_id",
        )

    invalid = _pair_members_valid(current, first, second)
    if invalid is not None:
        return _conflict(
            invalid,
            "Adjacent Manual Pair REMOVE requires two Effective-adjacent MANUAL "
            "pivots of opposite type; this edit was not applied",
            "pivot_id",
            "pair_pivot_id",
        )

    if pivot_is_locked(session, first, series_id=series_id) or pivot_is_locked(
        session, second, series_id=series_id
    ):
        return _conflict(
            "PIVOT_LOCKED",
            "相鄰人工轉折仍有鎖定（Locked），請先解除鎖定再一併刪除。"
            " This pair REMOVE was not applied; the analysis is unchanged",
            "pivot_id",
            "pair_pivot_id",
            "lock",
        )

    # R5-09 §7.6: Pair REMOVE only when primary single REMOVE hits same-pivot fill conflict.
    probe_single = EditCommand(
        command_id=f"pair-gate-{command.command_id}",
        expected_revision=session.revision,
        series_id=series_id,
        operation=EditOperation.REMOVE,
        date=None,
        pivot_id=first.pivot_id,
        type=None,
        timestamp=datetime.now(tz=UTC),
    )
    single_result = _apply_remove(session, probe_single, snapshot, series_id=series_id)
    if single_result.code != "REMOVE_REQUIRES_SAME_PIVOT":
        return _conflict(
            "PAIR_REMOVE_NOT_APPLICABLE",
            "Adjacent Manual Pair REMOVE is only applicable when single REMOVE of the "
            "primary pivot fails with REMOVE_REQUIRES_SAME_PIVOT; this edit was not applied",
            "pivot_id",
            "pair_pivot_id",
        )

    keys = {_semantic_key(series_id, first), _semantic_key(series_id, second)}
    candidate_tombstones = tuple(dict.fromkeys((*session.tombstones, *sorted(keys))))
    candidate_eligibility = tuple(item for item in session.fill_eligibility if item not in keys)
    candidate_events = (*session.edit_events, command)
    effective, conflict, blocked = _reconcile(
        session,
        snapshot,
        series_id=series_id,
        events=candidate_events,
        tombstones=candidate_tombstones,
        fill_eligibility=candidate_eligibility,
    )
    if conflict is not None:
        if conflict == "TOMBSTONE_BLOCKS_FILL" and keys.intersection(blocked):
            return _conflict(
                "REMOVE_REQUIRES_SAME_PIVOT",
                "無法一併刪除這兩個轉折。刪除後仍需於相同位置重新智慧補點，"
                "因此本次操作未生效。"
                f" blocked=[{_format_blocked_keys(snapshot, blocked)}]",
                "effective_pivots",
                "pivot_id",
                "pair_pivot_id",
            )
        if conflict == "TOMBSTONE_BLOCKS_FILL":
            detail = _format_blocked_keys(snapshot, blocked)
            return _conflict(
                conflict,
                (
                    "Pair REMOVE rejected (TOMBSTONE_BLOCKS_FILL); this edit was not applied. "
                    f"Blocked: [{detail}]."
                ),
                "effective_pivots",
            )
        return _conflict(
            conflict,
            _conflict_message(conflict, operation="REMOVE"),
            "effective_pivots",
        )

    # Direct delete targets must not reappear under any source.
    remaining_keys = {_semantic_key(series_id, pivot) for pivot in effective}
    if keys.intersection(remaining_keys):
        return _conflict(
            "REMOVE_REQUIRES_SAME_PIVOT",
            "無法一併刪除這兩個轉折。重新派生後仍出現被刪除目標，因此本次操作未生效。",
            "effective_pivots",
            "pivot_id",
            "pair_pivot_id",
        )

    summary = _delta_summary(current, effective)
    present = _present_keys(series_id, effective)
    unlocked = _prune_keys(session.unlocked_keys, present)
    locked = _prune_keys(session.locked_keys, present)
    fill_elig = tuple(
        item for item in candidate_eligibility if item in candidate_tombstones or item in present
    )
    return EditResult(
        status=EditResultStatus.SUCCESS,
        code="OK",
        message=(f"Adjacent Manual Pair REMOVE applied as one atomic operation; {summary}"),
        affected=("effective_pivots", "edit_events", "tombstones", "revision"),
        session=_candidate_session(
            session,
            events=candidate_events,
            tombstones=candidate_tombstones,
            effective=effective,
            unlocked_keys=unlocked,
            locked_keys=locked,
            fill_eligibility=fill_elig,
        ),
    )


def _try_pair_preview(
    session: Session,
    snapshot: MarketSnapshot,
    *,
    series_id: str,
    primary: Pivot,
    neighbor: Pivot,
    kind: str,
) -> RemoveAlternative | None:
    probe = EditCommand(
        command_id=f"preview-pair-{kind}-{primary.pivot_id}",
        expected_revision=session.revision,
        series_id=series_id,
        operation=EditOperation.REMOVE,
        date=None,
        pivot_id=primary.pivot_id,
        type=None,
        timestamp=datetime.now(tz=UTC),
        pair_pivot_id=neighbor.pivot_id,
    )
    result = _apply_pair_remove(session, probe, snapshot, series_id=series_id)
    if result.status is not EditResultStatus.SUCCESS:
        return None
    left, right = sorted((primary, neighbor), key=lambda item: item.bar_idx)
    return RemoveAlternative(
        kind=kind,
        pivot_ids=(left.pivot_id, right.pivot_id),
        label="與相鄰人工轉折一併刪除",
        dates=(left.date.isoformat(), right.date.isoformat()),
        types=(left.type.value, right.type.value),
        prices=(left.price, right.price),
        sources=(left.source.value, right.source.value),
    )


def preview_remove_alternatives(
    session: Session,
    snapshot: MarketSnapshot,
    pivot_id: str,
) -> tuple[RemoveAlternative, ...]:
    """Return engine-validated alternatives when single REMOVE is blocked.

    GUI must not invent demote/pair options; only display returned alternatives.
    """
    series_id = _expected_series_id(session)
    if series_id is None:
        return ()
    current, conflict, _blocked = _reconcile(
        session,
        snapshot,
        series_id=series_id,
        events=session.edit_events,
        tombstones=session.tombstones,
    )
    if conflict is not None:
        return ()
    target = _find_effective_pivot(current, pivot_id)
    if target is None:
        return ()

    alternatives: list[RemoveAlternative] = []
    if (
        target.source is PivotSource.MANUAL
        and not pivot_is_locked(session, target, series_id=series_id)
        and _was_promotion(
            session,
            snapshot,
            series_id=series_id,
            day=target.date,
            pivot_type=target.type,
        )
    ):
        probe = EditCommand(
            command_id=f"preview-demote-{pivot_id}",
            expected_revision=session.revision,
            series_id=series_id,
            operation=EditOperation.DEMOTE,
            date=target.date,
            pivot_id=target.pivot_id,
            type=target.type,
            timestamp=datetime.now(tz=UTC),
        )
        demote_result = _apply_demote(session, probe, snapshot, series_id=series_id)
        if demote_result.status is EditResultStatus.SUCCESS:
            alternatives.append(
                RemoveAlternative(
                    kind="DEMOTE",
                    pivot_ids=(target.pivot_id,),
                    label="解除人工錨點",
                    dates=(target.date.isoformat(),),
                    types=(target.type.value,),
                    prices=(target.price,),
                    sources=(target.source.value,),
                )
            )

    index = next((i for i, pivot in enumerate(current) if pivot.pivot_id == pivot_id), None)
    if index is not None:
        if index > 0:
            alt = _try_pair_preview(
                session,
                snapshot,
                series_id=series_id,
                primary=target,
                neighbor=current[index - 1],
                kind="PAIR_LEFT",
            )
            if alt is not None:
                alternatives.append(alt)
        if index < len(current) - 1:
            alt = _try_pair_preview(
                session,
                snapshot,
                series_id=series_id,
                primary=target,
                neighbor=current[index + 1],
                kind="PAIR_RIGHT",
            )
            if alt is not None:
                alternatives.append(alt)
    return tuple(alternatives)


def _conflict_message(code: str, *, operation: str) -> str:
    """Human-readable conflict text; does not advertise unimplemented features."""
    base = (
        f"{operation} rejected ({code}); this edit was not applied and the analysis is unchanged. "
    )
    if code == "TOMBSTONE_BLOCKS_FILL":
        return (
            base + "The canonical extremum between same-type anchors is suppressed by "
            "an active tombstone in this session; the engine does not choose a "
            "secondary extremum. Confirm fill permission for the blocked key(s) on ADD, "
            "or revise the deletion intent."
        )
    if code == "SAME_BAR_OPPOSITE_TYPE":
        return (
            base + "Same-bar HIGH and LOW are illegal for this operation "
            "(missing EV qualification, illegal structure order, or no prior "
            "anchor for a manual dual)."
        )
    if code == "PRICE_DIRECTION_CONFLICT":
        return base + "Adjacent opposite pivots violate strict price direction."
    if code == "ZERO_AMPLITUDE":
        return base + "Adjacent opposite pivots have zero price amplitude."
    if code == "ALTERNATION_CONFLICT":
        return (
            base + "The sequence cannot form a legal alternating swing "
            "(for example no strict middle bar between same-type anchors)."
        )
    if code == "ORDER_CONFLICT":
        return base + "Pivot bar order is illegal."
    return base + "Smart reconciliation could not produce a legal swing sequence."
