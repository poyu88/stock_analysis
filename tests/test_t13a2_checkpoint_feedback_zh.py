"""T13-A-2 Finding W2-02: checkpoint feedback_text_zh catalog mapping."""

from __future__ import annotations

import json
from pathlib import Path

from app.application.controller import AnalysisController
from app.application.user_messages import feedback_text_zh
from app.ui import callbacks as ui_callbacks


def test_checkpoint_rejected_zh_not_generic_error_fallback() -> None:
    """REJECTED must explain damage/incompat and guide reload (not generic ERROR)."""
    detail = "checkpoint is not valid UTF-8 JSON"
    text = feedback_text_zh(
        status="ERROR",
        code="CHECKPOINT_REJECTED",
        message=f"暫存損毀或不相容，已保留原檔；請開始新分析。（{detail}）",
    )
    assert text is not None
    assert text != "操作未完成，請重試。"
    assert "損毀" in text or "不相容" in text
    assert "保留" in text
    assert "重新載入" in text


def test_checkpoint_rejected_gui_for_corrupt_and_bad_version(tmp_path: Path) -> None:
    """Corrupt and incompatible version share REJECTED; GUI must show contract ZH."""
    corrupt = tmp_path / "corrupt.json"
    corrupt.write_text("{not-json-truncated", encoding="ascii")
    ctrl_c = AnalysisController(checkpoint_path=corrupt)
    assert ctrl_c.try_restore_on_boot() == "rejected"
    gui_c = ui_callbacks._feedback_text(ctrl_c)
    assert gui_c != "操作未完成，請重試。"
    assert "CHECKPOINT_REJECTED" not in gui_c
    assert ("損毀" in gui_c) or ("不相容" in gui_c)
    assert "重新載入" in gui_c

    bad = tmp_path / "bad_version.json"
    bad.write_text(
        json.dumps(
            {
                "format_version": 999,
                "contract_marker": "D05-T13A",
                "written_at": "2026-12-08T00:00:00+00:00",
                "session_id": "uat-bad",
                "revision": 1,
                "zz_threshold": "0.05",
                "le_window": 5,
                "snapshot": {},
                "committed": {},
                "undo_stack": [],
                "reference_pivots": [],
            },
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )
    ctrl_b = AnalysisController(checkpoint_path=bad)
    assert ctrl_b.try_restore_on_boot() == "rejected"
    gui_b = ui_callbacks._feedback_text(ctrl_b)
    assert gui_b != "操作未完成，請重試。"
    assert ("損毀" in gui_b) or ("不相容" in gui_b)
    assert "重新載入" in gui_b
    assert gui_c == gui_b


def test_checkpoint_preserve_failed_zh_not_generic_error() -> None:
    """PRESERVE_FAILED must keep P4 preserve-failure guidance."""
    text = feedback_text_zh(
        status="ERROR",
        code="CHECKPOINT_PRESERVE_FAILED",
        message="無法保留異常暫存檔，未寫入新檔。disk full",
    )
    assert text is not None
    assert text != "操作未完成，請重試。"
    assert "保留" in text
    assert "未寫入" in text or "新檔" in text


def test_checkpoint_restored_zh_not_generic_success() -> None:
    """RESTORED must say session was restored from checkpoint (not bare 操作成功)."""
    text = feedback_text_zh(
        status="SUCCESS",
        code="CHECKPOINT_RESTORED",
        message="已自暫存恢復工作階段。",
    )
    assert text is not None
    assert text != "操作成功。"
    assert "暫存" in text
    assert "恢復" in text


def test_unknown_error_still_uses_generic_fallback() -> None:
    """Uncatalogued ERROR codes keep the generic fallback (scheme A scope)."""
    text = feedback_text_zh(
        status="ERROR",
        code="SOME_UNKNOWN_ENGINE_CODE",
        message="internal detail should not leak",
    )
    assert text == "操作未完成，請重試。"
