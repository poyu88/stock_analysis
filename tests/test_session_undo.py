"""V06 Golden / boundary cases for T07 Session Commit & Undo (SPEC §6.4).

Synthetic OHLC only — not formal UAT. Expectations from D03-T07 Frozen contract.
"""

from __future__ import annotations

from datetime import UTC, date, datetime, timedelta
from decimal import Decimal

import pytest

from app.analytics.zigzag import make_zigzag_config, zigzag_series_id
from app.domain.errors import DomainError
from app.domain.models import (
    AnalysisConfig,
    AnalysisMethod,
    Bar,
    EditCommand,
    EditOperation,
    EditResultStatus,
    MarketQuery,
    MarketSnapshot,
    Pivot,
    PivotSource,
    PivotStatus,
    PivotType,
    Session,
)
from app.editing import (
    SessionWorkspace,
    apply_edit,
    apply_reconfigure,
    apply_reset,
    apply_undo,
    commit_apply_edit,
    commit_edit,
    gui_session_state,
    has_user_edits,
    make_session_command,
    make_tombstone_key,
    open_analysis_session,
    pivot_is_locked,
)

ALGORITHM = "zigzag-v1"
THRESHOLD = Decimal("0.05")
SID = "sess-t07"


def _bar(day: date, bar_idx: int, *, high: float, low: float) -> Bar:
    mid = (high + low) / 2.0
    return Bar(
        date=day,
        bar_idx=bar_idx,
        open=mid,
        high=high,
        low=low,
        close=mid,
        volume=1000,
    )


def _trading_days(start: date, count: int) -> list[date]:
    days: list[date] = []
    cursor = start
    while len(days) < count:
        if cursor.weekday() < 5:
            days.append(cursor)
        cursor += timedelta(days=1)
    return days


def _snapshot(
    highs: list[float],
    lows: list[float],
    *,
    snapshot_id: str = "synthetic-t07",
    ticker: str = "2330.TW",
) -> MarketSnapshot:
    days = _trading_days(date(2024, 1, 2), len(highs))
    bars = tuple(_bar(days[i], i, high=highs[i], low=lows[i]) for i in range(len(highs)))
    return MarketSnapshot(
        snapshot_id=snapshot_id,
        ticker=ticker,
        exchange_tz="Asia/Taipei",
        currency="TWD",
        provider="synthetic",
        fetched_at=datetime(2024, 6, 1, 0, 0, tzinfo=UTC),
        actual_start=bars[0].date,
        actual_end=bars[-1].date,
        adjustment_mode="raw",
        bars=bars,
        quality_flags=("SESSION_VALIDATED",),
    )


def _series(ticker: str = "2330.TW") -> str:
    return zigzag_series_id(ticker, THRESHOLD, ALGORITHM)


def _pivot(
    snap: MarketSnapshot,
    series_id: str,
    bar_idx: int,
    pivot_type: PivotType,
    price: float,
    *,
    source: PivotSource = PivotSource.AUTO,
) -> Pivot:
    bar = snap.bars[bar_idx]
    status = (
        PivotStatus.MANUAL
        if source in {PivotSource.MANUAL, PivotSource.AUTO_FILL}
        else PivotStatus.CONFIRMED
    )
    return Pivot(
        pivot_id=f"{snap.snapshot_id}|{series_id}|{bar_idx}|{pivot_type.value}",
        ticker=snap.ticker,
        snapshot_id=snap.snapshot_id,
        series_id=series_id,
        date=bar.date,
        bar_idx=bar_idx,
        type=pivot_type,
        price=price,
        source=source,
        status=status,
        confirmed_at_date=None if source is not PivotSource.AUTO else date(2024, 1, 10),
        window=None,
        threshold=THRESHOLD,
        algorithm_version=ALGORITHM,
    )


def _base_workspace() -> tuple[MarketSnapshot, str, SessionWorkspace]:
    """Alternating H-L-H autos for simple ADD / REMOVE (non-zero amplitude)."""
    snap = _snapshot(
        highs=[120.0, 115.0, 110.0, 150.0, 140.0],
        lows=[100.0, 105.0, 90.0, 130.0, 125.0],
    )
    series = _series()
    h0 = _pivot(snap, series, 0, PivotType.HIGH, 120.0)
    l2 = _pivot(snap, series, 2, PivotType.LOW, 90.0)
    h3 = _pivot(snap, series, 3, PivotType.HIGH, 150.0)
    ws = open_analysis_session(
        session_id=SID,
        query=MarketQuery(ticker=snap.ticker, period="1y"),
        snapshot=snap,
        config=make_zigzag_config(THRESHOLD),
        auto_pivots=(h0, l2, h3),
        revision=1,
    )
    return snap, series, ws


def _add_cmd(revision: int, series: str, day: date, pivot_type: PivotType, cid: str) -> EditCommand:
    return EditCommand(
        command_id=cid,
        expected_revision=revision,
        series_id=series,
        operation=EditOperation.ADD,
        date=day,
        pivot_id=None,
        type=pivot_type,
        timestamp=datetime(2024, 6, 1, 12, 0, tzinfo=UTC),
    )


def _content_fp(session: Session) -> tuple[object, ...]:
    """Analysis content fingerprint (excludes revision / history / session_id)."""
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


def _as_workspace(session: Session) -> SessionWorkspace:
    """Wrap a committed Session (already has session_id) as empty-stack workspace."""
    return SessionWorkspace(committed=session, undo_stack=())


def _assert_one_step_undo_restores(
    ws: SessionWorkspace,
    *,
    snap: MarketSnapshot,
    series: str,
    command: EditCommand,
) -> SessionWorkspace:
    """Commit one SUCCESS edit then undo; assert pack restore + depth + revision."""
    before = ws.committed
    before_fp = _content_fp(before)
    depth0 = len(ws.undo_stack)
    ws2, res = commit_apply_edit(
        ws,
        command,
        snap,
        expected_session_id=before.session_id,
    )
    assert res.status is EditResultStatus.SUCCESS, res
    assert len(ws2.undo_stack) == depth0 + 1
    assert _content_fp(ws2.committed) != before_fp
    mid_rev = ws2.committed.revision
    ws3, undo_res = apply_undo(
        ws2,
        make_session_command(
            command_id=f"undo-after-{command.command_id}",
            revision=mid_rev,
            series_id=series,
            operation=EditOperation.UNDO,
        ),
        expected_session_id=before.session_id,
    )
    assert undo_res.status is EditResultStatus.SUCCESS, undo_res
    assert len(ws3.undo_stack) == depth0
    assert ws3.committed.revision == mid_rev + 1
    assert ws3.committed.revision > before.revision
    assert _content_fp(ws3.committed) == before_fp
    return ws3


def test_u01_commit_add_then_undo_restores_pack() -> None:
    snap, series, ws = _base_workspace()
    before = ws.committed
    day = snap.bars[4].date
    ws2, res = commit_apply_edit(
        ws,
        _add_cmd(1, series, day, PivotType.LOW, "u01-add"),
        snap,
        expected_session_id=SID,
    )
    assert res.status is EditResultStatus.SUCCESS
    assert ws2.committed.revision == 2
    assert len(ws2.undo_stack) == 1
    assert ws2.undo_stack[0].history == ()
    assert has_user_edits(ws2.committed) is True

    ws3, undo_res = apply_undo(
        ws2,
        make_session_command(
            command_id="u01-undo",
            revision=2,
            series_id=series,
            operation=EditOperation.UNDO,
        ),
        expected_session_id=SID,
    )
    assert undo_res.status is EditResultStatus.SUCCESS
    assert ws3.committed.revision == 3  # monotonic; not reuse 1
    assert ws3.committed.revision != before.revision
    assert ws3.committed.edit_events == before.edit_events
    assert ws3.committed.effective_pivots == before.effective_pivots
    assert ws3.committed.config == before.config
    assert ws3.undo_stack == ()
    state = gui_session_state(ws3)
    assert state.can_undo is False
    assert state.undo_depth == 0


def test_u06_empty_undo_errors() -> None:
    _snap, series, ws = _base_workspace()
    ws2, res = apply_undo(
        ws,
        make_session_command(
            command_id="empty",
            revision=1,
            series_id=series,
            operation=EditOperation.UNDO,
        ),
        expected_session_id=SID,
    )
    assert res.status is EditResultStatus.ERROR
    assert res.code == "UNDO_EMPTY"
    assert ws2.committed.revision == 1
    assert ws2.undo_stack == ()


def test_u07_stale_revision_and_duplicate_candidate_not_committed() -> None:
    snap, series, ws = _base_workspace()
    candidate = apply_edit(
        ws.committed,
        _add_cmd(1, series, snap.bars[4].date, PivotType.LOW, "dup-add"),
        snap,
    )
    assert candidate.status is EditResultStatus.SUCCESS
    ws2, first = commit_edit(ws, candidate, expected_session_id=SID)
    assert first.status is EditResultStatus.SUCCESS
    # Re-commit same SUCCESS candidate → stale vs new committed revision.
    ws3, second = commit_edit(ws2, candidate, expected_session_id=SID)
    assert second.status is EditResultStatus.ERROR
    assert second.code == "STALE_REVISION"
    assert ws3.committed.revision == ws2.committed.revision
    assert len(ws3.undo_stack) == len(ws2.undo_stack)

    stale_cmd = _add_cmd(1, series, snap.bars[4].date, PivotType.LOW, "stale-add")
    ws4, stale = commit_apply_edit(ws2, stale_cmd, snap, expected_session_id=SID)
    assert stale.status is EditResultStatus.ERROR
    assert stale.code == "STALE_REVISION"
    assert ws4 is ws2 or ws4.committed.revision == ws2.committed.revision


def test_u08_session_mismatch_rejects_commit_and_undo() -> None:
    snap, series, ws = _base_workspace()
    candidate = apply_edit(
        ws.committed,
        _add_cmd(1, series, snap.bars[4].date, PivotType.LOW, "x-add"),
        snap,
    )
    ws2, bad = commit_edit(ws, candidate, expected_session_id="other-session")
    assert bad.code == "SESSION_MISMATCH"
    assert ws2.committed.revision == 1

    # Commit OK then open new session; old undo must not apply.
    ws_ok, _ = commit_edit(ws, candidate, expected_session_id=SID)
    other = open_analysis_session(
        session_id="sess-other",
        query=MarketQuery(ticker=snap.ticker, period="6mo"),
        snapshot=snap,
        config=make_zigzag_config(THRESHOLD),
        auto_pivots=ws.committed.auto_pivots,
    )
    assert other.undo_stack == ()
    assert other.committed.edit_events == ()
    _ws_x, cross = apply_undo(
        other,
        make_session_command(
            command_id="cross-undo",
            revision=other.committed.revision,
            series_id=series,
            operation=EditOperation.UNDO,
        ),
        expected_session_id=SID,  # old id
    )
    assert cross.code == "SESSION_MISMATCH"
    # Wrong expected id on commit_apply against new session
    _ws_y, cross2 = commit_apply_edit(
        other,
        _add_cmd(1, series, snap.bars[4].date, PivotType.LOW, "new-add"),
        snap,
        expected_session_id=ws_ok.committed.session_id,
    )
    assert cross2.code == "SESSION_MISMATCH"


def test_u09a_error_le_series_does_not_push_history() -> None:
    """ERROR path (LE series mismatch) must not commit or push undo history."""
    snap, _series_id, ws = _base_workspace()
    from app.analytics.extrema import local_extrema_series_id

    le = local_extrema_series_id(snap.ticker, 5, "local-extrema-v1")
    ws2, res = commit_apply_edit(
        ws,
        _add_cmd(1, le, snap.bars[4].date, PivotType.LOW, "bad-series"),
        snap,
        expected_session_id=SID,
    )
    assert res.status is EditResultStatus.ERROR
    assert ws2.undo_stack == ()
    assert ws2.committed.revision == 1


def test_u09b_conflict_locked_remove_does_not_push_history() -> None:
    """Real CONFLICT (PIVOT_LOCKED) via commit_apply_edit must not push stack."""
    snap, series, ws = _base_workspace()
    locked = ws.committed.auto_pivots[0]
    assert pivot_is_locked(ws.committed, locked, series_id=series)
    ws2, res = commit_apply_edit(
        ws,
        EditCommand(
            command_id="rm-locked",
            expected_revision=1,
            series_id=series,
            operation=EditOperation.REMOVE,
            date=None,
            pivot_id=locked.pivot_id,
            type=None,
            timestamp=datetime(2024, 6, 1, 12, 0, tzinfo=UTC),
        ),
        snap,
        expected_session_id=SID,
    )
    assert res.status is EditResultStatus.CONFLICT
    assert res.code == "PIVOT_LOCKED"
    assert ws2.undo_stack == ()
    assert ws2.committed.revision == 1
    assert _content_fp(ws2.committed) == _content_fp(ws.committed)


def test_u09c_noop_duplicate_command_does_not_push_history() -> None:
    """NO_OP (duplicate command_id) must not push undo history."""
    snap, series, ws = _base_workspace()
    h0 = ws.committed.auto_pivots[0]
    ws, first = commit_apply_edit(
        ws,
        _add_cmd(1, series, h0.date, PivotType.HIGH, "same-cmd"),
        snap,
        expected_session_id=SID,
    )
    assert first.status is EditResultStatus.SUCCESS
    depth = len(ws.undo_stack)
    ws2, dup = commit_apply_edit(
        ws,
        _add_cmd(ws.committed.revision, series, h0.date, PivotType.HIGH, "same-cmd"),
        snap,
        expected_session_id=SID,
    )
    assert dup.status is EditResultStatus.NO_OP
    assert dup.code == "DUPLICATE_COMMAND"
    assert len(ws2.undo_stack) == depth
    assert ws2.committed.revision == ws.committed.revision


def test_u04_continuous_undo_and_revision_monotonic() -> None:
    snap, series, ws = _base_workspace()
    revisions: list[int] = [ws.committed.revision]
    # Two unlocks are no-ops on AUTO default LOCKED — use two ADDs that need care.
    # Promote existing AUTO high via ADD same key (promotion) then ADD end LOW.
    h0 = ws.committed.auto_pivots[0]
    ws, res1 = commit_apply_edit(
        ws,
        _add_cmd(ws.committed.revision, series, h0.date, PivotType.HIGH, "promo"),
        snap,
        expected_session_id=SID,
    )
    assert res1.status is EditResultStatus.SUCCESS
    revisions.append(ws.committed.revision)
    ws, res2 = commit_apply_edit(
        ws,
        _add_cmd(ws.committed.revision, series, snap.bars[4].date, PivotType.LOW, "end-low"),
        snap,
        expected_session_id=SID,
    )
    assert res2.status is EditResultStatus.SUCCESS
    revisions.append(ws.committed.revision)
    assert revisions == sorted(set(revisions))  # strictly increasing unique

    while gui_session_state(ws).can_undo:
        prev_rev = ws.committed.revision
        snap_rev_in_stack = ws.undo_stack[-1].revision
        ws, undo_res = apply_undo(
            ws,
            make_session_command(
                command_id=f"undo-{prev_rev}",
                revision=prev_rev,
                series_id=series,
                operation=EditOperation.UNDO,
            ),
            expected_session_id=SID,
        )
        assert undo_res.status is EditResultStatus.SUCCESS
        assert ws.committed.revision == prev_rev + 1
        assert ws.committed.revision != snap_rev_in_stack


def test_u05_reset_clears_edits_undoable_preserves_earlier_stack() -> None:
    snap, series, ws = _base_workspace()
    h0 = ws.committed.auto_pivots[0]
    ws, _ = commit_apply_edit(
        ws,
        _add_cmd(1, series, h0.date, PivotType.HIGH, "r-promo"),
        snap,
        expected_session_id=SID,
    )
    ws, _ = commit_apply_edit(
        ws,
        _add_cmd(ws.committed.revision, series, snap.bars[4].date, PivotType.LOW, "r-add"),
        snap,
        expected_session_id=SID,
    )
    depth_before_reset = len(ws.undo_stack)
    assert depth_before_reset == 2
    assert ws.committed.edit_events

    ws_reset, reset_res = apply_reset(
        ws,
        make_session_command(
            command_id="reset-1",
            revision=ws.committed.revision,
            series_id=series,
            operation=EditOperation.RESET,
        ),
        snap,
        expected_session_id=SID,
    )
    assert reset_res.status is EditResultStatus.SUCCESS
    assert ws_reset.committed.edit_events == ()
    assert ws_reset.committed.tombstones == ()
    assert ws_reset.committed.fill_eligibility == ()
    assert all(p.source is PivotSource.AUTO for p in ws_reset.committed.effective_pivots)
    assert len(ws_reset.undo_stack) == depth_before_reset + 1

    # Undo RESET restores prior manual state; earlier stack entries remain.
    ws_back, undo_res = apply_undo(
        ws_reset,
        make_session_command(
            command_id="undo-reset",
            revision=ws_reset.committed.revision,
            series_id=series,
            operation=EditOperation.UNDO,
        ),
        expected_session_id=SID,
    )
    assert undo_res.status is EditResultStatus.SUCCESS
    assert ws_back.committed.edit_events
    assert len(ws_back.undo_stack) == depth_before_reset


def test_u05b_reset_noop_when_already_pure() -> None:
    snap, series, ws = _base_workspace()
    ws2, res = apply_reset(
        ws,
        make_session_command(
            command_id="reset-noop",
            revision=1,
            series_id=series,
            operation=EditOperation.RESET,
        ),
        snap,
        expected_session_id=SID,
    )
    assert res.status is EditResultStatus.NO_OP
    assert ws2.undo_stack == ()


def test_u05c_reconfigure_clears_manual_and_undo_restores_all() -> None:
    snap, series, ws = _base_workspace()
    h0 = ws.committed.auto_pivots[0]
    ws, _ = commit_apply_edit(
        ws,
        _add_cmd(1, series, h0.date, PivotType.HIGH, "cfg-promo"),
        snap,
        expected_session_id=SID,
    )
    old_config = ws.committed.config
    old_events = ws.committed.edit_events
    old_auto = ws.committed.auto_pivots
    new_config = make_zigzag_config(Decimal("0.10"))
    assert new_config != old_config

    ws2, res = apply_reconfigure(
        ws,
        make_session_command(
            command_id="reconf-1",
            revision=ws.committed.revision,
            series_id=series,
            operation=EditOperation.RECONFIGURE,
        ),
        snap,
        new_config,
        expected_session_id=SID,
    )
    assert res.status is EditResultStatus.SUCCESS
    assert ws2.committed.config == new_config
    assert ws2.committed.edit_events == ()
    assert ws2.committed.tombstones == ()
    assert all(p.source is PivotSource.AUTO for p in ws2.committed.effective_pivots)

    ws3, undo_res = apply_undo(
        ws2,
        make_session_command(
            command_id="undo-reconf",
            revision=ws2.committed.revision,
            series_id=series,
            operation=EditOperation.UNDO,
        ),
        expected_session_id=SID,
    )
    assert undo_res.status is EditResultStatus.SUCCESS
    assert ws3.committed.config == old_config
    assert ws3.committed.edit_events == old_events
    assert ws3.committed.auto_pivots == old_auto


def test_u05d_reconfigure_detect_failure_leaves_committed() -> None:
    snap, series, ws = _base_workspace()
    bad = AnalysisConfig(
        method=AnalysisMethod.ZIGZAG,
        window=None,
        threshold=Decimal("0.05"),
        override_ranges=(),
        algorithm_version="not-a-real-zigzag",
    )
    ws2, res = apply_reconfigure(
        ws,
        make_session_command(
            command_id="reconf-fail",
            revision=1,
            series_id=series,
            operation=EditOperation.RECONFIGURE,
        ),
        snap,
        bad,
        expected_session_id=SID,
    )
    assert res.status is EditResultStatus.ERROR
    assert ws2.committed.revision == 1
    assert ws2.undo_stack == ()


def test_u03_thirty_step_drops_oldest() -> None:
    snap, series, ws = _base_workspace()
    # Promote H0, then LOCK/UNLOCK repeatedly to overflow the 30-cap stack.
    h0 = ws.committed.auto_pivots[0]
    ws, res = commit_apply_edit(
        ws,
        _add_cmd(1, series, h0.date, PivotType.HIGH, "seed-promo"),
        snap,
        expected_session_id=SID,
    )
    assert res.status is EditResultStatus.SUCCESS
    assert len(ws.undo_stack) == 1
    oldest = ws.undo_stack[0]
    oldest_rev = oldest.revision
    oldest_fp = _content_fp(oldest)
    manual = next(p for p in ws.committed.effective_pivots if p.bar_idx == h0.bar_idx)
    for i in range(31):
        op = EditOperation.LOCK if i % 2 == 0 else EditOperation.UNLOCK
        cmd = EditCommand(
            command_id=f"lk-{i}",
            expected_revision=ws.committed.revision,
            series_id=series,
            operation=op,
            date=None,
            pivot_id=manual.pivot_id,
            type=None,
            timestamp=datetime(2024, 6, 1, 12, 0, tzinfo=UTC),
        )
        ws, step = commit_apply_edit(ws, cmd, snap, expected_session_id=SID)
        assert step.status is EditResultStatus.SUCCESS, step
        manual = next(p for p in ws.committed.effective_pivots if p.bar_idx == h0.bar_idx)

    assert len(ws.undo_stack) == 30
    for snap_item in ws.undo_stack:
        assert snap_item.history == ()
    # N3: the dropped entry must be the oldest snapshot identity (revision + content).
    stack_revs = {item.revision for item in ws.undo_stack}
    assert oldest_rev not in stack_revs
    assert all(_content_fp(item) != oldest_fp for item in ws.undo_stack)
    assert min(stack_revs) > oldest_rev
    with pytest.raises(DomainError):
        SessionWorkspace(
            committed=ws.committed,
            undo_stack=(
                Session(
                    session_id=SID,
                    active_query=ws.committed.active_query,
                    snapshot_id=ws.committed.snapshot_id,
                    config=ws.committed.config,
                    auto_pivots=(),
                    edit_events=(),
                    tombstones=(),
                    effective_pivots=(),
                    history=(1, 2),
                    revision=1,
                ),
            ),
        )


def test_new_session_does_not_inherit_edits_or_history() -> None:
    snap, series, ws = _base_workspace()
    ws, _ = commit_apply_edit(
        ws,
        _add_cmd(1, series, ws.committed.auto_pivots[0].date, PivotType.HIGH, "inh"),
        snap,
        expected_session_id=SID,
    )
    assert ws.undo_stack
    fresh = open_analysis_session(
        session_id="sess-fresh",
        query=MarketQuery(ticker=snap.ticker, period="2y"),
        snapshot=snap,
        config=make_zigzag_config(THRESHOLD),
        auto_pivots=ws.committed.auto_pivots,
    )
    assert fresh.committed.session_id != SID
    assert fresh.committed.edit_events == ()
    assert fresh.undo_stack == ()
    assert fresh.committed.revision == 1


def test_pair_add_one_undo_step() -> None:
    """Pair ADD SUCCESS commits once; one undo restores both MANUAL poles."""
    # Owner dead-lock style bars from SPEC §6.3 (quiet enough for EV absolute).
    highs = [120.0, 130.0, 125.0]
    lows = [105.0, 90.0, 95.0]
    # Need prev close for EV — extend with quiet history? Use absolute: (130-90)/115 ≈ 0.348 > 0.08
    snap = _snapshot(
        highs=[110.0, *highs],
        lows=[100.0, *lows],
        snapshot_id="pair-t07",
    )
    series = _series()
    # Manual anchors H@D1 (idx1) and L@D3 (idx3)
    h1 = _pivot(snap, series, 1, PivotType.HIGH, 120.0, source=PivotSource.MANUAL)
    l3 = _pivot(snap, series, 3, PivotType.LOW, 95.0, source=PivotSource.MANUAL)
    # Seed as MANUAL via open then we build workspace with these as auto? Better: start empty auto
    # and use events — simplest: committed already has MANUAL effective + matching events.
    add_h = EditCommand(
        command_id="seed-h",
        expected_revision=0,
        series_id=series,
        operation=EditOperation.ADD,
        date=h1.date,
        pivot_id=None,
        type=PivotType.HIGH,
        timestamp=datetime(2024, 1, 1, tzinfo=UTC),
    )
    add_l = EditCommand(
        command_id="seed-l",
        expected_revision=0,
        series_id=series,
        operation=EditOperation.ADD,
        date=l3.date,
        pivot_id=None,
        type=PivotType.LOW,
        timestamp=datetime(2024, 1, 1, tzinfo=UTC),
    )
    committed = Session(
        session_id=SID,
        active_query=MarketQuery(ticker=snap.ticker, period="1y"),
        snapshot_id=snap.snapshot_id,
        config=make_zigzag_config(THRESHOLD),
        auto_pivots=(),
        edit_events=(add_h, add_l),
        tombstones=(),
        effective_pivots=(h1, l3),
        history=(),
        revision=1,
        unlocked_keys=(),
        locked_keys=(),
        fill_eligibility=(),
    )
    ws = SessionWorkspace(committed=committed, undo_stack=())
    pair = EditCommand(
        command_id="pair-d2",
        expected_revision=1,
        series_id=series,
        operation=EditOperation.PAIR_ADD,
        date=snap.bars[2].date,
        pivot_id=None,
        type=None,
        timestamp=datetime(2024, 6, 1, tzinfo=UTC),
    )
    ws2, res = commit_apply_edit(ws, pair, snap, expected_session_id=SID)
    assert res.status is EditResultStatus.SUCCESS, res
    manuals = [p for p in ws2.committed.effective_pivots if p.source is PivotSource.MANUAL]
    assert len(manuals) == 4
    assert len(ws2.undo_stack) == 1

    ws3, undo_res = apply_undo(
        ws2,
        make_session_command(
            command_id="undo-pair",
            revision=ws2.committed.revision,
            series_id=series,
            operation=EditOperation.UNDO,
        ),
        expected_session_id=SID,
    )
    assert undo_res.status is EditResultStatus.SUCCESS
    manuals_after = [p for p in ws3.committed.effective_pivots if p.source is PivotSource.MANUAL]
    assert len(manuals_after) == 2
    assert {(p.bar_idx, p.type) for p in manuals_after} == {
        (1, PivotType.HIGH),
        (3, PivotType.LOW),
    }


# ---------------------------------------------------------------------------
# ICR-T07-N2: Smart Fill / Tombstone / Lock / Demote / Pair REMOVE pack undo
# ---------------------------------------------------------------------------


def test_n2_smart_fill_undo_restores_pack() -> None:
    """ADD that inserts AUTO_FILL: one undo restores pre-fill analysis pack."""
    snap = _snapshot(
        highs=[100.0, 120.0, 110.0, 95.0, 125.0, 130.0],
        lows=[98.0, 115.0, 105.0, 90.0, 118.0, 122.0],
        snapshot_id="n2-sf",
    )
    series = _series()
    h1 = _pivot(snap, series, 1, PivotType.HIGH, 120.0)
    ws = open_analysis_session(
        session_id=SID,
        query=MarketQuery(ticker=snap.ticker, period="1y"),
        snapshot=snap,
        config=make_zigzag_config(THRESHOLD),
        auto_pivots=(h1,),
        revision=1,
    )
    before_fp = _content_fp(ws.committed)
    ws2, res = commit_apply_edit(
        ws,
        _add_cmd(1, series, snap.bars[5].date, PivotType.HIGH, "n2-sf-add"),
        snap,
        expected_session_id=SID,
    )
    assert res.status is EditResultStatus.SUCCESS, res
    assert any(p.source is PivotSource.AUTO_FILL for p in ws2.committed.effective_pivots)
    assert len(ws2.undo_stack) == 1
    mid_rev = ws2.committed.revision
    ws3, undo_res = apply_undo(
        ws2,
        make_session_command(
            command_id="n2-sf-undo",
            revision=mid_rev,
            series_id=series,
            operation=EditOperation.UNDO,
        ),
        expected_session_id=SID,
    )
    assert undo_res.status is EditResultStatus.SUCCESS
    assert ws3.undo_stack == ()
    assert ws3.committed.revision == mid_rev + 1
    assert _content_fp(ws3.committed) == before_fp
    assert all(p.source is not PivotSource.AUTO_FILL for p in ws3.committed.effective_pivots)


def test_n2_tombstone_remove_undo_restores_pack() -> None:
    """Successful REMOVE (tombstone) then undo restores prior effective + no tombstone."""
    snap, series, ws = _base_workspace()
    h0 = ws.committed.auto_pivots[0]
    # Promote so end can be unlocked REMOVE of tail after unlock of h3.
    h3 = ws.committed.auto_pivots[2]
    ws, _ = commit_apply_edit(
        ws,
        _add_cmd(ws.committed.revision, series, h0.date, PivotType.HIGH, "n2-tb-seed"),
        snap,
        expected_session_id=SID,
    )
    # Unlock tail AUTO HIGH then REMOVE it (legal end remove).
    key = make_tombstone_key(series, h3.date, PivotType.HIGH)
    ws, unlock = commit_apply_edit(
        ws,
        EditCommand(
            command_id="n2-tb-unlock",
            expected_revision=ws.committed.revision,
            series_id=series,
            operation=EditOperation.UNLOCK,
            date=None,
            pivot_id=h3.pivot_id,
            type=None,
            timestamp=datetime(2024, 6, 1, 12, 0, tzinfo=UTC),
        ),
        snap,
        expected_session_id=SID,
    )
    assert unlock.status is EditResultStatus.SUCCESS, unlock
    before = ws.committed
    before_fp = _content_fp(before)
    depth = len(ws.undo_stack)
    ws2, removed = commit_apply_edit(
        ws,
        EditCommand(
            command_id="n2-tb-rm",
            expected_revision=ws.committed.revision,
            series_id=series,
            operation=EditOperation.REMOVE,
            date=None,
            pivot_id=h3.pivot_id,
            type=None,
            timestamp=datetime(2024, 6, 1, 12, 0, tzinfo=UTC),
        ),
        snap,
        expected_session_id=SID,
    )
    assert removed.status is EditResultStatus.SUCCESS, removed
    assert key in ws2.committed.tombstones
    assert len(ws2.undo_stack) == depth + 1
    mid_rev = ws2.committed.revision
    ws3, undo_res = apply_undo(
        ws2,
        make_session_command(
            command_id="n2-tb-undo",
            revision=mid_rev,
            series_id=series,
            operation=EditOperation.UNDO,
        ),
        expected_session_id=SID,
    )
    assert undo_res.status is EditResultStatus.SUCCESS
    assert len(ws3.undo_stack) == depth
    assert ws3.committed.revision == mid_rev + 1
    assert _content_fp(ws3.committed) == before_fp
    assert key not in ws3.committed.tombstones or key in before.tombstones


def test_n2_lock_undo_restores_pack() -> None:
    snap, series, ws = _base_workspace()
    h0 = ws.committed.auto_pivots[0]
    ws, _ = commit_apply_edit(
        ws,
        _add_cmd(1, series, h0.date, PivotType.HIGH, "n2-lk-promo"),
        snap,
        expected_session_id=SID,
    )
    manual = next(p for p in ws.committed.effective_pivots if p.bar_idx == h0.bar_idx)
    assert not pivot_is_locked(ws.committed, manual, series_id=series)
    _assert_one_step_undo_restores(
        ws,
        snap=snap,
        series=series,
        command=EditCommand(
            command_id="n2-lk-lock",
            expected_revision=ws.committed.revision,
            series_id=series,
            operation=EditOperation.LOCK,
            date=None,
            pivot_id=manual.pivot_id,
            type=None,
            timestamp=datetime(2024, 6, 1, 12, 0, tzinfo=UTC),
        ),
    )


def _r5_deadlock_workspace() -> tuple[MarketSnapshot, str, SessionWorkspace, Pivot, Pivot]:
    """Reuse T06-B R5 deadlock OHLC: adjacent MANUAL H2/L3 after promote."""
    rows = [
        (85.0, 90.0, 80.0, 85.0),
        (92.0, 100.0, 90.0, 98.0),
        (110.0, 120.0, 108.0, 115.0),
        (112.0, 118.0, 105.0, 108.0),
        (101.0, 108.0, 100.0, 103.0),
        (110.0, 122.0, 107.0, 120.0),
        (128.0, 140.0, 125.0, 138.0),
    ]
    days = _trading_days(date(2024, 1, 1), len(rows))
    bars = tuple(
        Bar(
            date=days[i],
            bar_idx=i,
            open=o,
            high=h,
            low=low,
            close=c,
            volume=1000,
        )
        for i, (o, h, low, c) in enumerate(rows)
    )
    snap = MarketSnapshot(
        snapshot_id="n2-r5-deadlock",
        ticker="SYN",
        exchange_tz="Asia/Taipei",
        currency="TWD",
        provider="synthetic",
        fetched_at=datetime(2024, 6, 1, 0, 0, tzinfo=UTC),
        actual_start=bars[0].date,
        actual_end=bars[-1].date,
        adjustment_mode="raw",
        bars=bars,
        quality_flags=("SESSION_VALIDATED",),
    )
    series = zigzag_series_id("SYN", THRESHOLD, ALGORITHM)
    l1 = _pivot(snap, series, 0, PivotType.LOW, 80.0)
    h6 = _pivot(snap, series, 6, PivotType.HIGH, 140.0)
    base = Session(
        session_id=SID,
        active_query=MarketQuery(ticker="SYN", period="1y"),
        snapshot_id=snap.snapshot_id,
        config=make_zigzag_config(THRESHOLD),
        auto_pivots=(l1, h6),
        edit_events=(),
        tombstones=(),
        effective_pivots=(l1, h6),
        history=(),
        revision=1,
    )
    r1 = apply_edit(
        base,
        _add_cmd(1, series, snap.bars[4].date, PivotType.LOW, "n2-add-l"),
        snap,
    )
    assert r1.status is EditResultStatus.SUCCESS and r1.session is not None
    h2 = next(p for p in r1.session.effective_pivots if p.bar_idx == 2)
    r2 = apply_edit(
        r1.session,
        _add_cmd(r1.session.revision, series, h2.date, PivotType.HIGH, "n2-promo-h2"),
        snap,
    )
    assert r2.status is EditResultStatus.SUCCESS and r2.session is not None
    h2m = next(p for p in r2.session.effective_pivots if p.bar_idx == 2)
    l3m = next(p for p in r2.session.effective_pivots if p.bar_idx == 4)
    # Candidates from apply_edit are not committed; open workspace at final candidate.
    # Re-stamp session_id and treat as committed starting point (revision as-is).
    committed = Session(
        session_id=SID,
        active_query=r2.session.active_query,
        snapshot_id=r2.session.snapshot_id,
        config=r2.session.config,
        auto_pivots=r2.session.auto_pivots,
        edit_events=r2.session.edit_events,
        tombstones=r2.session.tombstones,
        effective_pivots=r2.session.effective_pivots,
        history=(),
        revision=r2.session.revision,
        unlocked_keys=r2.session.unlocked_keys,
        locked_keys=r2.session.locked_keys,
        fill_eligibility=r2.session.fill_eligibility,
    )
    return snap, series, _as_workspace(committed), h2m, l3m


def test_n2_demote_undo_restores_pack() -> None:
    snap, series, ws, h2, _l3 = _r5_deadlock_workspace()
    assert not pivot_is_locked(ws.committed, h2, series_id=series)
    _assert_one_step_undo_restores(
        ws,
        snap=snap,
        series=series,
        command=EditCommand(
            command_id="n2-demote",
            expected_revision=ws.committed.revision,
            series_id=series,
            operation=EditOperation.DEMOTE,
            date=h2.date,
            pivot_id=h2.pivot_id,
            type=h2.type,
            timestamp=datetime(2024, 6, 1, 12, 0, tzinfo=UTC),
        ),
    )


def test_n2_pair_remove_undo_restores_pack() -> None:
    snap, series, ws, h2, l3 = _r5_deadlock_workspace()
    before_fp = _content_fp(ws.committed)
    manuals_before = {
        (p.bar_idx, p.type, p.source) for p in ws.committed.effective_pivots if p.bar_idx in {2, 4}
    }
    assert manuals_before == {
        (2, PivotType.HIGH, PivotSource.MANUAL),
        (4, PivotType.LOW, PivotSource.MANUAL),
    }
    ws2, res = commit_apply_edit(
        ws,
        EditCommand(
            command_id="n2-pair-rm",
            expected_revision=ws.committed.revision,
            series_id=series,
            operation=EditOperation.REMOVE,
            date=None,
            pivot_id=h2.pivot_id,
            type=None,
            timestamp=datetime(2024, 6, 1, 12, 0, tzinfo=UTC),
            pair_pivot_id=l3.pivot_id,
        ),
        snap,
        expected_session_id=SID,
    )
    assert res.status is EditResultStatus.SUCCESS, res
    assert len(ws2.undo_stack) == 1
    assert all(p.bar_idx not in {2, 4} for p in ws2.committed.effective_pivots)
    mid_rev = ws2.committed.revision
    ws3, undo_res = apply_undo(
        ws2,
        make_session_command(
            command_id="n2-pair-undo",
            revision=mid_rev,
            series_id=series,
            operation=EditOperation.UNDO,
        ),
        expected_session_id=SID,
    )
    assert undo_res.status is EditResultStatus.SUCCESS
    assert ws3.undo_stack == ()
    assert ws3.committed.revision == mid_rev + 1
    assert _content_fp(ws3.committed) == before_fp
    manuals_after = {
        (p.bar_idx, p.type, p.source) for p in ws3.committed.effective_pivots if p.bar_idx in {2, 4}
    }
    assert manuals_after == manuals_before
