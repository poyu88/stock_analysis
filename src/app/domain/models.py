"""Shared domain data models for stock analysis (M01 / T02).

Field names and constraints follow ``docs/spec/SPEC.md`` §2.
Business policies D01-D07 remain unapproved unless Owner decides otherwise.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from datetime import date as Date
from datetime import datetime
from decimal import Decimal
from enum import Enum, StrEnum
from typing import TypeVar

from app.domain.errors import DomainError

E = TypeVar("E", bound=Enum)

_THRESHOLD_MIN = Decimal("0.005")  # 0.5%
_THRESHOLD_MAX = Decimal("0.30")  # 30%
_SESSION_HISTORY_MAX = 30


class AnalysisMethod(StrEnum):
    """Pivot analysis method identifiers."""

    LOCAL_EXTREMA = "LOCAL_EXTREMA"
    ZIGZAG = "ZIGZAG"
    HYBRID = "HYBRID"


class PivotType(StrEnum):
    """High or low pivot marker."""

    HIGH = "HIGH"
    LOW = "LOW"


class PivotSource(StrEnum):
    """Provenance of a pivot point."""

    AUTO = "AUTO"
    MANUAL = "MANUAL"
    AUTO_FILL = "AUTO_FILL"
    LOCAL_OVERRIDE = "LOCAL_OVERRIDE"


class PivotStatus(StrEnum):
    """Confirmation state of a pivot."""

    CONFIRMED = "CONFIRMED"
    PROVISIONAL = "PROVISIONAL"
    MANUAL = "MANUAL"


class EditOperation(StrEnum):
    """Manual edit command operations (structure only; engines are later tasks)."""

    ADD = "ADD"
    PAIR_ADD = "PAIR_ADD"
    REMOVE = "REMOVE"
    LOCK = "LOCK"
    UNLOCK = "UNLOCK"
    DEMOTE = "DEMOTE"
    UNDO = "UNDO"
    RESET = "RESET"
    RECONFIGURE = "RECONFIGURE"


class EditResultStatus(StrEnum):
    """Outcome of ``apply_edit`` (T06-A / D03-T06-A)."""

    SUCCESS = "SUCCESS"
    NO_OP = "NO_OP"
    CONFLICT = "CONFLICT"
    ERROR = "ERROR"


class TradeSide(StrEnum):
    """Trade direction."""

    BUY = "BUY"
    SELL = "SELL"


class CostMethod(StrEnum):
    """Representable cost-method labels from SPEC discussion.

    Presence in this enum means the label may appear in data structures.
    It does **not** mean Owner has approved the method for formal PnL (D01).
    """

    MOVING_AVERAGE_GROSS = "MOVING_AVERAGE_GROSS"
    FIFO = "FIFO"


def _require_non_empty_str(value: str, field_name: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise DomainError(
            code="INVALID_VALUE",
            message=f"{field_name} must be a non-empty string",
            affected=(field_name,),
            retryable=False,
        )
    return value.strip()


def _require_finite_positive_float(value: float, field_name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise DomainError(
            code="INVALID_VALUE",
            message=f"{field_name} must be a finite positive number",
            affected=(field_name,),
            retryable=False,
        )
    number = float(value)
    if not math.isfinite(number) or number <= 0:
        raise DomainError(
            code="INVALID_VALUE",
            message=f"{field_name} must be a finite positive number",
            affected=(field_name,),
            retryable=False,
        )
    return number


def _require_finite_float(value: float, field_name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise DomainError(
            code="INVALID_VALUE",
            message=f"{field_name} must be a finite number",
            affected=(field_name,),
            retryable=False,
        )
    number = float(value)
    if not math.isfinite(number):
        raise DomainError(
            code="INVALID_VALUE",
            message=f"{field_name} must be a finite number",
            affected=(field_name,),
            retryable=False,
        )
    return number


def _require_non_negative_int(value: int, field_name: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise DomainError(
            code="INVALID_VALUE",
            message=f"{field_name} must be a non-negative integer",
            affected=(field_name,),
            retryable=False,
        )
    return value


def _require_positive_int(value: int, field_name: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
        raise DomainError(
            code="INVALID_VALUE",
            message=f"{field_name} must be a positive integer",
            affected=(field_name,),
            retryable=False,
        )
    return value


def _require_decimal_non_negative(value: Decimal, field_name: str) -> Decimal:
    if not isinstance(value, Decimal):
        raise DomainError(
            code="INVALID_VALUE",
            message=f"{field_name} must be Decimal",
            affected=(field_name,),
            retryable=False,
        )
    if not value.is_finite() or value < 0:
        raise DomainError(
            code="INVALID_VALUE",
            message=f"{field_name} must be a finite non-negative Decimal",
            affected=(field_name,),
            retryable=False,
        )
    return value


def _require_decimal_positive(value: Decimal, field_name: str) -> Decimal:
    if not isinstance(value, Decimal):
        raise DomainError(
            code="INVALID_VALUE",
            message=f"{field_name} must be Decimal",
            affected=(field_name,),
            retryable=False,
        )
    if not value.is_finite() or value <= 0:
        raise DomainError(
            code="INVALID_VALUE",
            message=f"{field_name} must be a finite positive Decimal",
            affected=(field_name,),
            retryable=False,
        )
    return value


def _coerce_enum(enum_cls: type[E], value: object, field_name: str) -> E:
    if isinstance(value, enum_cls):
        return value
    if isinstance(value, str):
        try:
            return enum_cls(value)
        except ValueError as exc:
            raise DomainError(
                code="INVALID_ENUM",
                message=f"invalid {field_name}: {value!r}",
                affected=(field_name,),
                retryable=False,
            ) from exc
    raise DomainError(
        code="INVALID_ENUM",
        message=f"invalid {field_name}: {value!r}",
        affected=(field_name,),
        retryable=False,
    )


def _require_date(value: Date, field_name: str) -> Date:
    if not isinstance(value, Date) or isinstance(value, datetime):
        raise DomainError(
            code="INVALID_DATE",
            message=f"{field_name} must be a datetime.date",
            affected=(field_name,),
            retryable=False,
        )
    return value


def _require_datetime_utc(value: datetime, field_name: str) -> datetime:
    if not isinstance(value, datetime):
        raise DomainError(
            code="INVALID_DATE",
            message=f"{field_name} must be a datetime",
            affected=(field_name,),
            retryable=False,
        )
    if value.tzinfo is None:
        raise DomainError(
            code="INVALID_DATE",
            message=f"{field_name} must be timezone-aware (UTC expected)",
            affected=(field_name,),
            retryable=False,
        )
    return value


@dataclass(frozen=True)
class MarketQuery:
    """Market data query parameters."""

    ticker: str
    period: str
    interval: str = "1d"
    auto_adjust: bool = False

    def __post_init__(self) -> None:
        """Validate query fields."""
        object.__setattr__(self, "ticker", _require_non_empty_str(self.ticker, "ticker"))
        object.__setattr__(self, "period", _require_non_empty_str(self.period, "period"))
        object.__setattr__(self, "interval", _require_non_empty_str(self.interval, "interval"))
        if not isinstance(self.auto_adjust, bool):
            raise DomainError(
                code="INVALID_VALUE",
                message="auto_adjust must be bool",
                affected=("auto_adjust",),
                retryable=False,
            )


@dataclass(frozen=True)
class Bar:
    """Single OHLCV trading bar (volume optional)."""

    date: Date
    bar_idx: int
    open: float
    high: float
    low: float
    close: float
    volume: int | None = None

    def __post_init__(self) -> None:
        """Validate OHLC bounds and indices."""
        _require_date(self.date, "date")
        _require_non_negative_int(self.bar_idx, "bar_idx")
        open_ = _require_finite_positive_float(self.open, "open")
        high = _require_finite_positive_float(self.high, "high")
        low = _require_finite_positive_float(self.low, "low")
        close = _require_finite_positive_float(self.close, "close")
        object.__setattr__(self, "open", open_)
        object.__setattr__(self, "high", high)
        object.__setattr__(self, "low", low)
        object.__setattr__(self, "close", close)
        if not (low <= open_ <= high and low <= close <= high):
            raise DomainError(
                code="INVALID_OHLC",
                message="OHLC must satisfy low <= open/close <= high",
                affected=("open", "high", "low", "close"),
                retryable=False,
            )
        if self.volume is not None:
            _require_non_negative_int(self.volume, "volume")


@dataclass(frozen=True)
class OverrideRange:
    """Hybrid ZigZag local override window (structure only; P1 engine later)."""

    start: Date
    end: Date
    threshold: Decimal

    def __post_init__(self) -> None:
        """Validate inclusive date range and ratio threshold."""
        _require_date(self.start, "start")
        _require_date(self.end, "end")
        if self.end < self.start:
            raise DomainError(
                code="INVALID_STRUCTURE",
                message="override range end must be on or after start",
                affected=("start", "end"),
                retryable=False,
            )
        threshold = self.threshold
        if not isinstance(threshold, Decimal) or not threshold.is_finite():
            raise DomainError(
                code="INVALID_VALUE",
                message="override threshold must be a finite Decimal ratio",
                affected=("threshold",),
                retryable=False,
            )
        if threshold < _THRESHOLD_MIN or threshold > _THRESHOLD_MAX:
            raise DomainError(
                code="INVALID_VALUE",
                message="override threshold must be within 0.005-0.30 inclusive",
                affected=("threshold",),
                retryable=False,
            )


@dataclass(frozen=True)
class AnalysisConfig:
    """Analysis method configuration for a pivot series."""

    method: AnalysisMethod
    window: int | None
    threshold: Decimal | None
    override_ranges: tuple[OverrideRange, ...]
    algorithm_version: str

    def __post_init__(self) -> None:
        """Validate method-specific parameters and threshold units."""
        method = _coerce_enum(AnalysisMethod, self.method, "method")
        object.__setattr__(self, "method", method)
        object.__setattr__(
            self,
            "algorithm_version",
            _require_non_empty_str(self.algorithm_version, "algorithm_version"),
        )
        if not isinstance(self.override_ranges, tuple):
            raise DomainError(
                code="INVALID_STRUCTURE",
                message="override_ranges must be a tuple",
                affected=("override_ranges",),
                retryable=False,
            )
        if method is AnalysisMethod.LOCAL_EXTREMA:
            if self.window is None:
                raise DomainError(
                    code="INVALID_STRUCTURE",
                    message="LOCAL_EXTREMA requires window",
                    affected=("window",),
                    retryable=False,
                )
            _require_positive_int(self.window, "window")
            if self.threshold is not None:
                raise DomainError(
                    code="INVALID_STRUCTURE",
                    message="LOCAL_EXTREMA must not set ZigZag threshold",
                    affected=("threshold",),
                    retryable=False,
                )
        elif method is AnalysisMethod.ZIGZAG:
            if self.threshold is None:
                raise DomainError(
                    code="INVALID_STRUCTURE",
                    message="ZIGZAG requires threshold",
                    affected=("threshold",),
                    retryable=False,
                )
            self._validate_threshold(self.threshold)
            if self.window is not None:
                raise DomainError(
                    code="INVALID_STRUCTURE",
                    message="ZIGZAG must not set local-extrema window",
                    affected=("window",),
                    retryable=False,
                )
        else:  # HYBRID
            if self.threshold is None:
                raise DomainError(
                    code="INVALID_STRUCTURE",
                    message="HYBRID requires main threshold",
                    affected=("threshold",),
                    retryable=False,
                )
            self._validate_threshold(self.threshold)
            if self.window is not None:
                _require_positive_int(self.window, "window")

    @staticmethod
    def _validate_threshold(threshold: Decimal) -> None:
        if not isinstance(threshold, Decimal) or not threshold.is_finite():
            raise DomainError(
                code="INVALID_VALUE",
                message="threshold must be a finite Decimal ratio",
                affected=("threshold",),
                retryable=False,
            )
        if threshold < _THRESHOLD_MIN or threshold > _THRESHOLD_MAX:
            raise DomainError(
                code="INVALID_VALUE",
                message="threshold must be within 0.005-0.30 inclusive (internal ratio)",
                affected=("threshold",),
                retryable=False,
            )


@dataclass(frozen=True)
class MarketSnapshot:
    """Validated market snapshot metadata and bars.

    ``snapshot_id`` is an opaque identifier supplied by later market tasks.
    This module does not invent content-hash protocols.
    """

    snapshot_id: str
    ticker: str
    exchange_tz: str
    currency: str
    provider: str
    fetched_at: datetime
    actual_start: Date | None
    actual_end: Date | None
    adjustment_mode: str
    bars: tuple[Bar, ...]
    quality_flags: tuple[str, ...]

    def __post_init__(self) -> None:
        """Validate snapshot identity, range semantics, and bar collection."""
        object.__setattr__(
            self,
            "snapshot_id",
            _require_non_empty_str(self.snapshot_id, "snapshot_id"),
        )
        object.__setattr__(self, "ticker", _require_non_empty_str(self.ticker, "ticker"))
        object.__setattr__(
            self,
            "exchange_tz",
            _require_non_empty_str(self.exchange_tz, "exchange_tz"),
        )
        object.__setattr__(self, "currency", _require_non_empty_str(self.currency, "currency"))
        object.__setattr__(self, "provider", _require_non_empty_str(self.provider, "provider"))
        object.__setattr__(
            self,
            "adjustment_mode",
            _require_non_empty_str(self.adjustment_mode, "adjustment_mode"),
        )
        _require_datetime_utc(self.fetched_at, "fetched_at")
        if not isinstance(self.bars, tuple):
            raise DomainError(
                code="INVALID_STRUCTURE",
                message="bars must be a tuple",
                affected=("bars",),
                retryable=False,
            )
        if not isinstance(self.quality_flags, tuple):
            raise DomainError(
                code="INVALID_STRUCTURE",
                message="quality_flags must be a tuple",
                affected=("quality_flags",),
                retryable=False,
            )
        if self.bars:
            if self.actual_start is None or self.actual_end is None:
                raise DomainError(
                    code="INVALID_STRUCTURE",
                    message="non-empty bars require actual_start and actual_end",
                    affected=("actual_start", "actual_end"),
                    retryable=False,
                )
            _require_date(self.actual_start, "actual_start")
            _require_date(self.actual_end, "actual_end")
            if self.actual_end < self.actual_start:
                raise DomainError(
                    code="INVALID_STRUCTURE",
                    message="actual_end must be on or after actual_start",
                    affected=("actual_start", "actual_end"),
                    retryable=False,
                )
            first = self.bars[0]
            if first.bar_idx != 0:
                raise DomainError(
                    code="INVALID_STRUCTURE",
                    message="bars must start at bar_idx 0",
                    affected=("bars",),
                    retryable=False,
                )
            prev_date = first.date
            for expected_idx, bar in enumerate(self.bars):
                if bar.bar_idx != expected_idx:
                    raise DomainError(
                        code="INVALID_STRUCTURE",
                        message="bars must have contiguous bar_idx 0..n-1",
                        affected=("bars",),
                        retryable=False,
                    )
                if expected_idx > 0 and bar.date <= prev_date:
                    raise DomainError(
                        code="INVALID_STRUCTURE",
                        message="bars dates must be strictly increasing and unique",
                        affected=("bars",),
                        retryable=False,
                    )
                prev_date = bar.date
            if self.actual_start != self.bars[0].date or self.actual_end != self.bars[-1].date:
                raise DomainError(
                    code="INVALID_STRUCTURE",
                    message="actual_start/actual_end must match first/last bar date",
                    affected=("actual_start", "actual_end", "bars"),
                    retryable=False,
                )
        else:
            if self.actual_start is not None or self.actual_end is not None:
                raise DomainError(
                    code="INVALID_STRUCTURE",
                    message="empty bars must not invent actual_start/actual_end",
                    affected=("actual_start", "actual_end"),
                    retryable=False,
                )


@dataclass(frozen=True)
class Pivot:
    """Single high/low pivot annotation."""

    pivot_id: str
    ticker: str
    snapshot_id: str
    series_id: str
    date: Date
    bar_idx: int
    type: PivotType
    price: float
    source: PivotSource
    status: PivotStatus
    confirmed_at_date: Date | None
    window: int | None
    threshold: Decimal | None
    algorithm_version: str

    def __post_init__(self) -> None:
        """Validate pivot identifiers, enums, and optional parameters."""
        object.__setattr__(self, "pivot_id", _require_non_empty_str(self.pivot_id, "pivot_id"))
        object.__setattr__(self, "ticker", _require_non_empty_str(self.ticker, "ticker"))
        object.__setattr__(
            self,
            "snapshot_id",
            _require_non_empty_str(self.snapshot_id, "snapshot_id"),
        )
        object.__setattr__(self, "series_id", _require_non_empty_str(self.series_id, "series_id"))
        object.__setattr__(
            self,
            "algorithm_version",
            _require_non_empty_str(self.algorithm_version, "algorithm_version"),
        )
        _require_date(self.date, "date")
        _require_non_negative_int(self.bar_idx, "bar_idx")
        object.__setattr__(self, "type", _coerce_enum(PivotType, self.type, "type"))
        object.__setattr__(self, "source", _coerce_enum(PivotSource, self.source, "source"))
        object.__setattr__(self, "status", _coerce_enum(PivotStatus, self.status, "status"))
        object.__setattr__(self, "price", _require_finite_positive_float(self.price, "price"))
        if self.confirmed_at_date is not None:
            _require_date(self.confirmed_at_date, "confirmed_at_date")
        if self.window is not None:
            _require_positive_int(self.window, "window")
        if self.threshold is not None:
            AnalysisConfig._validate_threshold(self.threshold)


@dataclass(frozen=True)
class EditCommand:
    """Manual edit intent (T06-B Lock/Fill/Demote/Pair evolution)."""

    command_id: str
    expected_revision: int
    series_id: str
    operation: EditOperation
    date: Date | None
    pivot_id: str | None
    type: PivotType | None
    timestamp: datetime
    allow_fill_keys: tuple[str, ...] = ()
    pair_pivot_id: str | None = None

    def __post_init__(self) -> None:
        """Validate operation-specific required fields."""
        object.__setattr__(
            self,
            "command_id",
            _require_non_empty_str(self.command_id, "command_id"),
        )
        object.__setattr__(self, "series_id", _require_non_empty_str(self.series_id, "series_id"))
        _require_non_negative_int(self.expected_revision, "expected_revision")
        operation = _coerce_enum(EditOperation, self.operation, "operation")
        object.__setattr__(self, "operation", operation)
        _require_datetime_utc(self.timestamp, "timestamp")
        if self.type is not None:
            object.__setattr__(self, "type", _coerce_enum(PivotType, self.type, "type"))
        if not isinstance(self.allow_fill_keys, tuple):
            raise DomainError(
                code="INVALID_STRUCTURE",
                message="allow_fill_keys must be a tuple",
                affected=("allow_fill_keys",),
                retryable=False,
            )
        object.__setattr__(
            self,
            "allow_fill_keys",
            tuple(
                _require_non_empty_str(str(item), "allow_fill_keys")
                for item in self.allow_fill_keys
            ),
        )
        if self.pair_pivot_id is not None:
            object.__setattr__(
                self,
                "pair_pivot_id",
                _require_non_empty_str(str(self.pair_pivot_id), "pair_pivot_id"),
            )
        if operation is EditOperation.ADD:
            if self.date is None or self.type is None:
                raise DomainError(
                    code="INVALID_STRUCTURE",
                    message="ADD requires date and type",
                    affected=("date", "type"),
                    retryable=False,
                )
            _require_date(self.date, "date")
            if self.pair_pivot_id is not None:
                raise DomainError(
                    code="INVALID_STRUCTURE",
                    message="ADD must not set pair_pivot_id",
                    affected=("pair_pivot_id",),
                    retryable=False,
                )
        elif operation is EditOperation.PAIR_ADD:
            if self.date is None:
                raise DomainError(
                    code="INVALID_STRUCTURE",
                    message="PAIR_ADD requires date",
                    affected=("date",),
                    retryable=False,
                )
            _require_date(self.date, "date")
            if self.type is not None:
                raise DomainError(
                    code="INVALID_STRUCTURE",
                    message="PAIR_ADD must not set type (implies HIGH and LOW)",
                    affected=("type",),
                    retryable=False,
                )
            if self.pivot_id is not None:
                raise DomainError(
                    code="INVALID_STRUCTURE",
                    message="PAIR_ADD must not set pivot_id",
                    affected=("pivot_id",),
                    retryable=False,
                )
            if self.pair_pivot_id is not None:
                raise DomainError(
                    code="INVALID_STRUCTURE",
                    message="PAIR_ADD must not set pair_pivot_id",
                    affected=("pair_pivot_id",),
                    retryable=False,
                )
        elif operation in {
            EditOperation.REMOVE,
            EditOperation.LOCK,
            EditOperation.UNLOCK,
            EditOperation.DEMOTE,
        }:
            if self.pivot_id is None or not str(self.pivot_id).strip():
                raise DomainError(
                    code="INVALID_STRUCTURE",
                    message=f"{operation.value} requires pivot_id",
                    affected=("pivot_id",),
                    retryable=False,
                )
            object.__setattr__(
                self,
                "pivot_id",
                _require_non_empty_str(str(self.pivot_id), "pivot_id"),
            )
            if operation is EditOperation.DEMOTE:
                if self.date is None or self.type is None:
                    raise DomainError(
                        code="INVALID_STRUCTURE",
                        message="DEMOTE requires date and type for replay",
                        affected=("date", "type"),
                        retryable=False,
                    )
                _require_date(self.date, "date")
                if self.pair_pivot_id is not None:
                    raise DomainError(
                        code="INVALID_STRUCTURE",
                        message="DEMOTE must not set pair_pivot_id",
                        affected=("pair_pivot_id",),
                        retryable=False,
                    )
            if operation is not EditOperation.REMOVE and self.pair_pivot_id is not None:
                raise DomainError(
                    code="INVALID_STRUCTURE",
                    message=f"{operation.value} must not set pair_pivot_id",
                    affected=("pair_pivot_id",),
                    retryable=False,
                )
            if (
                operation is EditOperation.REMOVE
                and self.pair_pivot_id is not None
                and self.pair_pivot_id == self.pivot_id
            ):
                raise DomainError(
                    code="INVALID_STRUCTURE",
                    message="pair_pivot_id must differ from pivot_id",
                    affected=("pair_pivot_id",),
                    retryable=False,
                )
        elif self.date is not None:
            _require_date(self.date, "date")


@dataclass(frozen=True)
class Session:
    """In-memory committed analysis state (undo stack is external; see T07)."""

    session_id: str
    active_query: MarketQuery
    snapshot_id: str
    config: AnalysisConfig
    auto_pivots: tuple[Pivot, ...]
    edit_events: tuple[EditCommand, ...]
    tombstones: tuple[str, ...]
    effective_pivots: tuple[Pivot, ...]
    history: tuple[int, ...]
    revision: int
    trade_batch_id: str | None = None
    unlocked_keys: tuple[str, ...] = ()
    locked_keys: tuple[str, ...] = ()
    fill_eligibility: tuple[str, ...] = ()

    def __post_init__(self) -> None:
        """Validate session identity, collections, and history structural bound."""
        object.__setattr__(
            self,
            "session_id",
            _require_non_empty_str(self.session_id, "session_id"),
        )
        if not isinstance(self.active_query, MarketQuery):
            raise DomainError(
                code="INVALID_STRUCTURE",
                message="active_query must be MarketQuery",
                affected=("active_query",),
                retryable=False,
            )
        if not isinstance(self.config, AnalysisConfig):
            raise DomainError(
                code="INVALID_STRUCTURE",
                message="config must be AnalysisConfig",
                affected=("config",),
                retryable=False,
            )
        object.__setattr__(
            self,
            "snapshot_id",
            _require_non_empty_str(self.snapshot_id, "snapshot_id"),
        )
        _require_non_negative_int(self.revision, "revision")
        for name in (
            "auto_pivots",
            "edit_events",
            "tombstones",
            "effective_pivots",
            "history",
            "unlocked_keys",
            "locked_keys",
            "fill_eligibility",
        ):
            value = getattr(self, name)
            if not isinstance(value, tuple):
                raise DomainError(
                    code="INVALID_STRUCTURE",
                    message=f"{name} must be a tuple",
                    affected=(name,),
                    retryable=False,
                )
        if len(self.history) > _SESSION_HISTORY_MAX:
            raise DomainError(
                code="INVALID_STRUCTURE",
                message=f"history length must be <= {_SESSION_HISTORY_MAX}",
                affected=("history",),
                retryable=False,
            )
        for item in self.history:
            if isinstance(item, bool) or not isinstance(item, int) or item < 0:
                raise DomainError(
                    code="INVALID_STRUCTURE",
                    message="history entries must be non-negative revision markers",
                    affected=("history",),
                    retryable=False,
                )
        if self.trade_batch_id is not None:
            object.__setattr__(
                self,
                "trade_batch_id",
                _require_non_empty_str(self.trade_batch_id, "trade_batch_id"),
            )


@dataclass(frozen=True)
class EditResult:
    """Immutable outcome of a single ``apply_edit`` attempt (T06-A).

    Fields ``code`` / ``message`` / ``affected`` align with ``DomainError``
    so callers do not need a parallel error taxonomy. ``session`` is a
    candidate snapshot only when ``status`` is ``SUCCESS``; history commit
    remains T07.
    """

    status: EditResultStatus
    code: str
    message: str
    affected: tuple[str, ...] = ()
    session: Session | None = None

    def __post_init__(self) -> None:
        """Validate status enum and non-empty identity fields."""
        object.__setattr__(
            self,
            "status",
            _coerce_enum(EditResultStatus, self.status, "status"),
        )
        object.__setattr__(self, "code", _require_non_empty_str(self.code, "code"))
        object.__setattr__(self, "message", _require_non_empty_str(self.message, "message"))
        if not isinstance(self.affected, tuple):
            raise DomainError(
                code="INVALID_STRUCTURE",
                message="affected must be a tuple",
                affected=("affected",),
                retryable=False,
            )
        if self.status is EditResultStatus.SUCCESS:
            if self.session is None:
                raise DomainError(
                    code="INVALID_STRUCTURE",
                    message="SUCCESS EditResult requires session candidate",
                    affected=("session",),
                    retryable=False,
                )
        elif self.session is not None:
            raise DomainError(
                code="INVALID_STRUCTURE",
                message="non-SUCCESS EditResult must not carry session candidate",
                affected=("session",),
                retryable=False,
            )


@dataclass(frozen=True)
class Trade:
    """Single trade row (import/validation engines are later tasks)."""

    trade_id: str
    ticker: str
    trade_date: Date
    sequence: int | None
    executed_at: datetime | None
    side: TradeSide
    shares: int
    price: Decimal
    fee: Decimal | None
    tax: Decimal | None
    currency: str
    source_row_id: str

    def __post_init__(self) -> None:
        """Validate trade identity, sizing, and Decimal money fields."""
        object.__setattr__(self, "trade_id", _require_non_empty_str(self.trade_id, "trade_id"))
        object.__setattr__(self, "ticker", _require_non_empty_str(self.ticker, "ticker"))
        object.__setattr__(self, "currency", _require_non_empty_str(self.currency, "currency"))
        object.__setattr__(
            self,
            "source_row_id",
            _require_non_empty_str(self.source_row_id, "source_row_id"),
        )
        _require_date(self.trade_date, "trade_date")
        object.__setattr__(self, "side", _coerce_enum(TradeSide, self.side, "side"))
        _require_positive_int(self.shares, "shares")
        object.__setattr__(self, "price", _require_decimal_positive(self.price, "price"))
        if self.sequence is None and self.executed_at is None:
            raise DomainError(
                code="INVALID_STRUCTURE",
                message="Trade requires sequence or executed_at for same-day order",
                affected=("sequence", "executed_at"),
                retryable=False,
            )
        if self.sequence is not None:
            _require_non_negative_int(self.sequence, "sequence")
        if self.executed_at is not None:
            _require_datetime_utc(self.executed_at, "executed_at")
        if self.fee is not None:
            object.__setattr__(self, "fee", _require_decimal_non_negative(self.fee, "fee"))
        if self.tax is not None:
            object.__setattr__(self, "tax", _require_decimal_non_negative(self.tax, "tax"))


@dataclass(frozen=True)
class OpeningPosition:
    """Opening position declaration before first bar / trade replay."""

    ticker: str
    as_of: Date
    shares: int
    total_cost: Decimal
    cost_method: CostMethod
    provenance: str

    def __post_init__(self) -> None:
        """Validate non-negative holdings and provenance."""
        object.__setattr__(self, "ticker", _require_non_empty_str(self.ticker, "ticker"))
        object.__setattr__(
            self,
            "provenance",
            _require_non_empty_str(self.provenance, "provenance"),
        )
        _require_date(self.as_of, "as_of")
        _require_non_negative_int(self.shares, "shares")
        object.__setattr__(
            self,
            "total_cost",
            _require_decimal_non_negative(self.total_cost, "total_cost"),
        )
        object.__setattr__(
            self,
            "cost_method",
            _coerce_enum(CostMethod, self.cost_method, "cost_method"),
        )


@dataclass(frozen=True)
class CostPolicy:
    """Cost/PnL policy descriptor.

    ``owner_approved`` distinguishes representable policy data from formal
    Owner approval (D01). T02 does not compute PnL.
    """

    policy_id: str
    method: CostMethod
    fee_mode: str
    corporate_action_policy: str
    currency: str
    rounding_display: str
    owner_approved: bool = False

    def __post_init__(self) -> None:
        """Validate policy identity fields."""
        object.__setattr__(self, "policy_id", _require_non_empty_str(self.policy_id, "policy_id"))
        object.__setattr__(self, "method", _coerce_enum(CostMethod, self.method, "method"))
        object.__setattr__(self, "fee_mode", _require_non_empty_str(self.fee_mode, "fee_mode"))
        object.__setattr__(
            self,
            "corporate_action_policy",
            _require_non_empty_str(self.corporate_action_policy, "corporate_action_policy"),
        )
        object.__setattr__(self, "currency", _require_non_empty_str(self.currency, "currency"))
        object.__setattr__(
            self,
            "rounding_display",
            _require_non_empty_str(self.rounding_display, "rounding_display"),
        )
        if not isinstance(self.owner_approved, bool):
            raise DomainError(
                code="INVALID_VALUE",
                message="owner_approved must be bool",
                affected=("owner_approved",),
                retryable=False,
            )

    def allows_formal_pnl(self) -> bool:
        """Return whether this policy instance is marked Owner-approved.

        Returns:
            True only when ``owner_approved`` is True. This is a data flag,
            not evidence that D01 has been globally decided for the project.
        """
        return self.owner_approved


@dataclass(frozen=True)
class PnlRow:
    """One day of unrealized PnL output schema (engine not implemented in T02)."""

    date: Date
    ticker: str
    shares: int
    average_cost: Decimal | None
    remaining_cost: Decimal
    close: Decimal
    market_value: Decimal
    unrealized_pnl: Decimal
    policy_id: str
    calculation_status: str

    def __post_init__(self) -> None:
        """Validate flat-position nullability and Decimal fields."""
        _require_date(self.date, "date")
        object.__setattr__(self, "ticker", _require_non_empty_str(self.ticker, "ticker"))
        object.__setattr__(self, "policy_id", _require_non_empty_str(self.policy_id, "policy_id"))
        object.__setattr__(
            self,
            "calculation_status",
            _require_non_empty_str(self.calculation_status, "calculation_status"),
        )
        _require_non_negative_int(self.shares, "shares")
        object.__setattr__(
            self,
            "remaining_cost",
            _require_decimal_non_negative(self.remaining_cost, "remaining_cost"),
        )
        object.__setattr__(self, "close", _require_decimal_positive(self.close, "close"))
        for name in ("market_value", "unrealized_pnl"):
            value = getattr(self, name)
            if not isinstance(value, Decimal) or not value.is_finite():
                raise DomainError(
                    code="INVALID_VALUE",
                    message=f"{name} must be a finite Decimal",
                    affected=(name,),
                    retryable=False,
                )
        if self.shares == 0:
            if self.average_cost is not None:
                raise DomainError(
                    code="INVALID_STRUCTURE",
                    message="average_cost must be null when shares == 0",
                    affected=("average_cost",),
                    retryable=False,
                )
        elif self.average_cost is None:
            raise DomainError(
                code="INVALID_STRUCTURE",
                message="average_cost required when shares > 0",
                affected=("average_cost",),
                retryable=False,
            )
        else:
            object.__setattr__(
                self,
                "average_cost",
                _require_decimal_positive(self.average_cost, "average_cost"),
            )


@dataclass(frozen=True)
class WaveRow:
    """Wave statistics row schema (algorithm is P1 / T14; structure only here).

    Units for ``change_pct`` / ``retrace_pct`` are not fully locked in SPEC;
    values are stored as finite floats without applying ZigZag threshold rules.
    """

    series_id: str
    start_pivot_id: str
    end_pivot_id: str
    start_date: Date
    end_date: Date
    start_price: float
    end_price: float
    direction: str
    price_change: float
    change_pct: float
    bars: int
    retrace_pct: float | None
    status: str

    def __post_init__(self) -> None:
        """Validate identifiers and finite numeric fields."""
        for name in (
            "series_id",
            "start_pivot_id",
            "end_pivot_id",
            "direction",
            "status",
        ):
            object.__setattr__(self, name, _require_non_empty_str(getattr(self, name), name))
        _require_date(self.start_date, "start_date")
        _require_date(self.end_date, "end_date")
        object.__setattr__(
            self,
            "start_price",
            _require_finite_positive_float(self.start_price, "start_price"),
        )
        object.__setattr__(
            self,
            "end_price",
            _require_finite_positive_float(self.end_price, "end_price"),
        )
        object.__setattr__(
            self,
            "price_change",
            _require_finite_float(self.price_change, "price_change"),
        )
        object.__setattr__(
            self,
            "change_pct",
            _require_finite_float(self.change_pct, "change_pct"),
        )
        _require_non_negative_int(self.bars, "bars")
        if self.retrace_pct is not None:
            object.__setattr__(
                self,
                "retrace_pct",
                _require_finite_float(self.retrace_pct, "retrace_pct"),
            )
