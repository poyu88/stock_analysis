"""T09 pivot CSV export factory tests (FR-07 / SPEC §8.2; synthetic only).

Browser download remains T13-A. This suite does not claim full V07 PASS.
"""

from __future__ import annotations

import csv
import io
from datetime import date
from decimal import Decimal

import pytest

from app.domain.errors import DomainError
from app.domain.models import (
    AnalysisConfig,
    AnalysisMethod,
    MarketQuery,
    Pivot,
    PivotSource,
    PivotStatus,
    PivotType,
    Session,
)
from app.exporting.pivots_csv import (
    CSV_COLUMN_NAMES,
    ExportResult,
    export_pivots_csv,
)

_THRESHOLD = Decimal("0.05")
_ALGORITHM = "zigzag-v1"
_SERIES = "2330.TW|ZIGZAG|t0.05|zigzag-v1"


def _config() -> AnalysisConfig:
    return AnalysisConfig(
        method=AnalysisMethod.ZIGZAG,
        window=None,
        threshold=_THRESHOLD,
        override_ranges=(),
        algorithm_version=_ALGORITHM,
    )


def _pivot(
    *,
    bar_idx: int,
    day: date,
    pivot_type: PivotType,
    price: float,
    source: PivotSource = PivotSource.AUTO,
    status: PivotStatus | None = None,
    ticker: str = "2330.TW",
    snapshot_id: str = "snap-t09",
    series_id: str = _SERIES,
    confirmed_at_date: date | None = date(2024, 1, 10),
    window: int | None = None,
    threshold: Decimal | None = _THRESHOLD,
) -> Pivot:
    resolved_status = status
    if resolved_status is None:
        resolved_status = (
            PivotStatus.MANUAL
            if source in {PivotSource.MANUAL, PivotSource.AUTO_FILL}
            else PivotStatus.CONFIRMED
        )
    return Pivot(
        pivot_id=f"{snapshot_id}|{series_id}|{bar_idx}|{pivot_type.value}",
        ticker=ticker,
        snapshot_id=snapshot_id,
        series_id=series_id,
        date=day,
        bar_idx=bar_idx,
        type=pivot_type,
        price=price,
        source=source,
        status=resolved_status,
        confirmed_at_date=(
            None if source in {PivotSource.MANUAL, PivotSource.AUTO_FILL} else confirmed_at_date
        ),
        window=window,
        threshold=threshold,
        algorithm_version=_ALGORITHM,
    )


def _session(
    effective: tuple[Pivot, ...],
    *,
    auto: tuple[Pivot, ...] | None = None,
    ticker: str = "2330.TW",
    revision: int = 3,
    session_id: str = "sess-t09",
    snapshot_id: str = "snap-t09",
    tombstones: tuple[str, ...] = (),
) -> Session:
    return Session(
        session_id=session_id,
        active_query=MarketQuery(ticker=ticker, period="1y"),
        snapshot_id=snapshot_id,
        config=_config(),
        auto_pivots=auto if auto is not None else effective,
        edit_events=(),
        tombstones=tombstones,
        effective_pivots=effective,
        history=(),
        revision=revision,
    )


def _decode_rows(csv_bytes: bytes) -> tuple[list[str], list[list[str]]]:
    assert csv_bytes.startswith(b"\xef\xbb\xbf")
    text = csv_bytes.decode("utf-8-sig")
    reader = csv.reader(io.StringIO(text))
    rows = list(reader)
    assert rows
    return rows[0], rows[1:]


def test_empty_effective_exports_header_only_with_bom() -> None:
    result = export_pivots_csv(_session(()))
    assert isinstance(result, ExportResult)
    assert result.row_count == 0
    assert result.revision == 3
    assert result.session_id == "sess-t09"
    assert result.filename == "2330.TW_pivots_r3.csv"
    header, rows = _decode_rows(result.csv_bytes)
    assert header == list(CSV_COLUMN_NAMES)
    assert rows == []


def test_single_row_roundtrip_fields_and_precision() -> None:
    price = 123.45678901234567
    pivot = _pivot(
        bar_idx=2,
        day=date(2024, 1, 4),
        pivot_type=PivotType.HIGH,
        price=price,
        source=PivotSource.MANUAL,
        status=PivotStatus.MANUAL,
        confirmed_at_date=None,
        threshold=None,
    )
    result = export_pivots_csv(_session((pivot,), revision=2))
    assert result.row_count == 1
    header, rows = _decode_rows(result.csv_bytes)
    assert header == list(CSV_COLUMN_NAMES)
    assert len(rows) == 1
    row = dict(zip(header, rows[0], strict=True))
    assert row["ticker"] == "2330.TW"
    assert row["snapshot_id"] == "snap-t09"
    assert row["revision"] == "2"
    assert row["series_id"] == _SERIES
    assert row["method"] == "ZIGZAG"
    assert row["date"] == "2024-01-04"
    assert row["bar_idx"] == "2"
    assert row["type"] == "HIGH"
    assert float(row["price"]) == price
    assert row["price"] == format(price, ".17g")
    assert row["source"] == "MANUAL"
    assert row["status"] == "MANUAL"
    assert row["confirmed_at_date"] == ""
    assert row["window"] == ""
    assert row["threshold"] == ""
    assert row["algorithm_version"] == _ALGORITHM


def test_same_bar_dual_prev_high_orders_low_then_high() -> None:
    """C06: previous HIGH → same-bar LOW, HIGH; export must not re-sort."""
    anchor = _pivot(
        bar_idx=0,
        day=date(2024, 1, 2),
        pivot_type=PivotType.HIGH,
        price=120.0,
    )
    low = _pivot(
        bar_idx=3,
        day=date(2024, 1, 5),
        pivot_type=PivotType.LOW,
        price=90.0,
        source=PivotSource.MANUAL,
    )
    high = _pivot(
        bar_idx=3,
        day=date(2024, 1, 5),
        pivot_type=PivotType.HIGH,
        price=130.0,
        source=PivotSource.MANUAL,
    )
    effective = (anchor, low, high)
    result = export_pivots_csv(_session(effective))
    _, rows = _decode_rows(result.csv_bytes)
    types = [row[list(CSV_COLUMN_NAMES).index("type")] for row in rows]
    bar_idxs = [row[list(CSV_COLUMN_NAMES).index("bar_idx")] for row in rows]
    assert types == ["HIGH", "LOW", "HIGH"]
    assert bar_idxs == ["0", "3", "3"]


def test_same_bar_dual_prev_low_orders_high_then_low() -> None:
    """C06: previous LOW → same-bar HIGH, LOW; export must not re-sort."""
    anchor = _pivot(
        bar_idx=0,
        day=date(2024, 1, 2),
        pivot_type=PivotType.LOW,
        price=90.0,
    )
    high = _pivot(
        bar_idx=3,
        day=date(2024, 1, 5),
        pivot_type=PivotType.HIGH,
        price=130.0,
        source=PivotSource.MANUAL,
    )
    low = _pivot(
        bar_idx=3,
        day=date(2024, 1, 5),
        pivot_type=PivotType.LOW,
        price=95.0,
        source=PivotSource.MANUAL,
    )
    effective = (anchor, high, low)
    result = export_pivots_csv(_session(effective))
    _, rows = _decode_rows(result.csv_bytes)
    types = [row[list(CSV_COLUMN_NAMES).index("type")] for row in rows]
    assert types == ["LOW", "HIGH", "LOW"]


def test_export_excludes_auto_only_and_tombstoned_points() -> None:
    kept = _pivot(
        bar_idx=0,
        day=date(2024, 1, 2),
        pivot_type=PivotType.HIGH,
        price=120.0,
    )
    removed = _pivot(
        bar_idx=2,
        day=date(2024, 1, 4),
        pivot_type=PivotType.LOW,
        price=90.0,
    )
    auto_only = _pivot(
        bar_idx=4,
        day=date(2024, 1, 8),
        pivot_type=PivotType.HIGH,
        price=150.0,
    )
    tombstone = f"{_SERIES}|2024-01-04|LOW"
    session = _session(
        (kept,),
        auto=(kept, removed, auto_only),
        tombstones=(tombstone,),
    )
    result = export_pivots_csv(session)
    assert result.row_count == 1
    _, rows = _decode_rows(result.csv_bytes)
    assert len(rows) == 1
    assert rows[0][list(CSV_COLUMN_NAMES).index("bar_idx")] == "0"
    assert "2024-01-04" not in {row[list(CSV_COLUMN_NAMES).index("date")] for row in rows}
    assert "2024-01-08" not in {row[list(CSV_COLUMN_NAMES).index("date")] for row in rows}


def test_filename_sanitizes_non_safe_chars_without_changing_csv_ticker() -> None:
    raw_ticker = "^TWII/測試"
    pivot = _pivot(
        bar_idx=0,
        day=date(2024, 1, 2),
        pivot_type=PivotType.HIGH,
        price=100.0,
        ticker=raw_ticker,
    )
    session = _session((pivot,), ticker=raw_ticker, revision=7)
    result = export_pivots_csv(session)
    # '^' '/' and CJK → '_'; then template inserts '_pivots_'.
    assert result.filename == "_TWII____pivots_r7.csv"
    assert result.filename.endswith("_pivots_r7.csv")
    assert "/" not in result.filename
    assert "\\" not in result.filename
    assert "^" not in result.filename
    _, rows = _decode_rows(result.csv_bytes)
    assert rows[0][0] == raw_ticker


def test_repeated_export_is_byte_identical() -> None:
    pivots = (
        _pivot(bar_idx=0, day=date(2024, 1, 2), pivot_type=PivotType.HIGH, price=120.0),
        _pivot(bar_idx=2, day=date(2024, 1, 4), pivot_type=PivotType.LOW, price=90.0),
    )
    session = _session(pivots, revision=5)
    first = export_pivots_csv(session)
    second = export_pivots_csv(session)
    assert first.csv_bytes == second.csv_bytes
    assert first.filename == second.filename
    assert first.row_count == second.row_count == 2


def test_export_does_not_mutate_session() -> None:
    pivots = (
        _pivot(bar_idx=0, day=date(2024, 1, 2), pivot_type=PivotType.HIGH, price=120.0),
        _pivot(bar_idx=1, day=date(2024, 1, 3), pivot_type=PivotType.LOW, price=90.0),
    )
    session = _session(pivots)
    before = session.effective_pivots
    export_pivots_csv(session)
    assert session.effective_pivots is before
    assert session.effective_pivots == before


def test_illegal_input_raises_domain_error() -> None:
    with pytest.raises(DomainError) as exc_info:
        export_pivots_csv(None)  # type: ignore[arg-type]
    assert exc_info.value.code in {"INVALID_STRUCTURE", "INVALID_VALUE"}
    assert "session" in exc_info.value.affected or "committed_session" in exc_info.value.affected
