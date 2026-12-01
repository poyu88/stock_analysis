"""Apply pivot edit commands (T06-A / D03-T06-A)."""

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
    derive_effective_pivots,
    make_tombstone_key,
    validate_swing_sequence,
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


def _replay(
    session: Session,
    snapshot: MarketSnapshot,
    *,
    series_id: str,
    events: tuple[EditCommand, ...],
    tombstones: tuple[str, ...],
) -> tuple[Pivot, ...]:
    return derive_effective_pivots(
        session.auto_pivots,
        events,
        tombstones,
        snapshot,
        series_id=series_id,
        threshold=session.config.threshold,
        algorithm_version=session.config.algorithm_version,
    )


def apply_edit(session: Session, command: EditCommand, snapshot: MarketSnapshot) -> EditResult:
    """Validate and produce an immutable edit *candidate* (T06-A).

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
            "command.expected_revision does not match session.revision",
            "expected_revision",
            "revision",
        )

    if any(event.command_id == command.command_id for event in session.edit_events):
        return _no_op(
            "DUPLICATE_COMMAND",
            "command_id already applied successfully in this session",
            "command_id",
        )

    if command.operation not in {EditOperation.ADD, EditOperation.REMOVE}:
        return _error(
            "UNSUPPORTED_OPERATION",
            f"operation {command.operation.value} is not supported in T06-A",
            "operation",
        )

    if snapshot.snapshot_id != session.snapshot_id:
        return _error(
            "SNAPSHOT_MISMATCH",
            "snapshot.snapshot_id does not match session.snapshot_id",
            "snapshot_id",
        )

    if snapshot.ticker != session.active_query.ticker:
        return _error(
            "TICKER_MISMATCH",
            "snapshot.ticker does not match session.active_query.ticker",
            "ticker",
        )

    try:
        require_analysis_ready_snapshot(snapshot)
    except DomainError as exc:
        return _error(exc.code, exc.message, *exc.affected)

    expected_series = _expected_series_id(session)
    if expected_series is None:
        return _error(
            "SERIES_NOT_EDITABLE",
            "session config does not identify an editable ZigZag series",
            "config",
        )

    if "LOCAL_EXTREMA" in command.series_id:
        return _error(
            "SERIES_NOT_EDITABLE",
            "Local Extrema series is read-only under D03-T06-A R1-B",
            "series_id",
        )
    if command.series_id != expected_series:
        return _error(
            "SERIES_MISMATCH",
            "command.series_id does not match the editable ZigZag series",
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
        return _error("INVALID_DATE", "ADD date is not present in snapshot bars", "date")

    current = _replay(
        session,
        snapshot,
        series_id=series_id,
        events=session.edit_events,
        tombstones=session.tombstones,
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
            "same-day same-type MANUAL pivot already present",
            "date",
            "type",
        )

    clear_key = make_tombstone_key(series_id, command.date, command.type)
    candidate_tombstones = tuple(key for key in session.tombstones if key != clear_key)
    candidate_events = (*session.edit_events, command)
    effective = _replay(
        session,
        snapshot,
        series_id=series_id,
        events=candidate_events,
        tombstones=candidate_tombstones,
    )
    conflict = validate_swing_sequence(effective)
    if conflict is not None:
        return _conflict(conflict, f"ADD rejected: {conflict}", "effective_pivots")

    return EditResult(
        status=EditResultStatus.SUCCESS,
        code="OK",
        message="ADD applied",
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

    current = _replay(
        session,
        snapshot,
        series_id=series_id,
        events=session.edit_events,
        tombstones=session.tombstones,
    )
    target = _find_effective_pivot(current, command.pivot_id)
    if target is None:
        return _error(
            "PIVOT_NOT_FOUND",
            "pivot_id is not present in current effective pivots",
            "pivot_id",
        )
    if target.series_id != series_id:
        return _error(
            "SERIES_MISMATCH",
            "pivot_id does not belong to the editable series",
            "pivot_id",
            "series_id",
        )

    key = make_tombstone_key(series_id, target.date, target.type)
    if key in session.tombstones:
        candidate_tombstones = session.tombstones
    else:
        candidate_tombstones = (*session.tombstones, key)
    candidate_events = (*session.edit_events, command)
    effective = _replay(
        session,
        snapshot,
        series_id=series_id,
        events=candidate_events,
        tombstones=candidate_tombstones,
    )
    conflict = validate_swing_sequence(effective)
    if conflict is not None:
        return _conflict(conflict, f"REMOVE rejected: {conflict}", "effective_pivots")

    return EditResult(
        status=EditResultStatus.SUCCESS,
        code="OK",
        message="REMOVE applied",
        affected=("effective_pivots", "edit_events", "tombstones", "revision"),
        session=_candidate_session(
            session,
            events=candidate_events,
            tombstones=candidate_tombstones,
            effective=effective,
        ),
    )
