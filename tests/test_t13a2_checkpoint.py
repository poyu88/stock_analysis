"""T13-A-2 Session Persistence (V06p / SPEC §9.2 P1-P4).

All tests use isolated ``tmp_path`` Checkpoint paths (never Owner live data).
"""

from __future__ import annotations

import json
from dataclasses import replace
from datetime import UTC, date, datetime, timedelta
from decimal import Decimal
from pathlib import Path

import pytest

from app.analytics.zigzag import make_zigzag_config, zigzag_series_id
from app.application.checkpoint import (
    CHECKPOINT_CONTRACT_MARKER,
    CHECKPOINT_FORMAT_VERSION,
    CheckpointLoadError,
    CheckpointStaleError,
    atomic_write_bytes,
    default_checkpoint_path,
    deserialize_checkpoint,
    load_checkpoint,
    save_checkpoint,
    serialize_checkpoint,
)
from app.application.controller import AnalysisController
from app.application.modes import EditMode
from app.domain.contracts import domain_to_json
from app.domain.models import (
    Bar,
    EditCommand,
    EditOperation,
    EditResult,
    EditResultStatus,
    MarketQuery,
    MarketSnapshot,
    Pivot,
    PivotSource,
    PivotStatus,
    PivotType,
)
from app.editing.workspace import SessionWorkspace, commit_apply_edit, open_analysis_session
from app.ui.create_app import create_app
from app.ui.layout import build_layout

THRESHOLD = Decimal("0.05")
ALGO = "zigzag-v1"
SID = "ckpt-session"


def _trading_days(start: date, count: int) -> list[date]:
    days: list[date] = []
    cursor = start
    while len(days) < count:
        if cursor.weekday() < 5:
            days.append(cursor)
        cursor += timedelta(days=1)
    return days


def _snapshot(highs: list[float], lows: list[float]) -> MarketSnapshot:
    days = _trading_days(date(2024, 1, 2), len(highs))
    bars = tuple(
        Bar(
            date=days[i],
            bar_idx=i,
            open=(highs[i] + lows[i]) / 2,
            high=highs[i],
            low=lows[i],
            close=(highs[i] + lows[i]) / 2,
            volume=1000,
        )
        for i in range(len(highs))
    )
    return MarketSnapshot(
        snapshot_id="synthetic-t13a2",
        ticker="2330.TW",
        exchange_tz="Asia/Taipei",
        currency="TWD",
        provider="synthetic",
        fetched_at=datetime(2024, 6, 1, tzinfo=UTC),
        actual_start=bars[0].date,
        actual_end=bars[-1].date,
        adjustment_mode="raw",
        bars=bars,
        quality_flags=("SESSION_VALIDATED",),
    )


def _pivot(
    snap: MarketSnapshot,
    series: str,
    bar_idx: int,
    ptype: PivotType,
    price: float,
) -> Pivot:
    return Pivot(
        pivot_id=f"{snap.snapshot_id}|{series}|{bar_idx}|{ptype.value}",
        ticker=snap.ticker,
        snapshot_id=snap.snapshot_id,
        series_id=series,
        date=snap.bars[bar_idx].date,
        bar_idx=bar_idx,
        type=ptype,
        price=price,
        source=PivotSource.AUTO,
        status=PivotStatus.CONFIRMED,
        confirmed_at_date=snap.bars[bar_idx].date,
        window=None,
        threshold=THRESHOLD,
        algorithm_version=ALGO,
    )


def _seeded(path: Path) -> AnalysisController:
    snap = _snapshot(
        highs=[120.0, 115.0, 110.0, 150.0, 140.0],
        lows=[100.0, 105.0, 90.0, 130.0, 125.0],
    )
    series = zigzag_series_id(snap.ticker, THRESHOLD, ALGO)
    autos = (
        _pivot(snap, series, 0, PivotType.HIGH, 120.0),
        _pivot(snap, series, 2, PivotType.LOW, 90.0),
        _pivot(snap, series, 3, PivotType.HIGH, 150.0),
    )
    ws = open_analysis_session(
        session_id=SID,
        query=MarketQuery(ticker=snap.ticker, period="1y"),
        snapshot=snap,
        config=make_zigzag_config(THRESHOLD),
        auto_pivots=autos,
    )
    return AnalysisController(
        workspace=ws,
        snapshot=snap,
        reference_pivots=(),
        checkpoint_path=path,
        zz_threshold=THRESHOLD,
        le_window=5,
    )


def _commit_add_low(ctrl: AnalysisController) -> None:
    assert ctrl.workspace is not None and ctrl.snapshot is not None
    day = ctrl.snapshot.bars[4].date
    command = EditCommand(
        command_id="add-1",
        expected_revision=ctrl.workspace.committed.revision,
        series_id=ctrl.workspace.committed.auto_pivots[0].series_id,
        operation=EditOperation.ADD,
        date=day,
        pivot_id=None,
        type=PivotType.LOW,
        timestamp=datetime.now(tz=UTC),
    )
    ws, result = commit_apply_edit(
        ctrl.workspace,
        command,
        ctrl.snapshot,
        expected_session_id=ctrl.workspace.committed.session_id,
    )
    assert result.status is EditResultStatus.SUCCESS, result
    ctrl.workspace = ws
    ctrl._set_feedback(result)
    ctrl.persist_after_success(result)


def test_default_path_uses_data_dir_and_env_override(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.delenv("STOCK_ANALYSIS_CHECKPOINT_PATH", raising=False)
    default = default_checkpoint_path(cwd=tmp_path)
    assert default == (tmp_path / "data" / "session_checkpoint.json").resolve()

    override = tmp_path / "iso" / "ckpt.json"
    monkeypatch.setenv("STOCK_ANALYSIS_CHECKPOINT_PATH", str(override))
    assert default_checkpoint_path(cwd=tmp_path) == override.resolve()


def test_round_trip_workspace_snapshot_undo(tmp_path: Path) -> None:
    path = tmp_path / "session_checkpoint.json"
    ctrl = _seeded(path)
    _commit_add_low(ctrl)
    assert path.is_file()
    assert ctrl.workspace is not None
    before_ws = ctrl.workspace
    before_snap = ctrl.snapshot
    assert before_snap is not None
    assert len(before_ws.undo_stack) == 1

    loaded = load_checkpoint(path)
    assert loaded.format_version == CHECKPOINT_FORMAT_VERSION
    assert loaded.contract_marker == CHECKPOINT_CONTRACT_MARKER
    assert domain_to_json(loaded.snapshot) == domain_to_json(before_snap)
    assert domain_to_json(loaded.workspace.committed) == domain_to_json(before_ws.committed)
    assert len(loaded.workspace.undo_stack) == 1
    assert domain_to_json(loaded.workspace.undo_stack[0]) == domain_to_json(before_ws.undo_stack[0])


def test_p1_new_session_writes_checkpoint(tmp_path: Path) -> None:
    path = tmp_path / "session_checkpoint.json"
    ctrl = AnalysisController(checkpoint_path=path)
    snap = _snapshot([110.0, 120.0, 100.0], [90.0, 100.0, 80.0])

    class _Prov:
        def fetch_snapshot(self, query: MarketQuery, purpose: str = "analysis") -> MarketSnapshot:
            _ = query, purpose
            return snap

    ok = ctrl.load_market(ticker="2330.TW", period="1y", provider=_Prov())  # type: ignore[arg-type]
    assert ok is True
    assert path.is_file()
    doc = json.loads(path.read_text(encoding="utf-8"))
    assert doc["session_id"] == ctrl.workspace.committed.session_id  # type: ignore[union-attr]
    assert doc["revision"] == 1


def test_p1_noop_and_modal_cancel_do_not_write(tmp_path: Path) -> None:
    path = tmp_path / "session_checkpoint.json"
    ctrl = _seeded(path)
    assert not path.exists()
    ctrl.on_a_key()
    assert not path.exists()
    ctrl.confirm_fill_permission(allow=False)
    assert not path.exists()


def test_p2_restore_on_boot_navigate_no_extra_undo(tmp_path: Path) -> None:
    path = tmp_path / "session_checkpoint.json"
    ctrl = _seeded(path)
    ctrl.edit_mode = EditMode.ADD_LOW
    _commit_add_low(ctrl)
    rev = ctrl.workspace.committed.revision  # type: ignore[union-attr]
    depth = len(ctrl.workspace.undo_stack)  # type: ignore[union-attr]

    boot = AnalysisController(checkpoint_path=path)
    assert boot.workspace is None
    outcome = boot.try_restore_on_boot()
    assert outcome == "restored"
    assert boot.workspace is not None
    assert boot.edit_mode is EditMode.NAVIGATE
    assert boot.workspace.committed.revision == rev
    assert len(boot.workspace.undo_stack) == depth
    assert boot.restored_from_checkpoint is True
    assert "恢復" in boot.persistence_status_zh()


def test_p2_missing_file_silent_empty(tmp_path: Path) -> None:
    path = tmp_path / "missing.json"
    ctrl = AnalysisController(checkpoint_path=path)
    assert ctrl.try_restore_on_boot() == "empty"
    assert ctrl.workspace is None
    assert ctrl.feedback.code == "OK"


def test_p3_write_failure_keeps_memory_and_retry(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from app.application import checkpoint as ckpt_mod

    path = tmp_path / "session_checkpoint.json"
    ctrl = _seeded(path)
    _commit_add_low(ctrl)
    good = path.read_bytes()
    rev = ctrl.workspace.committed.revision  # type: ignore[union-attr]
    depth = len(ctrl.workspace.undo_stack)  # type: ignore[union-attr]

    real_atomic = ckpt_mod.atomic_write_bytes
    calls = {"n": 0}

    def _boom(target: Path, data: bytes) -> None:
        calls["n"] += 1
        if calls["n"] == 1:
            raise OSError("simulated disk full")
        real_atomic(target, data)

    monkeypatch.setattr(ckpt_mod, "atomic_write_bytes", _boom)
    assert ctrl.workspace is not None
    forced = EditResult(
        status=EditResultStatus.SUCCESS,
        code="OK",
        message="forced",
        affected=(),
        session=ctrl.workspace.committed,
    )
    ctrl.persist_after_success(forced)
    assert ctrl.persistence_dirty is True
    assert "未儲存" in ctrl.persistence_status_zh()
    assert ctrl.workspace.committed.revision == rev
    assert len(ctrl.workspace.undo_stack) == depth
    assert path.read_bytes() == good  # last valid checkpoint untouched

    assert ctrl.retry_save() is True
    assert ctrl.persistence_dirty is False
    assert ctrl.workspace.committed.revision == rev
    assert len(ctrl.workspace.undo_stack) == depth
    loaded = load_checkpoint(path)
    assert loaded.workspace.committed.revision == rev


def test_p4_corrupt_rejected_keeps_file(tmp_path: Path) -> None:
    path = tmp_path / "session_checkpoint.json"
    path.write_text("{not-json", encoding="utf-8")
    original = path.read_bytes()
    with pytest.raises(CheckpointLoadError):
        load_checkpoint(path)
    assert path.read_bytes() == original

    ctrl = AnalysisController(checkpoint_path=path)
    assert ctrl.try_restore_on_boot() == "rejected"
    assert ctrl.workspace is None
    assert path.read_bytes() == original
    assert "損毀" in ctrl.feedback.message or "不相容" in ctrl.feedback.message


def test_p4_bad_version_rejected(tmp_path: Path) -> None:
    path = tmp_path / "session_checkpoint.json"
    ctrl = _seeded(path)
    _commit_add_low(ctrl)
    doc = json.loads(path.read_text(encoding="utf-8"))
    doc["format_version"] = 99
    path.write_text(json.dumps(doc), encoding="utf-8")
    with pytest.raises(CheckpointLoadError):
        load_checkpoint(path)


def test_p4_preserve_corrupt_before_new_write(tmp_path: Path) -> None:
    path = tmp_path / "session_checkpoint.json"
    path.write_text("{broken", encoding="utf-8")
    ctrl = _seeded(path)
    assert ctrl.workspace is not None and ctrl.snapshot is not None
    save_checkpoint(
        path,
        workspace=ctrl.workspace,
        snapshot=ctrl.snapshot,
        zz_threshold=ctrl.zz_threshold,
        le_window=ctrl.le_window,
        reference_pivots=ctrl.reference_pivots,
    )
    preserved = list(tmp_path.glob("session_checkpoint.json.corrupt*"))
    assert preserved, "corrupt original must be preserved"
    assert preserved[0].read_text(encoding="utf-8") == "{broken"
    load_checkpoint(path)


def test_stale_revision_does_not_overwrite_newer(tmp_path: Path) -> None:
    path = tmp_path / "session_checkpoint.json"
    ctrl = _seeded(path)
    _commit_add_low(ctrl)
    assert ctrl.workspace is not None and ctrl.snapshot is not None
    newer_rev = ctrl.workspace.committed.revision
    assert newer_rev >= 2
    older = SessionWorkspace(
        committed=replace(ctrl.workspace.committed, revision=1),
        undo_stack=(),
    )
    with pytest.raises(CheckpointStaleError):
        save_checkpoint(
            path,
            workspace=older,
            snapshot=ctrl.snapshot,
            zz_threshold=ctrl.zz_threshold,
            le_window=ctrl.le_window,
            reference_pivots=(),
        )
    loaded = load_checkpoint(path)
    assert loaded.workspace.committed.revision == newer_rev


def test_atomic_write_no_partial_canonical(tmp_path: Path) -> None:
    path = tmp_path / "session_checkpoint.json"
    atomic_write_bytes(path, b'{"ok": true}')
    assert path.read_bytes() == b'{"ok": true}'
    leftovers = [p for p in tmp_path.iterdir() if p.suffix == ".tmp" or ".tmp" in p.name]
    assert leftovers == []


def test_serialize_is_json_utf8_not_pickle(tmp_path: Path) -> None:
    path = tmp_path / "session_checkpoint.json"
    ctrl = _seeded(path)
    assert ctrl.workspace is not None and ctrl.snapshot is not None
    raw = serialize_checkpoint(
        workspace=ctrl.workspace,
        snapshot=ctrl.snapshot,
        zz_threshold=ctrl.zz_threshold,
        le_window=ctrl.le_window,
        reference_pivots=(),
    )
    text = raw.decode("utf-8")
    doc = json.loads(text)
    assert doc["format_version"] == 1
    assert "bars" in doc["snapshot"]
    assert len(doc["snapshot"]["bars"]) == len(ctrl.snapshot.bars)
    payload = deserialize_checkpoint(raw)
    assert payload.workspace.committed.session_id == SID


def test_round_trip_full_30_undo_stack(tmp_path: Path) -> None:
    """V06p: Checkpoint restores the full external Undo stack bound (≤30)."""
    path = tmp_path / "session_checkpoint.json"
    ctrl = _seeded(path)
    assert ctrl.workspace is not None and ctrl.snapshot is not None
    base = ctrl.workspace.committed
    stack = tuple(replace(base, revision=1, history=()) for _ in range(30))
    workspace = SessionWorkspace(committed=replace(base, revision=31), undo_stack=stack)
    save_checkpoint(
        path,
        workspace=workspace,
        snapshot=ctrl.snapshot,
        zz_threshold=ctrl.zz_threshold,
        le_window=ctrl.le_window,
        reference_pivots=(),
    )
    loaded = load_checkpoint(path)
    assert len(loaded.workspace.undo_stack) == 30
    assert loaded.workspace.committed.revision == 31
    assert all(snap.history == () for snap in loaded.workspace.undo_stack)


def test_layout_has_resave_button() -> None:
    tree = build_layout()
    rendered = str(tree)
    assert "重新儲存" in rendered
    assert "resave-btn" in rendered


def test_create_app_restores_from_isolated_path(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    path = tmp_path / "session_checkpoint.json"
    ctrl = _seeded(path)
    _commit_add_low(ctrl)
    monkeypatch.setenv("STOCK_ANALYSIS_CHECKPOINT_PATH", str(path))
    app = create_app()
    restored = app.analysis_controller  # type: ignore[attr-defined]
    assert restored.workspace is not None
    assert restored.restored_from_checkpoint is True
    assert restored.edit_mode is EditMode.NAVIGATE


def test_n4_undo_reconfigure_syncs_threshold_through_persist_restore(
    tmp_path: Path,
) -> None:
    """5%→6%→Undo→save→boot: controller + committed threshold + pivots agree."""
    path = tmp_path / "session_checkpoint.json"
    ctrl = _seeded(path)
    assert ctrl.workspace is not None
    before_series = ctrl.workspace.committed.auto_pivots[0].series_id
    assert ctrl.zz_threshold == THRESHOLD
    assert ctrl.workspace.committed.config.threshold == THRESHOLD

    new_thr = Decimal("0.06")
    assert ctrl.reconfigure(new_thr) is True
    assert ctrl.zz_threshold == new_thr
    assert ctrl.workspace.committed.config.threshold == new_thr
    after_series = ctrl.workspace.committed.auto_pivots[0].series_id
    assert after_series != before_series

    ctrl.undo()
    assert ctrl.workspace is not None
    assert ctrl.workspace.committed.config.threshold == THRESHOLD
    assert ctrl.zz_threshold == THRESHOLD
    assert ctrl.workspace.committed.auto_pivots[0].series_id == before_series
    assert path.is_file()

    boot = AnalysisController(checkpoint_path=path)
    assert boot.try_restore_on_boot() == "restored"
    assert boot.workspace is not None
    assert boot.zz_threshold == THRESHOLD
    assert boot.workspace.committed.config.threshold == THRESHOLD
    assert boot.workspace.committed.auto_pivots[0].series_id == before_series
    assert domain_to_json(boot.workspace.committed.effective_pivots) == domain_to_json(
        ctrl.workspace.committed.effective_pivots
    )


def test_n4_failed_reconfigure_does_not_pollute_controller_threshold(
    tmp_path: Path,
) -> None:
    """Failed RECONFIGURE must not change controller helpers or committed config."""
    path = tmp_path / "session_checkpoint.json"
    ctrl = _seeded(path)
    assert ctrl.workspace is not None
    before_thr = ctrl.zz_threshold
    before_cfg = ctrl.workspace.committed.config.threshold
    before_rev = ctrl.workspace.committed.revision
    snap = ctrl.snapshot
    ctrl.snapshot = None
    assert ctrl.reconfigure(Decimal("0.06")) is False
    assert ctrl.zz_threshold == before_thr
    assert ctrl.workspace.committed.config.threshold == before_cfg
    assert ctrl.workspace.committed.revision == before_rev
    ctrl.snapshot = snap
    assert ctrl.reconfigure(Decimal("0.06")) is True
    assert ctrl.zz_threshold == Decimal("0.06")
    ctrl.undo()
    assert ctrl.zz_threshold == before_thr
    assert ctrl.workspace.committed.config.threshold == before_cfg
