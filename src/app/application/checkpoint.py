"""Local Session Checkpoint persistence (T13-A-2 / SPEC §9.2).

JSON UTF-8 single-file checkpoint with atomic replace. Reuses domain
``domain_to_json`` / ``domain_from_json`` and ``SessionWorkspace``; does not
alter T07 undo semantics.
"""

from __future__ import annotations

import contextlib
import json
import os
import uuid
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import UTC, datetime
from decimal import Decimal
from pathlib import Path
from typing import Any, Literal

from app.domain.contracts import domain_from_json, domain_to_json
from app.domain.errors import DomainError
from app.domain.models import MarketSnapshot, Pivot, Session
from app.editing.workspace import SessionWorkspace

CHECKPOINT_FORMAT_VERSION = 1
CHECKPOINT_CONTRACT_MARKER = "D05-T13A"
CHECKPOINT_ENV_VAR = "STOCK_ANALYSIS_CHECKPOINT_PATH"
_DEFAULT_RELATIVE = Path("data") / "session_checkpoint.json"

RestoreOutcome = Literal["restored", "empty", "rejected"]


class CheckpointLoadError(Exception):
    """Raised when a checkpoint cannot be loaded safely (P4)."""


class CheckpointStaleError(Exception):
    """Raised when a save would overwrite a newer valid checkpoint (P1)."""


class CheckpointPreserveError(Exception):
    """Raised when a corrupt checkpoint cannot be preserved before replace (P4)."""


@dataclass(frozen=True)
class CheckpointPayload:
    """In-memory checkpoint document after successful deserialize."""

    format_version: int
    contract_marker: str
    written_at: str
    workspace: SessionWorkspace
    snapshot: MarketSnapshot
    zz_threshold: Decimal
    le_window: int
    reference_pivots: tuple[Pivot, ...]


def default_checkpoint_path(
    *,
    env: Mapping[str, str] | None = None,
    cwd: Path | None = None,
) -> Path:
    """Resolve canonical checkpoint path (OD-A2-01).

    Env ``STOCK_ANALYSIS_CHECKPOINT_PATH`` overrides. Default is
    ``<cwd>/data/session_checkpoint.json`` (gitignored private data dir).
    """
    environ = os.environ if env is None else env
    override = str(environ.get(CHECKPOINT_ENV_VAR, "")).strip()
    if override:
        return Path(override).expanduser().resolve()
    base = Path.cwd() if cwd is None else cwd
    return (base / _DEFAULT_RELATIVE).resolve()


def serialize_checkpoint(
    *,
    workspace: SessionWorkspace,
    snapshot: MarketSnapshot,
    zz_threshold: Decimal,
    le_window: int,
    reference_pivots: tuple[Pivot, ...],
    written_at: datetime | None = None,
) -> bytes:
    """Serialize workspace + full snapshot to JSON UTF-8 bytes."""
    stamp = written_at if written_at is not None else datetime.now(tz=UTC)
    doc: dict[str, Any] = {
        "format_version": CHECKPOINT_FORMAT_VERSION,
        "contract_marker": CHECKPOINT_CONTRACT_MARKER,
        "written_at": stamp.isoformat(),
        "session_id": workspace.committed.session_id,
        "revision": workspace.committed.revision,
        "zz_threshold": format(zz_threshold, "f"),
        "le_window": le_window,
        "snapshot": domain_to_json(snapshot),
        "committed": domain_to_json(workspace.committed),
        "undo_stack": [domain_to_json(item) for item in workspace.undo_stack],
        "reference_pivots": [domain_to_json(item) for item in reference_pivots],
    }
    return json.dumps(doc, ensure_ascii=False, indent=2).encode("utf-8")


def deserialize_checkpoint(raw: bytes) -> CheckpointPayload:
    """Parse and validate checkpoint bytes (full load or reject)."""
    try:
        text = raw.decode("utf-8")
        doc = json.loads(text)
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise CheckpointLoadError("checkpoint is not valid UTF-8 JSON") from exc
    if not isinstance(doc, dict):
        raise CheckpointLoadError("checkpoint root must be an object")
    try:
        version = int(doc["format_version"])
    except (KeyError, TypeError, ValueError) as exc:
        raise CheckpointLoadError("missing or invalid format_version") from exc
    if version != CHECKPOINT_FORMAT_VERSION:
        raise CheckpointLoadError(
            f"incompatible format_version={version}; expected {CHECKPOINT_FORMAT_VERSION}"
        )
    marker = doc.get("contract_marker")
    if marker != CHECKPOINT_CONTRACT_MARKER:
        raise CheckpointLoadError("incompatible or missing contract_marker")
    try:
        snapshot = domain_from_json(MarketSnapshot, doc["snapshot"])
        committed = domain_from_json(Session, doc["committed"])
        undo_raw = doc.get("undo_stack", [])
        if not isinstance(undo_raw, list):
            raise CheckpointLoadError("undo_stack must be a list")
        undo_sessions = tuple(domain_from_json(Session, item) for item in undo_raw)
        workspace = SessionWorkspace(committed=committed, undo_stack=undo_sessions)
        refs_raw = doc.get("reference_pivots", [])
        if not isinstance(refs_raw, list):
            raise CheckpointLoadError("reference_pivots must be a list")
        reference_pivots = tuple(domain_from_json(Pivot, item) for item in refs_raw)
        zz_threshold = Decimal(str(doc["zz_threshold"]))
        le_window = int(doc["le_window"])
        written_at = str(doc.get("written_at", ""))
    except (KeyError, TypeError, ValueError, DomainError) as exc:
        raise CheckpointLoadError(f"checkpoint payload invalid: {exc}") from exc
    if committed.snapshot_id != snapshot.snapshot_id:
        raise CheckpointLoadError("committed.snapshot_id does not match snapshot")
    return CheckpointPayload(
        format_version=version,
        contract_marker=str(marker),
        written_at=written_at,
        workspace=workspace,
        snapshot=snapshot,
        zz_threshold=zz_threshold,
        le_window=le_window,
        reference_pivots=reference_pivots,
    )


def atomic_write_bytes(path: Path, data: bytes) -> None:
    """Write bytes via temp file + fsync + os.replace (same directory)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp_name = f".{path.name}.{uuid.uuid4().hex}.tmp"
    tmp_path = path.parent / tmp_name
    try:
        with tmp_path.open("wb") as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp_path, path)
    except Exception:
        if tmp_path.exists():
            with contextlib.suppress(OSError):
                tmp_path.unlink()
        raise


def _read_valid_header(path: Path) -> tuple[str, int] | None:
    """Return (session_id, revision) if file is a valid checkpoint; else None."""
    try:
        payload = load_checkpoint(path)
    except CheckpointLoadError:
        return None
    return payload.workspace.committed.session_id, payload.workspace.committed.revision


def _preserve_corrupt(path: Path) -> Path:
    """Rename corrupt canonical aside; raise if preserve fails."""
    stamp = datetime.now(tz=UTC).strftime("%Y%m%dT%H%M%S")
    dest = path.with_name(f"{path.name}.corrupt-{stamp}")
    try:
        os.replace(path, dest)
    except OSError as exc:
        raise CheckpointPreserveError(f"failed to preserve corrupt checkpoint: {exc}") from exc
    return dest


def save_checkpoint(
    path: Path,
    *,
    workspace: SessionWorkspace,
    snapshot: MarketSnapshot,
    zz_threshold: Decimal,
    le_window: int,
    reference_pivots: tuple[Pivot, ...],
) -> None:
    """Atomically save checkpoint; refuse stale overwrite; preserve corrupt first."""
    if path.exists():
        header = _read_valid_header(path)
        if header is None:
            _preserve_corrupt(path)
        else:
            disk_sid, disk_rev = header
            if (
                disk_sid == workspace.committed.session_id
                and disk_rev > workspace.committed.revision
            ):
                raise CheckpointStaleError(
                    f"refuse overwrite: disk revision {disk_rev} > "
                    f"{workspace.committed.revision} for session {disk_sid}"
                )
    raw = serialize_checkpoint(
        workspace=workspace,
        snapshot=snapshot,
        zz_threshold=zz_threshold,
        le_window=le_window,
        reference_pivots=reference_pivots,
    )
    atomic_write_bytes(path, raw)


def load_checkpoint(path: Path) -> CheckpointPayload:
    """Load and validate a checkpoint file (P4: no partial apply)."""
    try:
        raw = path.read_bytes()
    except OSError as exc:
        raise CheckpointLoadError(f"cannot read checkpoint: {exc}") from exc
    return deserialize_checkpoint(raw)
