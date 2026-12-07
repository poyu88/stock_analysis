"""Tool-mode transitions for T13-A GUI (SPEC §9.1)."""

from __future__ import annotations

from enum import StrEnum


class EditMode(StrEnum):
    """Persistent edit tool (does not auto-exit on SUCCESS/NO_OP/CONFLICT)."""

    NAVIGATE = "NAVIGATE"
    ADD_HIGH = "ADD_HIGH"
    ADD_LOW = "ADD_LOW"
    REMOVE = "REMOVE"
    LOCK_TOGGLE = "LOCK_TOGGLE"


class DragTool(StrEnum):
    """Graph drag tool; separate from edit mode (SPEC §9.1 R2)."""

    PAN = "PAN"
    ZOOM = "ZOOM"


def apply_a_key(edit_mode: EditMode) -> EditMode:
    """Cycle ADD HIGH → ADD LOW → NAVIGATE → ADD HIGH."""
    if edit_mode is EditMode.ADD_HIGH:
        return EditMode.ADD_LOW
    if edit_mode is EditMode.ADD_LOW:
        return EditMode.NAVIGATE
    return EditMode.ADD_HIGH


def apply_d_key(edit_mode: EditMode) -> EditMode:
    """Toggle REMOVE ↔ NAVIGATE; other modes cut directly into REMOVE."""
    if edit_mode is EditMode.REMOVE:
        return EditMode.NAVIGATE
    return EditMode.REMOVE


def apply_s_key(edit_mode: EditMode) -> EditMode:
    """Toggle LOCK_TOGGLE ↔ NAVIGATE; other modes cut into LOCK_TOGGLE."""
    if edit_mode is EditMode.LOCK_TOGGLE:
        return EditMode.NAVIGATE
    return EditMode.LOCK_TOGGLE


def apply_f_key(drag_tool: DragTool | None) -> DragTool:
    """Toggle PAN ↔ ZOOM; first press enters PAN."""
    if drag_tool is DragTool.PAN:
        return DragTool.ZOOM
    if drag_tool is DragTool.ZOOM:
        return DragTool.PAN
    return DragTool.PAN


def apply_escape() -> tuple[EditMode, DragTool | None]:
    """Return to NAVIGATE and clear drag tool."""
    return EditMode.NAVIGATE, None
