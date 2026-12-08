"""T13-A-3 V07-UI same-revision integration (chart / table / CSV).

Synthetic fixtures only. Proves Application surfaces share one committed
revision after Core edits and after Checkpoint restore. Does not claim
formal browser UAT or mother VP-005 PASS.
"""

from __future__ import annotations

import csv
import io
from datetime import UTC, date, datetime, timedelta
from decimal import Decimal
from pathlib import Path
from typing import Any

from app.analytics.zigzag import make_zigzag_config, zigzag_series_id
from app.application.controller import AnalysisController
from app.application.modes import EditMode
from app.domain.models import (
    Bar,
    MarketQuery,
    MarketSnapshot,
    Pivot,
    PivotSource,
    PivotStatus,
    PivotType,
)
from app.editing.workspace import open_analysis_session
from app.ui.create_app import create_app

THRESHOLD = Decimal("0.05")
ALGO = "zigzag-v1"
SID = "t13a3-session"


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
        snapshot_id="synthetic-t13a3",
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


def _seeded_controller(*, checkpoint_path: Path | None = None) -> AnalysisController:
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
        checkpoint_path=checkpoint_path,
    )


def _figure_revisions(fig: Any) -> set[int]:
    revisions: set[int] = set()
    for trace in fig.data:
        customdata = getattr(trace, "customdata", None)
        if not customdata:
            continue
        for cell in customdata:
            if isinstance(cell, dict) and "revision" in cell:
                revisions.add(int(cell["revision"]))
    return revisions


def _csv_rows(csv_bytes: bytes) -> tuple[list[str], list[dict[str, str]]]:
    text = csv_bytes.decode("utf-8-sig")
    reader = csv.DictReader(io.StringIO(text))
    assert reader.fieldnames is not None
    rows = list(reader)
    return list(reader.fieldnames), rows


def _assert_same_revision_surfaces(ctrl: AnalysisController) -> int:
    assert ctrl.workspace is not None
    committed_rev = ctrl.workspace.committed.revision
    gui = ctrl.gui_state()
    assert gui is not None
    assert gui.revision == committed_rev
    assert gui.session_id == ctrl.workspace.committed.session_id

    fig = ctrl.build_figure()
    fig_revs = _figure_revisions(fig)
    assert fig_revs == {committed_rev}, fig_revs

    rows = ctrl.pivot_table_rows()
    table_ids = {str(row["pivot_id"]) for row in rows}
    effective_ids = {p.pivot_id for p in ctrl.workspace.committed.effective_pivots}
    assert table_ids == effective_ids

    export = ctrl.export_csv()
    assert export is not None
    assert export.revision == committed_rev
    assert export.session_id == gui.session_id
    assert export.row_count == len(rows)
    assert f"_pivots_r{committed_rev}.csv" in export.filename

    _header, csv_rows = _csv_rows(export.csv_bytes)
    assert len(csv_rows) == len(rows)
    csv_revs = {int(row["revision"]) for row in csv_rows}
    assert csv_revs == {committed_rev}
    csv_keys = {(row["date"], row["type"], row["bar_idx"]) for row in csv_rows}
    table_keys = {(str(row["date"]), str(row["type"]), str(row["bar_idx"])) for row in rows}
    assert csv_keys == table_keys
    return committed_rev


def test_chart_table_csv_share_revision_after_edit() -> None:
    ctrl = _seeded_controller()
    before = _assert_same_revision_surfaces(ctrl)

    ctrl.edit_mode = EditMode.ADD_LOW
    day = ctrl.snapshot.bars[4].date  # type: ignore[union-attr]
    ctrl.handle_click(
        customdata={
            "target": "bar",
            "session_id": SID,
            "revision": before,
            "snapshot_id": "synthetic-t13a3",
            "date": day.isoformat(),
            "bar_idx": 4,
        },
        curve_number=0,
        figure={"data": [{"name": "ohlc"}, {"name": "zz_effective"}]},
    )
    assert ctrl.feedback.status == "SUCCESS", ctrl.feedback
    after = _assert_same_revision_surfaces(ctrl)
    assert after == before + 1


def test_same_revision_survives_checkpoint_round_trip(tmp_path: Path) -> None:
    path = tmp_path / "session_checkpoint.json"
    ctrl = _seeded_controller(checkpoint_path=path)
    before = _assert_same_revision_surfaces(ctrl)

    ctrl.edit_mode = EditMode.ADD_LOW
    day = ctrl.snapshot.bars[4].date  # type: ignore[union-attr]
    ctrl.handle_click(
        customdata={
            "target": "bar",
            "session_id": SID,
            "revision": before,
            "snapshot_id": "synthetic-t13a3",
            "date": day.isoformat(),
            "bar_idx": 4,
        },
        curve_number=0,
        figure={"data": [{"name": "ohlc"}, {"name": "zz_effective"}]},
    )
    assert ctrl.feedback.status == "SUCCESS", ctrl.feedback
    edited = _assert_same_revision_surfaces(ctrl)
    assert path.is_file()

    restored = AnalysisController(checkpoint_path=path)
    assert restored.try_restore_on_boot() == "restored"
    assert restored.workspace is not None
    assert restored.workspace.committed.revision == edited
    _assert_same_revision_surfaces(restored)


def test_create_app_wiring_exposes_export_path() -> None:
    app = create_app()
    assert hasattr(app, "analysis_controller")
    assert app.layout is not None
