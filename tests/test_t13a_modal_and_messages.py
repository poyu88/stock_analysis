"""T13-A-1 confirmation modal, fill commit, and Traditional Chinese UX."""

from __future__ import annotations

from datetime import date
from decimal import Decimal

from dash import html

from app.application.controller import AnalysisController
from app.application.modes import EditMode
from app.domain.models import PivotType
from app.editing import make_tombstone_key, pivot_is_locked
from app.ui import callbacks as ui_callbacks
from app.ui.layout import build_layout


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


def _owner_tombstone_blocks_fill_setup() -> AnalysisController:
    """Owner case: tombstone 2026-08-19 LOW@2335 then ADD HIGH needs fill permission."""
    ctrl = _seed_unlocked()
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
    return ctrl


def test_layout_has_centered_modal_overlay() -> None:
    layout = build_layout()
    raw = str(layout)
    assert "sa-modal-overlay" in raw
    assert "modal-panel" in raw


def test_fill_permission_payload_uses_blocked_keys_not_field_names() -> None:
    ctrl = _owner_tombstone_blocks_fill_setup()
    before = [
        (p.date, p.type, p.price, p.source)
        for p in ctrl.workspace.committed.effective_pivots  # type: ignore[union-attr]
    ]
    rev0 = ctrl.workspace.committed.revision  # type: ignore[union-attr]
    ctrl.edit_mode = EditMode.ADD_HIGH
    ctrl._apply_add(date(2026, 8, 5), PivotType.HIGH)
    assert ctrl.feedback.code == "TOMBSTONE_BLOCKS_FILL"
    assert ctrl.pending_modal is not None
    assert ctrl.pending_modal.kind == "fill_permission"
    keys = ctrl.pending_modal.payload["allow_fill_keys"]
    assert keys
    assert all("|" in str(k) for k in keys)
    assert all(k not in {"effective_pivots", "fill_eligibility"} for k in keys)
    assert any("2026-08-19" in str(k) and str(k).endswith("|LOW") for k in keys)
    assert "2335" in ctrl.pending_modal.body or "低點" in ctrl.pending_modal.body
    assert "TOMBSTONE" not in ctrl.pending_modal.body
    assert "effective_pivots" not in ctrl.pending_modal.body
    # conflict must not mutate committed
    after = [
        (p.date, p.type, p.price, p.source)
        for p in ctrl.workspace.committed.effective_pivots  # type: ignore[union-attr]
    ]
    assert after == before
    assert ctrl.workspace.committed.revision == rev0  # type: ignore[union-attr]


def test_confirm_fill_permission_atomically_adds_and_fills() -> None:
    ctrl = _owner_tombstone_blocks_fill_setup()
    rev0 = ctrl.workspace.committed.revision  # type: ignore[union-attr]
    depth0 = ctrl.gui_state().undo_depth  # type: ignore[union-attr]
    ctrl.edit_mode = EditMode.ADD_HIGH
    ctrl._apply_add(date(2026, 8, 5), PivotType.HIGH)
    assert ctrl.pending_modal is not None
    ctrl.confirm_fill_permission(allow=True)
    assert ctrl.pending_modal is None
    assert ctrl.feedback.status == "SUCCESS"
    assert ctrl.workspace.committed.revision == rev0 + 1  # type: ignore[union-attr]
    assert ctrl.gui_state().can_undo is True  # type: ignore[union-attr]
    assert ctrl.gui_state().undo_depth >= depth0  # type: ignore[union-attr]
    eff = ctrl.workspace.committed.effective_pivots  # type: ignore[union-attr]
    assert any(p.date == date(2026, 8, 5) and p.type is PivotType.HIGH for p in eff)
    assert any(
        p.date == date(2026, 8, 19) and p.type is PivotType.LOW and p.source.value == "AUTO_FILL"
        for p in eff
    )


def test_cancel_fill_permission_keeps_committed_unchanged() -> None:
    ctrl = _owner_tombstone_blocks_fill_setup()
    rev0 = ctrl.workspace.committed.revision  # type: ignore[union-attr]
    before = tuple(ctrl.workspace.committed.effective_pivots)  # type: ignore[union-attr]
    ctrl._apply_add(date(2026, 8, 5), PivotType.HIGH)
    ctrl.confirm_fill_permission(allow=False)
    assert ctrl.pending_modal is None
    assert ctrl.workspace.committed.revision == rev0  # type: ignore[union-attr]
    assert ctrl.workspace.committed.effective_pivots == before  # type: ignore[union-attr]
    assert "取消" in ui_callbacks._feedback_text(ctrl)


def test_modal_view_single_confirm_has_no_dropdown_options() -> None:
    ctrl = _owner_tombstone_blocks_fill_setup()
    ctrl._apply_add(date(2026, 8, 5), PivotType.HIGH)
    title, body, options = ui_callbacks._modal_view(ctrl)
    assert title
    assert "2026-08-19" in body
    assert options == []


def test_selected_pivot_label_is_human_readable_not_raw_id() -> None:
    ctrl = _seed_unlocked()
    pivot = ctrl.workspace.committed.effective_pivots[0]  # type: ignore[union-attr]
    table = ui_callbacks._pivot_table(ctrl, selected_pivot_id=pivot.pivot_id)
    label = next(
        child
        for child in table.children
        if isinstance(child, html.Div) and "目前選定極點：" in str(child.children)
    )
    label_text = str(label.children)
    assert pivot.pivot_id not in label_text
    assert pivot.date.isoformat() in label_text
    assert "高點" in label_text or "低點" in label_text
    assert "鎖定" in label_text


def test_feedback_hides_engine_codes_and_uses_chinese() -> None:
    ctrl = AnalysisController()
    ctrl.feedback.status = "CONFLICT"
    ctrl.feedback.code = "TOMBSTONE_BLOCKS_FILL"
    ctrl.feedback.message = "ADD rejected (TOMBSTONE_BLOCKS_FILL); blocked=[2026-08-19 LOW@2335]"
    text = ui_callbacks._feedback_text(ctrl)
    assert "TOMBSTONE_BLOCKS_FILL" not in text
    assert "ADD rejected" not in text
    assert "補" in text or "刪除" in text or "確認" in text


def test_escape_cancels_modal_without_clearing_edit_mode() -> None:
    ctrl = _owner_tombstone_blocks_fill_setup()
    ctrl.edit_mode = EditMode.ADD_HIGH
    ctrl._apply_add(date(2026, 8, 5), PivotType.HIGH)
    assert ctrl.pending_modal is not None
    ctrl.on_escape()
    assert ctrl.pending_modal is None
    assert ctrl.edit_mode is EditMode.ADD_HIGH


def test_modal_overlay_helper_visible_when_pending() -> None:
    ctrl = _owner_tombstone_blocks_fill_setup()
    hidden = ui_callbacks._modal_overlay_style(ctrl)
    assert hidden.get("display") == "none"
    ctrl._apply_add(date(2026, 8, 5), PivotType.HIGH)
    shown = ui_callbacks._modal_overlay_style(ctrl)
    assert shown.get("display") == "flex"
    assert isinstance(ui_callbacks._modal_panel(ctrl), html.Div)
