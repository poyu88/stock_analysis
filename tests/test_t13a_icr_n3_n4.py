"""ICR-T13A1-N3/N4: Modal mutation gate, STALE binding, LOCK_TOGGLE x N5 continue."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from app.application.controller import AnalysisController, PendingModal
from app.application.modes import EditMode
from app.domain.models import PivotType
from app.editing import make_tombstone_key, pivot_is_locked
from app.ui import callbacks as ui_callbacks


def _seed_unlocked() -> AnalysisController:
    ctrl = AnalysisController()
    assert ctrl.load_market(
        ticker="2330.TW",
        period="1y",
        threshold=Decimal("0.05"),
        le_window=5,
    )
    assert ctrl.workspace is not None
    series_id = ctrl.workspace.committed.auto_pivots[0].series_id
    for pivot in list(ctrl.workspace.committed.effective_pivots):
        if pivot_is_locked(ctrl.workspace.committed, pivot, series_id=series_id):
            ctrl.lock_unlock(pivot.pivot_id, lock=False)
    return ctrl


def _owner_fill_modal() -> AnalysisController:
    ctrl = _seed_unlocked()
    ctrl.edit_mode = EditMode.ADD_LOW
    ctrl._apply_add(date(2026, 8, 19), PivotType.LOW)
    low = next(
        p
        for p in ctrl.workspace.committed.effective_pivots  # type: ignore[union-attr]
        if p.date == date(2026, 8, 19) and p.type is PivotType.LOW
    )
    ctrl._apply_remove(low.pivot_id)
    assert (
        make_tombstone_key(
            ctrl.workspace.committed.auto_pivots[0].series_id,  # type: ignore[union-attr]
            date(2026, 8, 19),
            PivotType.LOW,
        )
        in ctrl.workspace.committed.tombstones
    )  # type: ignore[union-attr]
    ctrl.edit_mode = EditMode.ADD_HIGH
    ctrl._apply_add(date(2026, 8, 5), PivotType.HIGH)
    assert ctrl.pending_modal is not None
    assert ctrl.pending_modal.kind == "fill_permission"
    return ctrl


def test_fill_permission_payload_binds_session_and_revision() -> None:
    ctrl = _owner_fill_modal()
    payload = ctrl.pending_modal.payload  # type: ignore[union-attr]
    assert payload.get("session_id") == ctrl.workspace.committed.session_id  # type: ignore[union-attr]
    assert payload.get("revision") == ctrl.workspace.committed.revision  # type: ignore[union-attr]


def test_modal_open_blocks_undo_without_committed_change() -> None:
    ctrl = _owner_fill_modal()
    rev0 = ctrl.workspace.committed.revision  # type: ignore[union-attr]
    undo0 = ctrl.gui_state().undo_depth  # type: ignore[union-attr]
    ctrl.undo()
    assert ctrl.pending_modal is not None
    assert ctrl.pending_modal.kind == "fill_permission"
    assert ctrl.workspace.committed.revision == rev0  # type: ignore[union-attr]
    assert ctrl.gui_state().undo_depth == undo0  # type: ignore[union-attr]
    assert ctrl.feedback.code == "MODAL_BLOCKS_MUTATION"
    text = ui_callbacks._feedback_text(ctrl)
    assert "確認" in text or "視窗" in text
    assert "MODAL_BLOCKS" not in text


def test_modal_open_blocks_reset() -> None:
    ctrl = _owner_fill_modal()
    rev0 = ctrl.workspace.committed.revision  # type: ignore[union-attr]
    ctrl.reset()
    assert ctrl.pending_modal is not None
    assert ctrl.workspace.committed.revision == rev0  # type: ignore[union-attr]
    assert ctrl.feedback.code == "MODAL_BLOCKS_MUTATION"


def test_stale_fill_confirm_rejects_without_commit() -> None:
    ctrl = _owner_fill_modal()
    rev0 = ctrl.workspace.committed.revision  # type: ignore[union-attr]
    before = tuple(ctrl.workspace.committed.effective_pivots)  # type: ignore[union-attr]
    # Simulate background mutation that should be blocked; force stale identity.
    ctrl.pending_modal.payload["revision"] = int(rev0) - 1  # type: ignore[union-attr]
    ctrl.confirm_fill_permission(allow=True)
    assert ctrl.pending_modal is None
    assert ctrl.feedback.code == "STALE_REVISION"
    assert ctrl.workspace.committed.revision == rev0  # type: ignore[union-attr]
    assert ctrl.workspace.committed.effective_pivots == before  # type: ignore[union-attr]
    assert "過期" in ui_callbacks._feedback_text(ctrl)


def test_fresh_fill_confirm_still_commits_atomically() -> None:
    ctrl = _owner_fill_modal()
    rev0 = ctrl.workspace.committed.revision  # type: ignore[union-attr]
    ctrl.confirm_fill_permission(allow=True)
    assert ctrl.pending_modal is None
    assert ctrl.feedback.status == "SUCCESS"
    assert ctrl.workspace.committed.revision == rev0 + 1  # type: ignore[union-attr]
    eff = ctrl.workspace.committed.effective_pivots  # type: ignore[union-attr]
    assert any(p.date == date(2026, 8, 5) and p.type is PivotType.HIGH for p in eff)
    assert any(
        p.date == date(2026, 8, 19) and p.type is PivotType.LOW and p.source.value == "AUTO_FILL"
        for p in eff
    )


def test_lock_toggle_continues_after_ambiguous_confirm_unlock() -> None:
    ctrl = _seed_unlocked()
    series_id = ctrl.workspace.committed.auto_pivots[0].series_id  # type: ignore[union-attr]
    pivot = ctrl.workspace.committed.effective_pivots[0]  # type: ignore[union-attr]
    ctrl.lock_unlock(pivot.pivot_id, lock=True)
    assert pivot_is_locked(ctrl.workspace.committed, pivot, series_id=series_id)  # type: ignore[union-attr]
    rev0 = ctrl.workspace.committed.revision  # type: ignore[union-attr]
    ctrl.edit_mode = EditMode.LOCK_TOGGLE
    ctrl.pending_modal = PendingModal(
        kind="ambiguous_pivot",
        title="選擇極點",
        body="test",
        payload={
            "candidates": [
                {
                    "pivot_id": pivot.pivot_id,
                    "type": pivot.type.value,
                    "date": pivot.date.isoformat(),
                    "price": pivot.price,
                }
            ],
            "session_id": ctrl.workspace.committed.session_id,  # type: ignore[union-attr]
            "revision": rev0,
        },
    )
    ctrl.select_ambiguous_pivot(pivot.pivot_id)
    assert ctrl.pending_modal is None
    refreshed = next(
        p
        for p in ctrl.workspace.committed.effective_pivots
        if p.pivot_id == pivot.pivot_id  # type: ignore[union-attr]
    )
    assert not pivot_is_locked(ctrl.workspace.committed, refreshed, series_id=series_id)  # type: ignore[union-attr]
    assert ctrl.workspace.committed.revision == rev0 + 1  # type: ignore[union-attr]
    assert ctrl.edit_mode is EditMode.LOCK_TOGGLE


def test_lock_toggle_ambiguous_cancel_keeps_lock() -> None:
    ctrl = _seed_unlocked()
    series_id = ctrl.workspace.committed.auto_pivots[0].series_id  # type: ignore[union-attr]
    pivot = ctrl.workspace.committed.effective_pivots[0]  # type: ignore[union-attr]
    ctrl.lock_unlock(pivot.pivot_id, lock=True)
    rev0 = ctrl.workspace.committed.revision  # type: ignore[union-attr]
    ctrl.edit_mode = EditMode.LOCK_TOGGLE
    ctrl.pending_modal = PendingModal(
        kind="ambiguous_pivot",
        title="選擇極點",
        body="test",
        payload={
            "candidates": [
                {"pivot_id": pivot.pivot_id, "type": "HIGH", "date": "2020-01-01", "price": 1}
            ],
            "session_id": ctrl.workspace.committed.session_id,  # type: ignore[union-attr]
            "revision": rev0,
        },
    )
    ctrl.on_escape()
    assert ctrl.pending_modal is None
    assert ctrl.workspace.committed.revision == rev0  # type: ignore[union-attr]
    locked_pivot = next(
        p
        for p in ctrl.workspace.committed.effective_pivots
        if p.pivot_id == pivot.pivot_id  # type: ignore[union-attr]
    )
    assert pivot_is_locked(ctrl.workspace.committed, locked_pivot, series_id=series_id)  # type: ignore[union-attr]
    assert ctrl.edit_mode is EditMode.LOCK_TOGGLE


def test_lock_toggle_ambiguous_stale_rejects() -> None:
    ctrl = _seed_unlocked()
    series_id = ctrl.workspace.committed.auto_pivots[0].series_id  # type: ignore[union-attr]
    pivot = ctrl.workspace.committed.effective_pivots[0]  # type: ignore[union-attr]
    ctrl.lock_unlock(pivot.pivot_id, lock=True)
    rev0 = ctrl.workspace.committed.revision  # type: ignore[union-attr]
    ctrl.edit_mode = EditMode.LOCK_TOGGLE
    ctrl.pending_modal = PendingModal(
        kind="ambiguous_pivot",
        title="選擇極點",
        body="test",
        payload={
            "candidates": [
                {"pivot_id": pivot.pivot_id, "type": "HIGH", "date": "2020-01-01", "price": 1}
            ],
            "session_id": ctrl.workspace.committed.session_id,  # type: ignore[union-attr]
            "revision": rev0 - 1,
        },
    )
    ctrl.select_ambiguous_pivot(pivot.pivot_id)
    assert ctrl.feedback.code == "STALE_REVISION"
    assert ctrl.workspace.committed.revision == rev0  # type: ignore[union-attr]
    locked_pivot = next(
        p
        for p in ctrl.workspace.committed.effective_pivots
        if p.pivot_id == pivot.pivot_id  # type: ignore[union-attr]
    )
    assert pivot_is_locked(ctrl.workspace.committed, locked_pivot, series_id=series_id)  # type: ignore[union-attr]


def test_lock_toggle_ambiguous_then_undo() -> None:
    ctrl = _seed_unlocked()
    series_id = ctrl.workspace.committed.auto_pivots[0].series_id  # type: ignore[union-attr]
    pivot = ctrl.workspace.committed.effective_pivots[0]  # type: ignore[union-attr]
    ctrl.lock_unlock(pivot.pivot_id, lock=True)
    rev_locked = ctrl.workspace.committed.revision  # type: ignore[union-attr]
    ctrl.edit_mode = EditMode.LOCK_TOGGLE
    ctrl.pending_modal = PendingModal(
        kind="ambiguous_pivot",
        title="選擇極點",
        body="test",
        payload={
            "candidates": [
                {"pivot_id": pivot.pivot_id, "type": "HIGH", "date": "2020-01-01", "price": 1}
            ],
            "session_id": ctrl.workspace.committed.session_id,  # type: ignore[union-attr]
            "revision": rev_locked,
        },
    )
    ctrl.select_ambiguous_pivot(pivot.pivot_id)
    unlocked = next(
        p
        for p in ctrl.workspace.committed.effective_pivots
        if p.pivot_id == pivot.pivot_id  # type: ignore[union-attr]
    )
    assert not pivot_is_locked(ctrl.workspace.committed, unlocked, series_id=series_id)  # type: ignore[union-attr]
    ctrl.undo()
    restored = next(
        p
        for p in ctrl.workspace.committed.effective_pivots
        if p.pivot_id == pivot.pivot_id  # type: ignore[union-attr]
    )
    assert pivot_is_locked(ctrl.workspace.committed, restored, series_id=series_id)  # type: ignore[union-attr]


def test_d1_modal_open_blocks_pair_add_without_overwrite() -> None:
    """ICR-T13A1-D1: pair-add must not replace an open confirmation Modal."""
    ctrl = _owner_fill_modal()
    assert ctrl.workspace is not None
    rev0 = ctrl.workspace.committed.revision
    undo0 = ctrl.gui_state().undo_depth  # type: ignore[union-attr]
    payload0 = dict(ctrl.pending_modal.payload)  # type: ignore[union-attr]
    title0 = ctrl.pending_modal.title  # type: ignore[union-attr]
    eff0 = tuple(ctrl.workspace.committed.effective_pivots)

    ctrl.request_pair_add(date(2026, 9, 1))

    assert ctrl.pending_modal is not None
    assert ctrl.pending_modal.kind == "fill_permission"
    assert ctrl.pending_modal.title == title0
    assert dict(ctrl.pending_modal.payload) == payload0
    assert ctrl.workspace.committed.revision == rev0
    assert ctrl.gui_state().undo_depth == undo0  # type: ignore[union-attr]
    assert ctrl.workspace.committed.effective_pivots == eff0
    assert ctrl.feedback.code == "MODAL_BLOCKS_MUTATION"
    text = ui_callbacks._feedback_text(ctrl)
    assert "確認" in text or "視窗" in text
    assert "MODAL_BLOCKS" not in text


def test_d1_fill_confirm_still_works_after_blocked_pair_add() -> None:
    ctrl = _owner_fill_modal()
    assert ctrl.workspace is not None
    rev0 = ctrl.workspace.committed.revision
    ctrl.request_pair_add(date(2026, 9, 1))
    assert ctrl.pending_modal is not None
    assert ctrl.pending_modal.kind == "fill_permission"
    ctrl.confirm_fill_permission(allow=True)
    assert ctrl.pending_modal is None
    assert ctrl.feedback.status == "SUCCESS"
    assert ctrl.workspace.committed.revision == rev0 + 1
    eff = ctrl.workspace.committed.effective_pivots
    assert any(p.date == date(2026, 8, 5) and p.type is PivotType.HIGH for p in eff)
    assert any(
        p.date == date(2026, 8, 19) and p.type is PivotType.LOW and p.source.value == "AUTO_FILL"
        for p in eff
    )


def test_d1_fill_cancel_then_pair_add_recovers() -> None:
    ctrl = _owner_fill_modal()
    assert ctrl.workspace is not None
    rev0 = ctrl.workspace.committed.revision
    ctrl.request_pair_add(date(2026, 9, 1))
    assert ctrl.pending_modal is not None
    assert ctrl.pending_modal.kind == "fill_permission"
    ctrl.confirm_fill_permission(allow=False)
    assert ctrl.pending_modal is None
    assert ctrl.workspace.committed.revision == rev0
    day = ctrl.snapshot.bars[1].date  # type: ignore[union-attr]
    ctrl.request_pair_add(day)
    assert ctrl.pending_modal is not None
    assert ctrl.pending_modal.kind == "pair_add"
    assert ctrl.pending_modal.payload.get("date") == day.isoformat()
    assert ctrl.workspace.committed.revision == rev0
    ctrl.confirm_pair_add(allow=False)
    assert ctrl.pending_modal is None
    assert ctrl.workspace.committed.revision == rev0
