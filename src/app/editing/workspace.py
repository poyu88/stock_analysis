"""Session commit workspace and undo stack (T07 / D03-T07 / SPEC §6.4).

Undo history is held **outside** ``Session``. Snapshots never nest stacks.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime

from app.analytics.extrema import detect_local_extrema
from app.analytics.zigzag import detect_zigzag
from app.domain.errors import DomainError
from app.domain.models import (
    AnalysisConfig,
    AnalysisMethod,
    EditCommand,
    EditOperation,
    EditResult,
    EditResultStatus,
    MarketQuery,
    MarketSnapshot,
    Pivot,
    PivotSource,
    Session,
)
from app.editing.commands import apply_edit

_UNDO_STACK_MAX = 30


@dataclass(frozen=True)
class GuiSessionState:
    """Minimal GUI-facing session hints (SPEC §6.4.1)."""

    session_id: str
    revision: int
    undo_depth: int
    can_undo: bool
    has_user_edits: bool


@dataclass(frozen=True)
class SessionWorkspace:
    """Committed analysis plus external undo stack (max 30)."""

    committed: Session
    undo_stack: tuple[Session, ...] = ()

    def __post_init__(self) -> None:
        """Reject nested history and oversize stacks."""
        if len(self.undo_stack) > _UNDO_STACK_MAX:
            raise DomainError(
                code="INVALID_STRUCTURE",
                message=f"undo_stack length must be <= {_UNDO_STACK_MAX}",
                affected=("undo_stack",),
                retryable=False,
            )
        for index, snap in enumerate(self.undo_stack):
            if snap.history:
                raise DomainError(
                    code="INVALID_STRUCTURE",
                    message="undo snapshots must have empty history (no nested stack)",
                    affected=("undo_stack", f"undo_stack[{index}].history"),
                    retryable=False,
                )


def has_user_edits(session: Session) -> bool:
    """Return whether the session carries user edit / override state."""
    if session.edit_events or session.tombstones:
        return True
    if session.unlocked_keys or session.locked_keys or session.fill_eligibility:
        return True
    return any(pivot.source is not PivotSource.AUTO for pivot in session.effective_pivots)


def gui_session_state(workspace: SessionWorkspace) -> GuiSessionState:
    """Derive GUI minimal state from workspace."""
    depth = len(workspace.undo_stack)
    return GuiSessionState(
        session_id=workspace.committed.session_id,
        revision=workspace.committed.revision,
        undo_depth=depth,
        can_undo=depth > 0,
        has_user_edits=has_user_edits(workspace.committed),
    )


def open_analysis_session(
    *,
    session_id: str,
    query: MarketQuery,
    snapshot: MarketSnapshot,
    config: AnalysisConfig,
    auto_pivots: tuple[Pivot, ...],
    revision: int = 1,
) -> SessionWorkspace:
    """Create a new session workspace (empty edits, empty undo stack)."""
    session = Session(
        session_id=session_id,
        active_query=query,
        snapshot_id=snapshot.snapshot_id,
        config=config,
        auto_pivots=auto_pivots,
        edit_events=(),
        tombstones=(),
        effective_pivots=auto_pivots,
        history=(),
        revision=revision,
        trade_batch_id=None,
        unlocked_keys=(),
        locked_keys=(),
        fill_eligibility=(),
    )
    return SessionWorkspace(committed=session, undo_stack=())


def _error(code: str, message: str, *affected: str) -> EditResult:
    return EditResult(
        status=EditResultStatus.ERROR,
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


def _ok(message: str, session: Session, *affected: str) -> EditResult:
    return EditResult(
        status=EditResultStatus.SUCCESS,
        code="OK",
        message=message,
        affected=affected or ("session",),
        session=session,
    )


def _stack_snapshot(session: Session) -> Session:
    """Copy committed analysis for the undo stack (history always empty)."""
    return Session(
        session_id=session.session_id,
        active_query=session.active_query,
        snapshot_id=session.snapshot_id,
        config=session.config,
        auto_pivots=session.auto_pivots,
        edit_events=session.edit_events,
        tombstones=session.tombstones,
        effective_pivots=session.effective_pivots,
        history=(),
        revision=session.revision,
        trade_batch_id=session.trade_batch_id,
        unlocked_keys=session.unlocked_keys,
        locked_keys=session.locked_keys,
        fill_eligibility=session.fill_eligibility,
    )


def _analysis_fingerprint(session: Session) -> tuple[object, ...]:
    return (
        session.active_query,
        session.snapshot_id,
        session.config,
        session.auto_pivots,
        session.edit_events,
        session.tombstones,
        session.effective_pivots,
        session.unlocked_keys,
        session.locked_keys,
        session.fill_eligibility,
        session.trade_batch_id,
    )


def _has_substantive_change(before: Session, after: Session) -> bool:
    return _analysis_fingerprint(before) != _analysis_fingerprint(after)


def _push_commit(
    workspace: SessionWorkspace,
    candidate: Session,
) -> SessionWorkspace:
    snap = _stack_snapshot(workspace.committed)
    stack = (*workspace.undo_stack, snap)
    if len(stack) > _UNDO_STACK_MAX:
        stack = stack[-_UNDO_STACK_MAX:]
    committed = Session(
        session_id=candidate.session_id,
        active_query=candidate.active_query,
        snapshot_id=candidate.snapshot_id,
        config=candidate.config,
        auto_pivots=candidate.auto_pivots,
        edit_events=candidate.edit_events,
        tombstones=candidate.tombstones,
        effective_pivots=candidate.effective_pivots,
        history=(),
        revision=candidate.revision,
        trade_batch_id=candidate.trade_batch_id,
        unlocked_keys=candidate.unlocked_keys,
        locked_keys=candidate.locked_keys,
        fill_eligibility=candidate.fill_eligibility,
    )
    return SessionWorkspace(committed=committed, undo_stack=stack)


def commit_edit(
    workspace: SessionWorkspace,
    result: EditResult,
    *,
    expected_session_id: str,
) -> tuple[SessionWorkspace, EditResult]:
    """Commit a SUCCESS candidate into the workspace undo stack."""
    if expected_session_id != workspace.committed.session_id:
        return workspace, _error(
            "SESSION_MISMATCH",
            "expected_session_id does not match committed session_id; this commit was not applied",
            "session_id",
        )
    if result.status is not EditResultStatus.SUCCESS or result.session is None:
        return workspace, _error(
            "CANDIDATE_NOT_SUCCESS",
            "only SUCCESS candidates with a session may be committed; this commit was not applied",
            "status",
        )
    candidate = result.session
    if candidate.session_id != workspace.committed.session_id:
        return workspace, _error(
            "SESSION_MISMATCH",
            "candidate session_id does not match committed session_id; this commit was not applied",
            "session_id",
        )
    if candidate.revision != workspace.committed.revision + 1:
        return workspace, _error(
            "STALE_REVISION",
            "candidate revision is not committed.revision+1; "
            "this commit was not applied (possible duplicate or stale candidate)",
            "revision",
        )
    if not _has_substantive_change(workspace.committed, candidate):
        return workspace, _no_op(
            "NO_SUBSTANTIVE_CHANGE",
            "candidate has no substantive analysis change; not committed",
            "session",
        )
    new_ws = _push_commit(workspace, candidate)
    return new_ws, _ok(
        "edit committed",
        new_ws.committed,
        "session",
        "undo_stack",
        "revision",
    )


def apply_undo(
    workspace: SessionWorkspace,
    command: EditCommand,
    *,
    expected_session_id: str,
) -> tuple[SessionWorkspace, EditResult]:
    """Pop one undo snapshot and restore analysis content with revision+1."""
    if command.operation is not EditOperation.UNDO:
        return workspace, _error(
            "UNSUPPORTED_OPERATION",
            f"apply_undo requires UNDO, got {command.operation.value}",
            "operation",
        )
    if expected_session_id != workspace.committed.session_id:
        return workspace, _error(
            "SESSION_MISMATCH",
            "expected_session_id does not match committed session_id; undo not applied",
            "session_id",
        )
    if command.expected_revision != workspace.committed.revision:
        return workspace, _error(
            "STALE_REVISION",
            "command.expected_revision does not match session.revision; undo not applied",
            "expected_revision",
            "revision",
        )
    if not workspace.undo_stack:
        return workspace, _error(
            "UNDO_EMPTY",
            "undo stack is empty; this undo was not applied",
            "undo_stack",
        )
    snap = workspace.undo_stack[-1]
    remainder = workspace.undo_stack[:-1]
    restored = Session(
        session_id=workspace.committed.session_id,
        active_query=snap.active_query,
        snapshot_id=snap.snapshot_id,
        config=snap.config,
        auto_pivots=snap.auto_pivots,
        edit_events=snap.edit_events,
        tombstones=snap.tombstones,
        effective_pivots=snap.effective_pivots,
        history=(),
        revision=workspace.committed.revision + 1,
        trade_batch_id=snap.trade_batch_id,
        unlocked_keys=snap.unlocked_keys,
        locked_keys=snap.locked_keys,
        fill_eligibility=snap.fill_eligibility,
    )
    new_ws = SessionWorkspace(committed=restored, undo_stack=remainder)
    return new_ws, _ok(
        "undo applied; prior analysis state restored",
        restored,
        "session",
        "undo_stack",
        "revision",
    )


def _pure_auto_session(session: Session, snapshot: MarketSnapshot) -> Session:
    """Restore pure AUTO defaults without re-running detection (SPEC §6.4.4)."""
    del snapshot  # identity already checked by caller
    return Session(
        session_id=session.session_id,
        active_query=session.active_query,
        snapshot_id=session.snapshot_id,
        config=session.config,
        auto_pivots=session.auto_pivots,
        edit_events=(),
        tombstones=(),
        effective_pivots=session.auto_pivots,
        history=(),
        revision=session.revision + 1,
        trade_batch_id=session.trade_batch_id,
        unlocked_keys=(),
        locked_keys=(),
        fill_eligibility=(),
    )


def apply_reset(
    workspace: SessionWorkspace,
    command: EditCommand,
    snapshot: MarketSnapshot,
    *,
    expected_session_id: str,
) -> tuple[SessionWorkspace, EditResult]:
    """Clear manual state to pure AUTO defaults (same config / snapshot)."""
    if command.operation is not EditOperation.RESET:
        return workspace, _error(
            "UNSUPPORTED_OPERATION",
            f"apply_reset requires RESET, got {command.operation.value}",
            "operation",
        )
    if expected_session_id != workspace.committed.session_id:
        return workspace, _error(
            "SESSION_MISMATCH",
            "expected_session_id does not match committed session_id; reset not applied",
            "session_id",
        )
    if command.expected_revision != workspace.committed.revision:
        return workspace, _error(
            "STALE_REVISION",
            "command.expected_revision does not match session.revision; reset not applied",
            "expected_revision",
            "revision",
        )
    if snapshot.snapshot_id != workspace.committed.snapshot_id:
        return workspace, _error(
            "SNAPSHOT_MISMATCH",
            "snapshot.snapshot_id does not match session.snapshot_id; reset not applied",
            "snapshot_id",
        )
    candidate = _pure_auto_session(workspace.committed, snapshot)
    if not _has_substantive_change(workspace.committed, candidate):
        return workspace, _no_op(
            "NO_SUBSTANTIVE_CHANGE",
            "session already pure AUTO defaults; reset not committed",
            "session",
        )
    new_ws = _push_commit(workspace, candidate)
    return new_ws, _ok(
        "reset applied; pure AUTO defaults restored",
        new_ws.committed,
        "session",
        "undo_stack",
        "revision",
    )


def _detect_auto(
    snapshot: MarketSnapshot,
    config: AnalysisConfig,
) -> tuple[Pivot, ...]:
    if config.method is AnalysisMethod.ZIGZAG:
        return detect_zigzag(snapshot, config)
    if config.method is AnalysisMethod.LOCAL_EXTREMA:
        return detect_local_extrema(snapshot, config)
    raise DomainError(
        code="UNSUPPORTED_OPERATION",
        message=f"RECONFIGURE does not support method {config.method.value}",
        affected=("method",),
        retryable=False,
    )


def apply_reconfigure(
    workspace: SessionWorkspace,
    command: EditCommand,
    snapshot: MarketSnapshot,
    new_config: AnalysisConfig,
    *,
    expected_session_id: str,
) -> tuple[SessionWorkspace, EditResult]:
    """Re-analyze with new config; clear all manual / fill / lock state."""
    if command.operation is not EditOperation.RECONFIGURE:
        return workspace, _error(
            "UNSUPPORTED_OPERATION",
            f"apply_reconfigure requires RECONFIGURE, got {command.operation.value}",
            "operation",
        )
    if expected_session_id != workspace.committed.session_id:
        return workspace, _error(
            "SESSION_MISMATCH",
            "expected_session_id does not match committed session_id; reconfigure not applied",
            "session_id",
        )
    if command.expected_revision != workspace.committed.revision:
        return workspace, _error(
            "STALE_REVISION",
            "command.expected_revision does not match session.revision; reconfigure not applied",
            "expected_revision",
            "revision",
        )
    if snapshot.snapshot_id != workspace.committed.snapshot_id:
        return workspace, _error(
            "SNAPSHOT_MISMATCH",
            "snapshot.snapshot_id does not match session.snapshot_id; reconfigure not applied",
            "snapshot_id",
        )
    if new_config == workspace.committed.config:
        return workspace, _no_op(
            "NO_SUBSTANTIVE_CHANGE",
            "new_config matches current config; reconfigure not committed",
            "config",
        )
    try:
        auto = _detect_auto(snapshot, new_config)
    except DomainError as exc:
        return workspace, _error(
            exc.code,
            f"{exc.message}; reconfigure not applied and committed session unchanged",
            *exc.affected,
        )
    candidate = Session(
        session_id=workspace.committed.session_id,
        active_query=workspace.committed.active_query,
        snapshot_id=workspace.committed.snapshot_id,
        config=new_config,
        auto_pivots=auto,
        edit_events=(),
        tombstones=(),
        effective_pivots=auto,
        history=(),
        revision=workspace.committed.revision + 1,
        trade_batch_id=workspace.committed.trade_batch_id,
        unlocked_keys=(),
        locked_keys=(),
        fill_eligibility=(),
    )
    if not _has_substantive_change(workspace.committed, candidate):
        return workspace, _no_op(
            "NO_SUBSTANTIVE_CHANGE",
            "reconfigure produced no substantive change; not committed",
            "session",
        )
    new_ws = _push_commit(workspace, candidate)
    return new_ws, _ok(
        "reconfigure applied; analysis recomputed with cleared manual state",
        new_ws.committed,
        "session",
        "config",
        "undo_stack",
        "revision",
    )


def commit_apply_edit(
    workspace: SessionWorkspace,
    command: EditCommand,
    snapshot: MarketSnapshot,
    *,
    expected_session_id: str,
) -> tuple[SessionWorkspace, EditResult]:
    """Convenience: ``apply_edit`` then ``commit_edit`` when SUCCESS."""
    if expected_session_id != workspace.committed.session_id:
        return workspace, _error(
            "SESSION_MISMATCH",
            "expected_session_id does not match committed session_id; edit not applied",
            "session_id",
        )
    result = apply_edit(workspace.committed, command, snapshot)
    if result.status is not EditResultStatus.SUCCESS:
        return workspace, result
    return commit_edit(workspace, result, expected_session_id=expected_session_id)


def make_session_command(
    *,
    command_id: str,
    revision: int,
    series_id: str,
    operation: EditOperation,
) -> EditCommand:
    """Build UNDO/RESET/RECONFIGURE commands with required fields."""
    return EditCommand(
        command_id=command_id,
        expected_revision=revision,
        series_id=series_id,
        operation=operation,
        date=None,
        pivot_id=None,
        type=None,
        timestamp=datetime.now(tz=UTC),
    )
