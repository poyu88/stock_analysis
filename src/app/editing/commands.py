"""Apply pivot edit commands (T06-B / D03-T06-B)."""

from __future__ import annotations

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
    Session,
)
from app.editing.reconcile import (
    make_tombstone_key,
    reconcile_effective_pivots,
)
from app.market.session import require_analysis_ready_snapshot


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


def _candidate_session(
    session: Session,
    *,
    events: tuple[EditCommand, ...],
    tombstones: tuple[str, ...],
    effective: tuple[Pivot, ...],
) -> Session:
    return Session(
        active_query=session.active_query,
        snapshot_id=session.snapshot_id,
        config=session.config,
        auto_pivots=session.auto_pivots,
        edit_events=events,
        tombstones=tombstones,
        effective_pivots=effective,
        history=session.history,
        revision=session.revision + 1,
        trade_batch_id=session.trade_batch_id,
    )


def _reconcile(
    session: Session,
    snapshot: MarketSnapshot,
    *,
    series_id: str,
    events: tuple[EditCommand, ...],
    tombstones: tuple[str, ...],
) -> tuple[tuple[Pivot, ...], str | None]:
    return reconcile_effective_pivots(
        session.auto_pivots,
        events,
        tombstones,
        snapshot,
        series_id=series_id,
        threshold=session.config.threshold,
        algorithm_version=session.config.algorithm_version,
    )


def _delta_summary(
    before: tuple[Pivot, ...],
    after: tuple[Pivot, ...],
) -> str:
    """Build a human-readable delta for SUCCESS messages.

    ``added`` / ``removed`` count pivot_id membership changes between the
    pre-edit and post-edit effective sets. ``total_auto_fill_count`` is the
    absolute number of ``AUTO_FILL`` pivots **after** the edit (not the number
    newly created by this operation). Identity-only changes (for example
    AUTO_FILL → MANUAL at the same ``pivot_id``) may report added=0 and
    removed=0 while the message still records a successful promotion.
    """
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


def apply_edit(session: Session, command: EditCommand, snapshot: MarketSnapshot) -> EditResult:
    """Validate and produce an immutable edit *candidate* (T06-B).

    This function checks ``expected_revision`` and returns a candidate
    ``Session`` on ``SUCCESS`` only. It does **not** perform formal session
    commit, history push, or undo bookkeeping — those remain T07.
    ``NO_OP`` / ``CONFLICT`` / ``ERROR`` never append a successful event or
    advance revision.

    Args:
        session: Current in-memory session (auto pivots immutable).
        command: Edit intent with expected_revision and series_id.
        snapshot: Analysis-ready market snapshot matching the session.

    Returns:
        EditResult with SUCCESS candidate session, or NO_OP/CONFLICT/ERROR
        without a session candidate.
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

    if command.operation not in {EditOperation.ADD, EditOperation.REMOVE}:
        return _error(
            "UNSUPPORTED_OPERATION",
            f"operation {command.operation.value} is not supported in T06-B; "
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
    return _apply_remove(session, command, snapshot, series_id=expected_series)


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

    current, current_conflict = _reconcile(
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

    opposite = next(
        (
            pivot
            for pivot in current
            if pivot.date == command.date and pivot.type is not command.type
        ),
        None,
    )
    if opposite is not None:
        return _conflict(
            "SAME_BAR_OPPOSITE_TYPE",
            "the same trading bar already has the opposite pivot type "
            f"({opposite.type.value}); same-bar HIGH and LOW together are not "
            "supported; this edit was not applied and the analysis is unchanged",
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
    candidate_events = (*session.edit_events, command)
    effective, conflict = _reconcile(
        session,
        snapshot,
        series_id=series_id,
        events=candidate_events,
        tombstones=candidate_tombstones,
    )
    if conflict is not None:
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

    return EditResult(
        status=EditResultStatus.SUCCESS,
        code="OK",
        message=message,
        affected=("effective_pivots", "edit_events", "revision"),
        session=_candidate_session(
            session,
            events=candidate_events,
            tombstones=candidate_tombstones,
            effective=effective,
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

    current, current_conflict = _reconcile(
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

    if target.source is PivotSource.AUTO_FILL:
        return _conflict(
            "DERIVED_PIVOT_NOT_REMOVABLE",
            "this pivot is an AUTO_FILL derived to keep an alternating swing; "
            "it is not an independent manual intent. Prefer ADD at the desired "
            "turning point so reconciliation can rebuild fills. "
            "This REMOVE was not applied; the analysis is unchanged",
            "pivot_id",
            "source",
        )

    key = make_tombstone_key(series_id, target.date, target.type)
    if key in session.tombstones:
        candidate_tombstones = session.tombstones
    else:
        candidate_tombstones = (*session.tombstones, key)
    candidate_events = (*session.edit_events, command)
    effective, conflict = _reconcile(
        session,
        snapshot,
        series_id=series_id,
        events=candidate_events,
        tombstones=candidate_tombstones,
    )
    if conflict is not None:
        return _conflict(
            conflict,
            _conflict_message(conflict, operation="REMOVE"),
            "effective_pivots",
        )

    summary = _delta_summary(current, effective)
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
        ),
    )


def _conflict_message(code: str, *, operation: str) -> str:
    """Human-readable conflict text; does not advertise unimplemented features."""
    base = (
        f"{operation} rejected ({code}); this edit was not applied and the analysis is unchanged. "
    )
    if code == "TOMBSTONE_BLOCKS_FILL":
        return (
            base + "The canonical extremum between same-type anchors is suppressed by "
            "an active tombstone in this session; the engine does not choose a "
            "secondary extremum. Clear or revise the deletion intent, or ADD a "
            "preferred turning point."
        )
    if code == "SAME_BAR_OPPOSITE_TYPE":
        return (
            base + "Same-bar HIGH and LOW together are not supported in the current "
            "editing contract."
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
