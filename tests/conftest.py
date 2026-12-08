"""Shared pytest fixtures."""

from __future__ import annotations

from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def repo_root() -> Path:
    """Return repository root path."""
    return REPO_ROOT


@pytest.fixture(autouse=True)
def _isolate_session_checkpoint(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    """Force all tests onto an isolated Checkpoint path (SPEC §9.2 測試隔離)."""
    isolated = tmp_path / "isolated_session_checkpoint.json"
    monkeypatch.setenv("STOCK_ANALYSIS_CHECKPOINT_PATH", str(isolated))
