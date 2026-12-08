"""Analysis session controller for T13-A-1 Core GUI.

Owns committed SessionWorkspace + snapshot in memory. Reuses editing /
visualization / export factories; does not reimplement engine semantics.
"""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import UTC, date, datetime
from decimal import Decimal
from pathlib import Path
from typing import Any, Literal

import plotly.graph_objects as go

from app.analytics.extrema import detect_local_extrema, make_local_extrema_config
from app.analytics.zigzag import detect_zigzag, make_zigzag_config
from app.application.checkpoint import (
    CheckpointLoadError,
    CheckpointPreserveError,
    CheckpointStaleError,
    default_checkpoint_path,
    load_checkpoint,
    save_checkpoint,
)
from app.application.click import ClickResolution, resolve_graph_click
from app.application.modes import (
    DragTool,
    EditMode,
    apply_a_key,
    apply_d_key,
    apply_escape,
    apply_f_key,
    apply_s_key,
)
from app.application.user_messages import fill_permission_body_zh
from app.domain.errors import DomainError
from app.domain.models import (
    EditCommand,
    EditOperation,
    EditResult,
    EditResultStatus,
    MarketQuery,
    MarketSnapshot,
    Pivot,
    PivotType,
    Session,
)
from app.editing.commands import (
    pivot_is_locked,
    preview_remove_alternatives,
)
from app.editing.workspace import (
    GuiSessionState,
    SessionWorkspace,
    apply_reconfigure,
    apply_reset,
    apply_undo,
    commit_apply_edit,
    gui_session_state,
    make_session_command,
    open_analysis_session,
)
from app.exporting.pivots_csv import ExportResult, export_pivots_csv
from app.market.provider import MarketDataProvider
from app.market.session import calendar_from_official_trading_days
from app.market.yahoo import YahooFinanceAdapter
from app.visualization.kline import KlineClickContext, build_kline_figure

ModalKind = Literal[
    "none",
    "fill_permission",
    "remove_alternatives",
    "pair_add",
    "confirm_reload",
    "confirm_reconfigure",
    "ambiguous_pivot",
]

_FIELD_AFFECTED = frozenset(
    {
        "effective_pivots",
        "fill_eligibility",
        "edit_events",
        "revision",
        "tombstones",
        "allow_fill_keys",
        "pivot_id",
        "expected_revision",
        "date",
        "type",
    }
)


def _blocked_fill_keys(affected: tuple[str, ...] | list[str]) -> tuple[str, ...]:
    """Keep only tombstone-style fill keys from EditResult.affected."""
    keys: list[str] = []
    for item in affected:
        text = str(item)
        if text in _FIELD_AFFECTED:
            continue
        if "|" not in text:
            continue
        keys.append(text)
    return tuple(keys)


@dataclass
class ControllerFeedback:
    """Last operation feedback for the status strip."""

    status: str
    code: str
    message: str


@dataclass
class PendingModal:
    """UI confirmation payload awaiting Owner action."""

    kind: ModalKind
    title: str
    body: str
    payload: dict[str, Any] = field(default_factory=dict)


@dataclass
class AnalysisController:
    """Mutable application façade for Dash callbacks."""

    workspace: SessionWorkspace | None = None
    snapshot: MarketSnapshot | None = None
    reference_pivots: tuple[Pivot, ...] = ()
    edit_mode: EditMode = EditMode.NAVIGATE
    drag_tool: DragTool | None = None
    feedback: ControllerFeedback = field(
        default_factory=lambda: ControllerFeedback("IDLE", "OK", "ready")
    )
    pending_modal: PendingModal | None = None
    zz_threshold: Decimal = Decimal("0.05")
    le_window: int = 5
    network_error: str | None = None
    checkpoint_path: Path | None = None
    persistence_dirty: bool = False
    last_save_error: str | None = None
    restored_from_checkpoint: bool = False

    def gui_state(self) -> GuiSessionState | None:
        """Return GUI session state when a workspace exists."""
        if self.workspace is None:
            return None
        return gui_session_state(self.workspace)

    def resolved_checkpoint_path(self) -> Path:
        """Return injected path or OD-A2-01 default / env override."""
        if self.checkpoint_path is not None:
            return self.checkpoint_path
        return default_checkpoint_path()

    def persistence_status_zh(self) -> str:
        """Traditional Chinese persistence strip fragment."""
        if self.persistence_dirty:
            return "未儲存（寫入失敗，請按「重新儲存」）"
        if self.restored_from_checkpoint and self.workspace is not None:
            return "已自暫存恢復"
        if self.workspace is not None:
            return "已儲存"
        return ""

    def _set_feedback(self, result: EditResult) -> None:
        self.feedback = ControllerFeedback(
            status=result.status.value,
            code=result.code,
            message=result.message,
        )

    def _sync_analysis_params_from_committed(self) -> None:
        """Keep controller analysis helpers aligned with committed Session (N4)."""
        if self.workspace is None:
            return
        config = self.workspace.committed.config
        if config.threshold is not None:
            self.zz_threshold = config.threshold
        if config.window is not None:
            self.le_window = config.window

    def persist_after_success(self, result: EditResult) -> None:
        """P1: persist only after successful substantive commit."""
        if result.status is not EditResultStatus.SUCCESS:
            return
        self._sync_analysis_params_from_committed()
        self._save_checkpoint_now()

    def retry_save(self) -> bool:
        """P3: re-save latest committed without changing revision / undo."""
        self._sync_analysis_params_from_committed()
        return self._save_checkpoint_now()

    def _save_checkpoint_now(self) -> bool:
        if self.workspace is None or self.snapshot is None:
            return False
        self._sync_analysis_params_from_committed()
        path = self.resolved_checkpoint_path()
        try:
            save_checkpoint(
                path,
                workspace=self.workspace,
                snapshot=self.snapshot,
                zz_threshold=self.zz_threshold,
                le_window=self.le_window,
                reference_pivots=self.reference_pivots,
            )
        except CheckpointStaleError as exc:
            self.persistence_dirty = True
            self.last_save_error = str(exc)
            return False
        except CheckpointPreserveError as exc:
            self.persistence_dirty = True
            self.last_save_error = str(exc)
            self.feedback = ControllerFeedback(
                "ERROR",
                "CHECKPOINT_PRESERVE_FAILED",
                f"無法保留異常暫存檔，未寫入新檔。{exc}",
            )
            return False
        except OSError as exc:
            self.persistence_dirty = True
            self.last_save_error = str(exc)
            return False
        self.persistence_dirty = False
        self.last_save_error = None
        return True

    def try_restore_on_boot(self) -> Literal["restored", "empty", "rejected"]:
        """P2 / P4 / OD-A2-05: restore checkpoint or leave empty UI."""
        if self.workspace is not None:
            return "empty"
        path = self.resolved_checkpoint_path()
        if not path.exists():
            return "empty"
        try:
            payload = load_checkpoint(path)
        except CheckpointLoadError as exc:
            self.feedback = ControllerFeedback(
                "ERROR",
                "CHECKPOINT_REJECTED",
                f"暫存損毀或不相容，已保留原檔；請開始新分析。（{exc}）",
            )
            return "rejected"
        self.workspace = payload.workspace
        self.snapshot = payload.snapshot
        self.reference_pivots = payload.reference_pivots
        self.zz_threshold = payload.zz_threshold
        self.le_window = payload.le_window
        self.edit_mode = EditMode.NAVIGATE
        self.drag_tool = None
        self.pending_modal = None
        self.network_error = None
        self.persistence_dirty = False
        self.last_save_error = None
        self.restored_from_checkpoint = True
        self.feedback = ControllerFeedback(
            "SUCCESS",
            "CHECKPOINT_RESTORED",
            "已自暫存恢復工作階段。",
        )
        return "restored"

    def _cmd_id(self, prefix: str) -> str:
        return f"{prefix}-{uuid.uuid4().hex[:12]}"

    def _committed_identity(self) -> dict[str, Any]:
        """Snapshot session_id/revision for Modal confirm binding."""
        assert self.workspace is not None
        return {
            "session_id": self.workspace.committed.session_id,
            "revision": self.workspace.committed.revision,
        }

    def _modal_identity_stale(self, modal: PendingModal) -> bool:
        """True when Modal payload identity is missing or no longer current."""
        if self.workspace is None:
            return True
        sid = modal.payload.get("session_id")
        rev = modal.payload.get("revision")
        if sid is None or rev is None:
            return True
        try:
            rev_i = int(rev)
        except (TypeError, ValueError):
            return True
        return (
            str(sid) != self.workspace.committed.session_id
            or rev_i != self.workspace.committed.revision
        )

    def _block_if_modal_open(self) -> bool:
        """Reject background committed mutations while a Modal awaits confirm."""
        if self.pending_modal is None:
            return False
        self.feedback = ControllerFeedback(
            "NO_OP",
            "MODAL_BLOCKS_MUTATION",
            "請先完成或取消確認視窗後再操作。",
        )
        return True

    def load_market(
        self,
        *,
        ticker: str,
        period: str,
        threshold: Decimal | None = None,
        le_window: int | None = None,
        provider: MarketDataProvider | None = None,
        confirm_discard: bool = False,
    ) -> bool:
        """Fetch market data and open a new analysis session.

        Returns:
            True when a new session was opened; False when blocked pending confirm.
        """
        if self.pending_modal is not None and not confirm_discard and self._block_if_modal_open():
            return False
        if (
            self.workspace is not None
            and gui_session_state(self.workspace).has_user_edits
            and not confirm_discard
        ):
            self.pending_modal = PendingModal(
                kind="confirm_reload",
                title="放棄目前編輯？",
                body=(
                    "載入新查詢會開啟新的工作階段，並清空目前編輯與復原歷史。"
                    "按「確認」繼續；按「取消」維持現狀。"
                ),
                payload={
                    "ticker": ticker,
                    "period": period,
                    "threshold": str(threshold or self.zz_threshold),
                    "le_window": le_window or self.le_window,
                },
            )
            return False

        if threshold is not None:
            self.zz_threshold = threshold
        if le_window is not None:
            self.le_window = le_window

        query = MarketQuery(ticker=ticker.strip(), period=period, interval="1d", auto_adjust=False)
        try:
            snapshot = self._fetch_analysis_snapshot(query, provider=provider)
            config = make_zigzag_config(self.zz_threshold)
            auto = detect_zigzag(snapshot, config)
            le_cfg = make_local_extrema_config(self.le_window)
            le = detect_local_extrema(snapshot, le_cfg)
            session_id = f"sess-{uuid.uuid4().hex[:16]}"
            self.workspace = open_analysis_session(
                session_id=session_id,
                query=query,
                snapshot=snapshot,
                config=config,
                auto_pivots=auto,
            )
            self.snapshot = snapshot
            self.reference_pivots = le
            self.network_error = None
            self.pending_modal = None
            self.edit_mode = EditMode.NAVIGATE
            self.drag_tool = None
            self.restored_from_checkpoint = False
            self.feedback = ControllerFeedback(
                "SUCCESS",
                "OK",
                f"loaded {query.ticker} {query.period} revision=1",
            )
            self._save_checkpoint_now()
            return True
        except DomainError as exc:
            # NFR-05: keep prior committed on network / provider failure.
            self.network_error = f"{exc.code}: {exc.message}"
            self.feedback = ControllerFeedback("ERROR", exc.code, exc.message)
            return False
        except Exception as exc:
            self.network_error = str(exc)
            self.feedback = ControllerFeedback("ERROR", "PROVIDER_ERROR", str(exc))
            return False

    def _fetch_analysis_snapshot(
        self,
        query: MarketQuery,
        *,
        provider: MarketDataProvider | None,
    ) -> MarketSnapshot:
        if provider is not None:
            return provider.fetch_snapshot(query, purpose="analysis")
        adapter = YahooFinanceAdapter()
        probe = MarketDataProvider(adapter, session_calendar=None)
        diagnostic = probe.fetch_snapshot(query, purpose="diagnostic")
        if not diagnostic.bars:
            raise DomainError(
                code="SUCCESS_NO_DATA",
                message="provider returned no bars",
                affected=("bars",),
                retryable=True,
            )
        trading_days = frozenset(bar.date for bar in diagnostic.bars)
        calendar = calendar_from_official_trading_days(
            trading_days,
            source_id="yfinance-diagnostic-trading-days",
            coverage_start=min(trading_days),
            coverage_end=max(trading_days),
        )
        ready = MarketDataProvider(adapter, session_calendar=calendar)
        return ready.fetch_snapshot(query, purpose="analysis")

    def build_figure(self) -> go.Figure:
        """Build Plotly figure from committed state (or empty shell)."""
        if self.workspace is None or self.snapshot is None:
            return build_kline_figure(
                MarketSnapshot(
                    snapshot_id="empty",
                    ticker="NONE",
                    exchange_tz="Asia/Taipei",
                    currency="TWD",
                    provider="none",
                    fetched_at=datetime.now(tz=UTC),
                    actual_start=None,
                    actual_end=None,
                    adjustment_mode="raw",
                    bars=(),
                    quality_flags=("EMPTY",),
                ),
                (),
            )
        committed = self.workspace.committed
        ctx = KlineClickContext(
            session_id=committed.session_id,
            revision=committed.revision,
        )
        series_id = self._series_id()
        locked_ids = frozenset(
            pivot.pivot_id
            for pivot in committed.effective_pivots
            if pivot_is_locked(committed, pivot, series_id=series_id)
        )
        return build_kline_figure(
            self.snapshot,
            committed.effective_pivots,
            auto_pivots=committed.auto_pivots,
            reference_pivots=self.reference_pivots,
            click_context=ctx,
            locked_pivot_ids=locked_ids,
        )

    def pivot_table_rows(self) -> list[dict[str, Any]]:
        """Rows for the Effective pivot table."""
        if self.workspace is None:
            return []
        rows: list[dict[str, Any]] = []
        series_id = self._series_id()
        for pivot in self.workspace.committed.effective_pivots:
            rows.append(
                {
                    "date": pivot.date.isoformat(),
                    "bar_idx": pivot.bar_idx,
                    "type": pivot.type.value,
                    "price": pivot.price,
                    "source": pivot.source.value,
                    "status": pivot.status.value,
                    "pivot_id": pivot.pivot_id,
                    "locked": pivot_is_locked(
                        self.workspace.committed,
                        pivot,
                        series_id=series_id,
                    ),
                }
            )
        return rows

    def export_csv(self) -> ExportResult | None:
        """Export committed Effective pivots via T09 factory."""
        if self.workspace is None:
            return None
        return export_pivots_csv(self.workspace.committed)

    def on_a_key(self) -> None:
        """Handle A hotkey: cycle ADD modes (drag tool unchanged per R2)."""
        self.edit_mode = apply_a_key(self.edit_mode)

    def on_d_key(self) -> None:
        """Handle D hotkey: toggle REMOVE (drag tool unchanged per R2)."""
        self.edit_mode = apply_d_key(self.edit_mode)

    def on_s_key(self) -> None:
        """Handle S hotkey: toggle LOCK_TOGGLE (drag tool unchanged per R2)."""
        self.edit_mode = apply_s_key(self.edit_mode)

    def on_f_key(self) -> None:
        """Handle F hotkey: toggle PAN/ZOOM without clearing edit mode."""
        self.drag_tool = apply_f_key(self.drag_tool)

    def on_escape(self) -> None:
        """Cancel pending modal first; otherwise return to NAVIGATE."""
        if self.pending_modal is not None:
            modal = self.pending_modal
            if modal.kind == "fill_permission":
                self.confirm_fill_permission(allow=False)
                return
            if modal.kind == "pair_add":
                self.confirm_pair_add(allow=False)
                return
            self.pending_modal = None
            self.feedback = ControllerFeedback("NO_OP", "MODAL_CANCELLED", "已取消，狀態未變更。")
            return
        self.edit_mode, self.drag_tool = apply_escape()

    def handle_click(
        self,
        *,
        customdata: object,
        curve_number: int,
        figure: dict[str, Any] | None,
    ) -> ClickResolution | None:
        """Process a graph click according to current modes.

        PAN/ZOOM may be active (R2); normal single-click still edits. Overlay
        hits supply bar identity only for ADD — never overlay pivot/series ids.
        """
        if self.workspace is None or self.snapshot is None:
            return None
        if self.pending_modal is not None:
            self._block_if_modal_open()
            return None
        if self.edit_mode is EditMode.NAVIGATE:
            return None

        resolution = resolve_graph_click(
            customdata=customdata,
            curve_number=curve_number,
            figure=figure,
            effective_pivots=self.workspace.committed.effective_pivots,
            expected_session_id=self.workspace.committed.session_id,
            expected_revision=self.workspace.committed.revision,
        )
        if resolution.status == "ambiguous":
            self.pending_modal = PendingModal(
                kind="ambiguous_pivot",
                title="選擇極點",
                body="同一交易棒有多個極點，請選一個後按確認；取消則不做變更。",
                payload={
                    **self._committed_identity(),
                    "candidates": [
                        {
                            "pivot_id": p.pivot_id,
                            "type": p.type.value,
                            "date": p.date.isoformat(),
                            "price": p.price,
                        }
                        for p in resolution.candidates
                    ],
                },
            )
            return resolution
        if resolution.status != "ok":
            self.feedback = ControllerFeedback("ERROR", resolution.code, resolution.message)
            return resolution

        if self.edit_mode in {EditMode.ADD_HIGH, EditMode.ADD_LOW}:
            if resolution.date is None:
                self.feedback = ControllerFeedback(
                    "ERROR",
                    "INVALID_CLICK",
                    "ADD requires a resolvable trading bar",
                )
                return resolution
            pivot_type = PivotType.HIGH if self.edit_mode is EditMode.ADD_HIGH else PivotType.LOW
            self._apply_add(resolution.date, pivot_type)
            return resolution

        if self.edit_mode is EditMode.REMOVE:
            if resolution.pivot_id is None or resolution.layer != "zz_effective":
                self.feedback = ControllerFeedback(
                    "ERROR",
                    "REMOVE_REQUIRES_PIVOT",
                    "REMOVE mode requires clicking an Effective pivot",
                )
                return resolution
            self._apply_remove(resolution.pivot_id)
            return resolution

        if self.edit_mode is EditMode.LOCK_TOGGLE:
            if resolution.pivot_id is None or resolution.layer != "zz_effective":
                self.feedback = ControllerFeedback(
                    "ERROR",
                    "LOCK_REQUIRES_PIVOT",
                    "LOCK_TOGGLE requires clicking an Effective pivot",
                )
                return resolution
            match = next(
                (
                    p
                    for p in self.workspace.committed.effective_pivots
                    if p.pivot_id == resolution.pivot_id
                ),
                None,
            )
            if match is None:
                self.feedback = ControllerFeedback(
                    "ERROR",
                    "PIVOT_NOT_FOUND",
                    "effective pivot could not be resolved",
                )
                return resolution
            locked = pivot_is_locked(
                self.workspace.committed,
                match,
                series_id=self._series_id(),
            )
            self.lock_unlock(resolution.pivot_id, lock=not locked)
            return resolution
        return resolution

    def _series_id(self) -> str:
        assert self.workspace is not None
        if self.workspace.committed.auto_pivots:
            return self.workspace.committed.auto_pivots[0].series_id
        return self.workspace.committed.effective_pivots[0].series_id

    def _apply_add(
        self, day: date, pivot_type: PivotType, *, allow_fill_keys: tuple[str, ...] = ()
    ) -> None:
        assert self.workspace is not None and self.snapshot is not None
        command = EditCommand(
            command_id=self._cmd_id("add"),
            expected_revision=self.workspace.committed.revision,
            series_id=self._series_id(),
            operation=EditOperation.ADD,
            date=day,
            pivot_id=None,
            type=pivot_type,
            timestamp=datetime.now(tz=UTC),
            allow_fill_keys=allow_fill_keys,
        )
        ws, result = commit_apply_edit(
            self.workspace,
            command,
            self.snapshot,
            expected_session_id=self.workspace.committed.session_id,
        )
        if result.status is EditResultStatus.CONFLICT and result.code == "TOMBSTONE_BLOCKS_FILL":
            keys = _blocked_fill_keys(result.affected)
            self.pending_modal = PendingModal(
                kind="fill_permission",
                title="需要確認補點",
                body=fill_permission_body_zh(
                    snapshot=self.snapshot,
                    add_date=day,
                    add_type=pivot_type,
                    allow_fill_keys=keys,
                ),
                payload={
                    **self._committed_identity(),
                    "date": day.isoformat(),
                    "type": pivot_type.value,
                    "allow_fill_keys": list(keys),
                },
            )
            self._set_feedback(result)
            return
        self.workspace = ws
        self._set_feedback(result)
        self.persist_after_success(result)

    def _apply_remove(self, pivot_id: str) -> None:
        assert self.workspace is not None and self.snapshot is not None
        preview = preview_remove_alternatives(
            self.workspace.committed,
            self.snapshot,
            pivot_id,
        )
        if preview:
            self.pending_modal = PendingModal(
                kind="remove_alternatives",
                title="選擇刪除方式",
                body="此轉折無法直接單點刪除。請選擇一種合法方案後按確認；取消則維持現狀。",
                payload={
                    "pivot_id": pivot_id,
                    "alternatives": [
                        {
                            "kind": alt.kind,
                            "label": alt.label,
                            "pivot_ids": list(alt.pivot_ids),
                            "dates": list(alt.dates),
                            "types": list(alt.types),
                        }
                        for alt in preview
                    ],
                },
            )
            return
        command = EditCommand(
            command_id=self._cmd_id("rm"),
            expected_revision=self.workspace.committed.revision,
            series_id=self._series_id(),
            operation=EditOperation.REMOVE,
            date=None,
            pivot_id=pivot_id,
            type=None,
            timestamp=datetime.now(tz=UTC),
        )
        ws, result = commit_apply_edit(
            self.workspace,
            command,
            self.snapshot,
            expected_session_id=self.workspace.committed.session_id,
        )
        self.workspace = ws
        self._set_feedback(result)
        self.persist_after_success(result)

    def confirm_fill_permission(self, *, allow: bool) -> None:
        """Confirm or cancel Fill Permission modal."""
        modal = self.pending_modal
        self.pending_modal = None
        if not allow or modal is None or modal.kind != "fill_permission":
            self.feedback = ControllerFeedback(
                "NO_OP",
                "MODAL_CANCELLED",
                "已取消，狀態未變更。",
            )
            return
        if self._modal_identity_stale(modal):
            self.feedback = ControllerFeedback(
                "ERROR",
                "STALE_REVISION",
                "畫面資料已過期，請重新操作。",
            )
            return
        day = date.fromisoformat(str(modal.payload["date"]))
        pivot_type = PivotType(str(modal.payload["type"]))
        keys = _blocked_fill_keys(tuple(str(k) for k in modal.payload.get("allow_fill_keys", ())))
        self._apply_add(day, pivot_type, allow_fill_keys=keys)

    def confirm_remove_alternative(self, *, kind: str, pivot_ids: list[str]) -> None:
        """Apply Demotion or Pair REMOVE from preview modal."""
        modal = self.pending_modal
        self.pending_modal = None
        if modal is None or modal.kind != "remove_alternatives":
            return
        assert self.workspace is not None and self.snapshot is not None
        primary = str(modal.payload["pivot_id"])
        if kind == "DEMOTE":
            target = next(
                (p for p in self.workspace.committed.effective_pivots if p.pivot_id == primary),
                None,
            )
            if target is None:
                self.feedback = ControllerFeedback("ERROR", "PIVOT_NOT_FOUND", "pivot gone")
                return
            command = EditCommand(
                command_id=self._cmd_id("demote"),
                expected_revision=self.workspace.committed.revision,
                series_id=self._series_id(),
                operation=EditOperation.DEMOTE,
                date=target.date,
                pivot_id=target.pivot_id,
                type=target.type,
                timestamp=datetime.now(tz=UTC),
            )
        else:
            others = [pid for pid in pivot_ids if pid != primary]
            pair_id = others[0] if others else None
            command = EditCommand(
                command_id=self._cmd_id("pairrm"),
                expected_revision=self.workspace.committed.revision,
                series_id=self._series_id(),
                operation=EditOperation.REMOVE,
                date=None,
                pivot_id=primary,
                type=None,
                timestamp=datetime.now(tz=UTC),
                pair_pivot_id=pair_id,
            )
        ws, result = commit_apply_edit(
            self.workspace,
            command,
            self.snapshot,
            expected_session_id=self.workspace.committed.session_id,
        )
        self.workspace = ws
        self._set_feedback(result)
        self.persist_after_success(result)

    def select_ambiguous_pivot(self, pivot_id: str) -> None:
        """Resolve N5 ambiguity then continue current edit mode."""
        modal = self.pending_modal
        self.pending_modal = None
        if self.workspace is None:
            return
        if modal is None or modal.kind != "ambiguous_pivot":
            return
        if self._modal_identity_stale(modal):
            self.feedback = ControllerFeedback(
                "ERROR",
                "STALE_REVISION",
                "畫面資料已過期，請重新操作。",
            )
            return
        match = next(
            (p for p in self.workspace.committed.effective_pivots if p.pivot_id == pivot_id),
            None,
        )
        if match is None:
            self.feedback = ControllerFeedback("ERROR", "PIVOT_NOT_FOUND", "pivot gone")
            return
        if self.edit_mode is EditMode.REMOVE:
            self._apply_remove(match.pivot_id)
        elif self.edit_mode in {EditMode.ADD_HIGH, EditMode.ADD_LOW}:
            pivot_type = PivotType.HIGH if self.edit_mode is EditMode.ADD_HIGH else PivotType.LOW
            self._apply_add(match.date, pivot_type)
        elif self.edit_mode is EditMode.LOCK_TOGGLE:
            locked = pivot_is_locked(
                self.workspace.committed,
                match,
                series_id=self._series_id(),
            )
            self.lock_unlock(match.pivot_id, lock=not locked)

    def undo(self) -> None:
        """Apply UNDO on the committed workspace."""
        if self.workspace is None:
            return
        if self._block_if_modal_open():
            return
        command = make_session_command(
            command_id=self._cmd_id("undo"),
            revision=self.workspace.committed.revision,
            series_id=self._series_id(),
            operation=EditOperation.UNDO,
        )
        ws, result = apply_undo(
            self.workspace,
            command,
            expected_session_id=self.workspace.committed.session_id,
        )
        self.workspace = ws
        self._set_feedback(result)
        if result.status is EditResultStatus.SUCCESS:
            self._sync_analysis_params_from_committed()
        self.persist_after_success(result)

    def reset(self) -> None:
        """RESET to pure AUTO defaults (same session)."""
        if self.workspace is None or self.snapshot is None:
            return
        if self._block_if_modal_open():
            return
        command = make_session_command(
            command_id=self._cmd_id("reset"),
            revision=self.workspace.committed.revision,
            series_id=self._series_id(),
            operation=EditOperation.RESET,
        )
        ws, result = apply_reset(
            self.workspace,
            command,
            self.snapshot,
            expected_session_id=self.workspace.committed.session_id,
        )
        self.workspace = ws
        self._set_feedback(result)
        self.persist_after_success(result)

    def request_reconfigure(self, threshold: Decimal) -> bool:
        """Ask for confirm when edits exist; otherwise reconfigure immediately."""
        if self.workspace is None:
            return False
        if self._block_if_modal_open():
            return False
        if gui_session_state(self.workspace).has_user_edits:
            self.pending_modal = PendingModal(
                kind="confirm_reconfigure",
                title="確認重新分析？",
                body=(
                    "重新分析會清除目前所有人工編輯、鎖定與補點許可，"
                    "並以新參數重算自動轉折。按「確認」繼續；按「取消」維持現狀。"
                ),
                payload={"threshold": str(threshold)},
            )
            return False
        return self.reconfigure(threshold)

    def reconfigure(self, threshold: Decimal) -> bool:
        """RECONFIGURE with new ZZ threshold (same session_id)."""
        if self.workspace is None or self.snapshot is None:
            return False
        self.pending_modal = None
        new_config = make_zigzag_config(threshold)
        command = make_session_command(
            command_id=self._cmd_id("reconf"),
            revision=self.workspace.committed.revision,
            series_id=self._series_id(),
            operation=EditOperation.RECONFIGURE,
        )
        ws, result = apply_reconfigure(
            self.workspace,
            command,
            self.snapshot,
            new_config,
            expected_session_id=self.workspace.committed.session_id,
        )
        self.workspace = ws
        self._set_feedback(result)
        if result.status is EditResultStatus.SUCCESS:
            # Committed config is authoritative (avoids stale helper after later Undo).
            self._sync_analysis_params_from_committed()
        self.persist_after_success(result)
        return result.status is EditResultStatus.SUCCESS

    def lock_unlock(self, pivot_id: str, *, lock: bool) -> None:
        """LOCK or UNLOCK an effective pivot."""
        if self.workspace is None or self.snapshot is None:
            return
        # Ambiguous/modal confirm paths clear pending_modal before calling here.
        if self.pending_modal is not None and self._block_if_modal_open():
            return
        command = EditCommand(
            command_id=self._cmd_id("lock"),
            expected_revision=self.workspace.committed.revision,
            series_id=self._series_id(),
            operation=EditOperation.LOCK if lock else EditOperation.UNLOCK,
            date=None,
            pivot_id=pivot_id,
            type=None,
            timestamp=datetime.now(tz=UTC),
        )
        ws, result = commit_apply_edit(
            self.workspace,
            command,
            self.snapshot,
            expected_session_id=self.workspace.committed.session_id,
        )
        self.workspace = ws
        self._set_feedback(result)
        self.persist_after_success(result)

    def request_pair_add(self, day: date) -> None:
        """Open Pair ADD confirmation for same-bar HIGH+LOW."""
        if self._block_if_modal_open():
            return
        self.pending_modal = PendingModal(
            kind="pair_add",
            title="確認雙極新增",
            body=(
                f"將於 {day.isoformat()} 同時新增高點與低點。按「確認」執行；按「取消」維持現狀。"
            ),
            payload={"date": day.isoformat()},
        )

    def confirm_pair_add(self, *, allow: bool) -> None:
        """Commit or cancel Explicit Pair ADD."""
        modal = self.pending_modal
        self.pending_modal = None
        if not allow or modal is None or modal.kind != "pair_add":
            self.feedback = ControllerFeedback(
                "NO_OP",
                "MODAL_CANCELLED",
                "已取消，狀態未變更。",
            )
            return
        if self.workspace is None or self.snapshot is None:
            return
        day = date.fromisoformat(str(modal.payload["date"]))
        command = EditCommand(
            command_id=self._cmd_id("pair"),
            expected_revision=self.workspace.committed.revision,
            series_id=self._series_id(),
            operation=EditOperation.PAIR_ADD,
            date=day,
            pivot_id=None,
            type=None,
            timestamp=datetime.now(tz=UTC),
        )
        ws, result = commit_apply_edit(
            self.workspace,
            command,
            self.snapshot,
            expected_session_id=self.workspace.committed.session_id,
        )
        self.workspace = ws
        self._set_feedback(result)
        self.persist_after_success(result)

    def committed_session(self) -> Session | None:
        """Return committed session if present."""
        if self.workspace is None:
            return None
        return self.workspace.committed
