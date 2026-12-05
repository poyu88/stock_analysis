"""Pivot CSV export factory (M09 / T09; SPEC §8.2).

Exports committed ZigZag Effective pivots as UTF-8 BOM CSV. Does not detect
pivots, apply edits, re-sort, mutate the Session, or write to disk.
"""

from __future__ import annotations

import csv
import io
import re
from dataclasses import dataclass
from datetime import date
from decimal import Decimal

from app.domain.errors import DomainError
from app.domain.models import Pivot, Session

CSV_COLUMN_NAMES: tuple[str, ...] = (
    "ticker",
    "snapshot_id",
    "revision",
    "series_id",
    "method",
    "date",
    "bar_idx",
    "type",
    "price",
    "source",
    "status",
    "confirmed_at_date",
    "window",
    "threshold",
    "algorithm_version",
)

_SAFE_TICKER_RE = re.compile(r"[^A-Za-z0-9._\-]")


@dataclass(frozen=True)
class ExportResult:
    """Immutable pivot CSV export payload (SPEC §8.2.4).

    Attributes:
        csv_bytes: Full CSV document including UTF-8 BOM.
        filename: Safe download basename ``{safe_ticker}_pivots_r{revision}.csv``.
        session_id: Source session identifier.
        revision: Source committed revision.
        row_count: Data row count excluding the header (0 for empty Effective).
    """

    csv_bytes: bytes
    filename: str
    session_id: str
    revision: int
    row_count: int


def _require_session(committed_session: object) -> Session:
    if not isinstance(committed_session, Session):
        raise DomainError(
            code="INVALID_STRUCTURE",
            message="committed_session must be a Session",
            affected=("committed_session",),
            retryable=False,
        )
    return committed_session


def _safe_ticker(ticker: str) -> str:
    """Replace disallowed filename characters with underscores (no deletion)."""
    return _SAFE_TICKER_RE.sub("_", ticker)


def _format_float(value: float) -> str:
    """Return a round-trip capable float string (no display rounding)."""
    return format(value, ".17g")


def _format_optional_int(value: int | None) -> str:
    return "" if value is None else str(value)


def _format_optional_date(value: date | None) -> str:
    if value is None:
        return ""
    return value.isoformat()


def _format_optional_decimal(value: Decimal | None) -> str:
    if value is None:
        return ""
    return format(value, "f")


def _pivot_row(session: Session, pivot: Pivot) -> list[str]:
    return [
        pivot.ticker,
        pivot.snapshot_id,
        str(session.revision),
        pivot.series_id,
        session.config.method.value,
        pivot.date.isoformat(),
        str(pivot.bar_idx),
        pivot.type.value,
        _format_float(pivot.price),
        pivot.source.value,
        pivot.status.value,
        _format_optional_date(pivot.confirmed_at_date),
        _format_optional_int(pivot.window),
        _format_optional_decimal(pivot.threshold),
        pivot.algorithm_version,
    ]


def export_pivots_csv(committed_session: Session) -> ExportResult:
    """Export committed ZigZag Effective pivots to CSV bytes.

    Args:
        committed_session: Application-supplied committed ``Session``. The
            factory reads ``effective_pivots`` in existing structural order and
            does not re-sort, derive, mutate, or persist.

    Returns:
        ``ExportResult`` with UTF-8 BOM CSV, safe filename, and metadata.

    Raises:
        DomainError: If ``committed_session`` is not a ``Session``.
    """
    session = _require_session(committed_session)
    pivots = session.effective_pivots

    buffer = io.StringIO(newline="")
    writer = csv.writer(buffer, lineterminator="\n")
    writer.writerow(CSV_COLUMN_NAMES)
    for pivot in pivots:
        writer.writerow(_pivot_row(session, pivot))

    csv_bytes = ("\ufeff" + buffer.getvalue()).encode("utf-8")
    filename = f"{_safe_ticker(session.active_query.ticker)}_pivots_r{session.revision}.csv"
    return ExportResult(
        csv_bytes=csv_bytes,
        filename=filename,
        session_id=session.session_id,
        revision=session.revision,
        row_count=len(pivots),
    )
