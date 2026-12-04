"""Serialization helpers and fixed schema field names for domain collections."""

from __future__ import annotations

from dataclasses import fields, is_dataclass
from datetime import date, datetime
from decimal import Decimal
from enum import Enum
from typing import TypeAlias, TypeVar, cast

from app.domain.errors import DomainError
from app.domain.models import (
    AnalysisConfig,
    AnalysisMethod,
    Bar,
    CostMethod,
    CostPolicy,
    EditCommand,
    EditOperation,
    MarketQuery,
    MarketSnapshot,
    OpeningPosition,
    OverrideRange,
    Pivot,
    PivotSource,
    PivotStatus,
    PivotType,
    PnlRow,
    Session,
    Trade,
    TradeSide,
    WaveRow,
)

T = TypeVar("T")

JsonValue: TypeAlias = str | int | float | bool | list["JsonValue"] | dict[str, "JsonValue"] | None

BAR_SCHEMA_FIELDS: frozenset[str] = frozenset(
    ("date", "bar_idx", "open", "high", "low", "close", "volume")
)
PIVOT_SCHEMA_FIELDS: frozenset[str] = frozenset(
    (
        "pivot_id",
        "ticker",
        "snapshot_id",
        "series_id",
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
)
WAVE_ROW_SCHEMA_FIELDS: frozenset[str] = frozenset(
    (
        "series_id",
        "start_pivot_id",
        "end_pivot_id",
        "start_date",
        "end_date",
        "start_price",
        "end_price",
        "direction",
        "price_change",
        "change_pct",
        "bars",
        "retrace_pct",
        "status",
    )
)
PNL_ROW_SCHEMA_FIELDS: frozenset[str] = frozenset(
    (
        "date",
        "ticker",
        "shares",
        "average_cost",
        "remaining_cost",
        "close",
        "market_value",
        "unrealized_pnl",
        "policy_id",
        "calculation_status",
    )
)

_SCHEMA_BY_NAME: dict[str, frozenset[str]] = {
    "bar": BAR_SCHEMA_FIELDS,
    "pivot": PIVOT_SCHEMA_FIELDS,
    "wave_row": WAVE_ROW_SCHEMA_FIELDS,
    "pnl_row": PNL_ROW_SCHEMA_FIELDS,
}


def empty_schema_fields(collection_name: str) -> frozenset[str]:
    """Return fixed schema field names for an empty typed collection.

    Args:
        collection_name: One of ``bar``, ``pivot``, ``wave_row``, ``pnl_row``.

    Returns:
        Immutable set of field names retained for empty tables.

    Raises:
        DomainError: If the collection name is unknown.
    """
    try:
        return _SCHEMA_BY_NAME[collection_name]
    except KeyError as exc:
        raise DomainError(
            code="INVALID_VALUE",
            message=f"unknown schema collection: {collection_name}",
            affected=("collection_name",),
            retryable=False,
        ) from exc


def domain_to_json(value: object) -> JsonValue:
    """Convert a domain object into JSON-compatible Python data.

    Decimals are emitted as strings to preserve precision. Dates use ISO
    ``YYYY-MM-DD``; datetimes use ISO-8601. Enums use their values.
    """
    # ``str, Enum`` / ``StrEnum`` members are also ``str``; check Enum first.
    if isinstance(value, Enum):
        enum_value = value.value
        if isinstance(enum_value, (str, int, float, bool)) or enum_value is None:
            return enum_value
        return str(enum_value)
    if value is None or isinstance(value, (bool, int, float, str)):
        return value
    if isinstance(value, Decimal):
        return format(value, "f")
    if isinstance(value, datetime):
        return value.isoformat()
    if isinstance(value, date):
        return value.isoformat()
    if isinstance(value, tuple):
        return [domain_to_json(item) for item in value]
    if is_dataclass(value) and not isinstance(value, type):
        return {f.name: domain_to_json(getattr(value, f.name)) for f in fields(value)}
    raise DomainError(
        code="INVALID_VALUE",
        message=f"unsupported JSON conversion for {type(value)!r}",
        affected=(),
        retryable=False,
    )


def domain_from_json(cls: type[T], payload: object) -> T:
    """Rebuild a domain dataclass from JSON-compatible data.

    Args:
        cls: Target domain type.
        payload: Mapping or primitive payload produced by ``domain_to_json``.

    Returns:
        Validated domain instance (constructors re-run validation).
    """
    if cls is Bar:
        return cast(T, _bar_from_json(payload))
    if cls is MarketQuery:
        return cast(T, _query_from_json(payload))
    if cls is AnalysisConfig:
        return cast(T, _analysis_config_from_json(payload))
    if cls is MarketSnapshot:
        return cast(T, _snapshot_from_json(payload))
    if cls is Pivot:
        return cast(T, _pivot_from_json(payload))
    if cls is EditCommand:
        return cast(T, _edit_command_from_json(payload))
    if cls is Session:
        return cast(T, _session_from_json(payload))
    if cls is Trade:
        return cast(T, _trade_from_json(payload))
    if cls is OpeningPosition:
        return cast(T, _opening_from_json(payload))
    if cls is CostPolicy:
        return cast(T, _cost_policy_from_json(payload))
    if cls is PnlRow:
        return cast(T, _pnl_row_from_json(payload))
    if cls is WaveRow:
        return cast(T, _wave_row_from_json(payload))
    raise DomainError(
        code="INVALID_VALUE",
        message=f"unsupported domain type for JSON load: {cls!r}",
        affected=(),
        retryable=False,
    )


def _require_mapping(payload: object, label: str) -> dict[str, object]:
    if not isinstance(payload, dict):
        raise DomainError(
            code="INVALID_STRUCTURE",
            message=f"{label} JSON payload must be an object",
            affected=(label,),
            retryable=False,
        )
    return cast(dict[str, object], payload)


def _parse_date(value: object, field_name: str) -> date:
    if isinstance(value, date) and not isinstance(value, datetime):
        return value
    if not isinstance(value, str):
        raise DomainError(
            code="INVALID_DATE",
            message=f"{field_name} must be an ISO date string",
            affected=(field_name,),
            retryable=False,
        )
    try:
        return date.fromisoformat(value)
    except ValueError as exc:
        raise DomainError(
            code="INVALID_DATE",
            message=f"invalid ISO date for {field_name}: {value!r}",
            affected=(field_name,),
            retryable=False,
        ) from exc


def _parse_datetime(value: object, field_name: str) -> datetime:
    if isinstance(value, datetime):
        return value
    if not isinstance(value, str):
        raise DomainError(
            code="INVALID_DATE",
            message=f"{field_name} must be an ISO datetime string",
            affected=(field_name,),
            retryable=False,
        )
    try:
        parsed = datetime.fromisoformat(value)
    except ValueError as exc:
        raise DomainError(
            code="INVALID_DATE",
            message=f"invalid ISO datetime for {field_name}: {value!r}",
            affected=(field_name,),
            retryable=False,
        ) from exc
    if parsed.tzinfo is None:
        raise DomainError(
            code="INVALID_DATE",
            message=f"{field_name} datetime must include timezone",
            affected=(field_name,),
            retryable=False,
        )
    return parsed


def _parse_decimal(value: object, field_name: str) -> Decimal:
    if isinstance(value, Decimal):
        return value
    if isinstance(value, bool) or not isinstance(value, (str, int)):
        # Reject float to avoid silent precision loss on money fields.
        raise DomainError(
            code="INVALID_VALUE",
            message=f"{field_name} must be a Decimal string (not float)",
            affected=(field_name,),
            retryable=False,
        )
    try:
        return Decimal(value)
    except Exception as exc:
        raise DomainError(
            code="INVALID_VALUE",
            message=f"invalid Decimal for {field_name}: {value!r}",
            affected=(field_name,),
            retryable=False,
        ) from exc


def _parse_optional_decimal(value: object, field_name: str) -> Decimal | None:
    if value is None:
        return None
    return _parse_decimal(value, field_name)


def _require_field(data: dict[str, object], field_name: str) -> object:
    """Return a required mapping value; missing/null become DomainError."""
    if field_name not in data:
        raise DomainError(
            code="INVALID_STRUCTURE",
            message=f"missing required field: {field_name}",
            affected=(field_name,),
            retryable=False,
        )
    value = data[field_name]
    if value is None:
        raise DomainError(
            code="INVALID_STRUCTURE",
            message=f"required field {field_name} must not be null",
            affected=(field_name,),
            retryable=False,
        )
    return value


def _require_int(value: object, field_name: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise DomainError(
            code="INVALID_VALUE",
            message=f"{field_name} must be an int",
            affected=(field_name,),
            retryable=False,
        )
    return value


def _require_float(value: object, field_name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise DomainError(
            code="INVALID_VALUE",
            message=f"{field_name} must be a number",
            affected=(field_name,),
            retryable=False,
        )
    return float(value)


def _require_str(value: object, field_name: str) -> str:
    if not isinstance(value, str):
        raise DomainError(
            code="INVALID_VALUE",
            message=f"{field_name} must be a string",
            affected=(field_name,),
            retryable=False,
        )
    return value


def _require_bool(value: object, field_name: str) -> bool:
    """Accept only JSON/Python bool true/false; reject strings and numbers."""
    if not isinstance(value, bool):
        raise DomainError(
            code="INVALID_VALUE",
            message=f"{field_name} must be a JSON boolean true/false",
            affected=(field_name,),
            retryable=False,
        )
    return value


def _optional_bool_with_default(
    data: dict[str, object],
    field_name: str,
    default: bool,
) -> bool:
    if field_name not in data:
        return default
    return _require_bool(data[field_name], field_name)


def _require_enum(enum_cls: type[Enum], value: object, field_name: str) -> Enum:
    text = _require_str(value, field_name)
    try:
        return enum_cls(text)
    except ValueError as exc:
        raise DomainError(
            code="INVALID_ENUM",
            message=f"invalid {field_name}: {text!r}",
            affected=(field_name,),
            retryable=False,
        ) from exc


def _bar_from_json(payload: object) -> Bar:
    data = _require_mapping(payload, "Bar")
    volume = data.get("volume") if "volume" in data else None
    return Bar(
        date=_parse_date(_require_field(data, "date"), "date"),
        bar_idx=_require_int(_require_field(data, "bar_idx"), "bar_idx"),
        open=_require_float(_require_field(data, "open"), "open"),
        high=_require_float(_require_field(data, "high"), "high"),
        low=_require_float(_require_field(data, "low"), "low"),
        close=_require_float(_require_field(data, "close"), "close"),
        volume=None if volume is None else _require_int(volume, "volume"),
    )


def _query_from_json(payload: object) -> MarketQuery:
    data = _require_mapping(payload, "MarketQuery")
    interval = (
        _require_str(_require_field(data, "interval"), "interval") if "interval" in data else "1d"
    )
    return MarketQuery(
        ticker=_require_str(_require_field(data, "ticker"), "ticker"),
        period=_require_str(_require_field(data, "period"), "period"),
        interval=interval,
        auto_adjust=_optional_bool_with_default(data, "auto_adjust", False),
    )


def _override_range_from_json(payload: object) -> OverrideRange:
    data = _require_mapping(payload, "OverrideRange")
    return OverrideRange(
        start=_parse_date(_require_field(data, "start"), "start"),
        end=_parse_date(_require_field(data, "end"), "end"),
        threshold=_parse_decimal(_require_field(data, "threshold"), "threshold"),
    )


def _analysis_config_from_json(payload: object) -> AnalysisConfig:
    data = _require_mapping(payload, "AnalysisConfig")
    if "override_ranges" not in data:
        raise DomainError(
            code="INVALID_STRUCTURE",
            message="missing required field: override_ranges",
            affected=("override_ranges",),
            retryable=False,
        )
    ranges_raw = data["override_ranges"]
    if ranges_raw is None:
        raise DomainError(
            code="INVALID_STRUCTURE",
            message="required field override_ranges must not be null",
            affected=("override_ranges",),
            retryable=False,
        )
    if not isinstance(ranges_raw, list):
        raise DomainError(
            code="INVALID_STRUCTURE",
            message="override_ranges must be a list",
            affected=("override_ranges",),
            retryable=False,
        )
    threshold = data.get("threshold")
    window = data.get("window")
    return AnalysisConfig(
        method=cast(
            AnalysisMethod,
            _require_enum(AnalysisMethod, _require_field(data, "method"), "method"),
        ),
        window=None if window is None else _require_int(window, "window"),
        threshold=None if threshold is None else _parse_decimal(threshold, "threshold"),
        override_ranges=tuple(_override_range_from_json(item) for item in ranges_raw),
        algorithm_version=_require_str(
            _require_field(data, "algorithm_version"),
            "algorithm_version",
        ),
    )


def _snapshot_from_json(payload: object) -> MarketSnapshot:
    data = _require_mapping(payload, "MarketSnapshot")
    bars_raw = _require_field(data, "bars")
    flags_raw = _require_field(data, "quality_flags")
    if not isinstance(bars_raw, list) or not isinstance(flags_raw, list):
        raise DomainError(
            code="INVALID_STRUCTURE",
            message="bars and quality_flags must be lists",
            affected=("bars", "quality_flags"),
            retryable=False,
        )
    start = data.get("actual_start")
    end = data.get("actual_end")
    return MarketSnapshot(
        snapshot_id=_require_str(_require_field(data, "snapshot_id"), "snapshot_id"),
        ticker=_require_str(_require_field(data, "ticker"), "ticker"),
        exchange_tz=_require_str(_require_field(data, "exchange_tz"), "exchange_tz"),
        currency=_require_str(_require_field(data, "currency"), "currency"),
        provider=_require_str(_require_field(data, "provider"), "provider"),
        fetched_at=_parse_datetime(_require_field(data, "fetched_at"), "fetched_at"),
        actual_start=None if start is None else _parse_date(start, "actual_start"),
        actual_end=None if end is None else _parse_date(end, "actual_end"),
        adjustment_mode=_require_str(
            _require_field(data, "adjustment_mode"),
            "adjustment_mode",
        ),
        bars=tuple(_bar_from_json(item) for item in bars_raw),
        quality_flags=tuple(_require_str(flag, "quality_flags") for flag in flags_raw),
    )


def _pivot_from_json(payload: object) -> Pivot:
    data = _require_mapping(payload, "Pivot")
    confirmed = data.get("confirmed_at_date")
    threshold = data.get("threshold")
    window = data.get("window")
    return Pivot(
        pivot_id=_require_str(_require_field(data, "pivot_id"), "pivot_id"),
        ticker=_require_str(_require_field(data, "ticker"), "ticker"),
        snapshot_id=_require_str(_require_field(data, "snapshot_id"), "snapshot_id"),
        series_id=_require_str(_require_field(data, "series_id"), "series_id"),
        date=_parse_date(_require_field(data, "date"), "date"),
        bar_idx=_require_int(_require_field(data, "bar_idx"), "bar_idx"),
        type=cast(PivotType, _require_enum(PivotType, _require_field(data, "type"), "type")),
        price=_require_float(_require_field(data, "price"), "price"),
        source=cast(
            PivotSource,
            _require_enum(PivotSource, _require_field(data, "source"), "source"),
        ),
        status=cast(
            PivotStatus,
            _require_enum(PivotStatus, _require_field(data, "status"), "status"),
        ),
        confirmed_at_date=(
            None if confirmed is None else _parse_date(confirmed, "confirmed_at_date")
        ),
        window=None if window is None else _require_int(window, "window"),
        threshold=None if threshold is None else _parse_decimal(threshold, "threshold"),
        algorithm_version=_require_str(
            _require_field(data, "algorithm_version"),
            "algorithm_version",
        ),
    )


def _edit_command_from_json(payload: object) -> EditCommand:
    data = _require_mapping(payload, "EditCommand")
    pivot_type = data.get("type")
    cmd_date = data.get("date")
    pivot_id = data.get("pivot_id")
    allow_raw = data.get("allow_fill_keys", [])
    if allow_raw is None:
        allow_raw = []
    if not isinstance(allow_raw, list):
        raise DomainError(
            code="INVALID_STRUCTURE",
            message="allow_fill_keys must be a list",
            affected=("allow_fill_keys",),
            retryable=False,
        )
    pair_raw = data.get("pair_pivot_id")
    return EditCommand(
        command_id=_require_str(_require_field(data, "command_id"), "command_id"),
        expected_revision=_require_int(
            _require_field(data, "expected_revision"),
            "expected_revision",
        ),
        series_id=_require_str(_require_field(data, "series_id"), "series_id"),
        operation=cast(
            EditOperation,
            _require_enum(EditOperation, _require_field(data, "operation"), "operation"),
        ),
        date=None if cmd_date is None else _parse_date(cmd_date, "date"),
        pivot_id=None if pivot_id is None else _require_str(pivot_id, "pivot_id"),
        type=(
            None
            if pivot_type is None
            else cast(PivotType, _require_enum(PivotType, pivot_type, "type"))
        ),
        timestamp=_parse_datetime(_require_field(data, "timestamp"), "timestamp"),
        allow_fill_keys=tuple(_require_str(item, "allow_fill_keys") for item in allow_raw),
        pair_pivot_id=None if pair_raw is None else _require_str(pair_raw, "pair_pivot_id"),
    )


def _require_list_field(data: dict[str, object], field_name: str) -> list[object]:
    raw = _require_field(data, field_name)
    if not isinstance(raw, list):
        raise DomainError(
            code="INVALID_STRUCTURE",
            message=f"{field_name} must be a list",
            affected=(field_name,),
            retryable=False,
        )
    return cast(list[object], raw)


def _optional_str_tuple(data: dict[str, object], field_name: str) -> tuple[str, ...]:
    raw = data.get(field_name, [])
    if raw is None:
        return ()
    if not isinstance(raw, list):
        raise DomainError(
            code="INVALID_STRUCTURE",
            message=f"{field_name} must be a list",
            affected=(field_name,),
            retryable=False,
        )
    return tuple(_require_str(item, field_name) for item in raw)


def _session_from_json(payload: object) -> Session:
    data = _require_mapping(payload, "Session")
    trade_batch_id = data.get("trade_batch_id")
    auto_pivots = _require_list_field(data, "auto_pivots")
    edit_events = _require_list_field(data, "edit_events")
    tombstones = _require_list_field(data, "tombstones")
    effective_pivots = _require_list_field(data, "effective_pivots")
    history = _require_list_field(data, "history")
    return Session(
        session_id=_require_str(_require_field(data, "session_id"), "session_id"),
        active_query=_query_from_json(_require_field(data, "active_query")),
        snapshot_id=_require_str(_require_field(data, "snapshot_id"), "snapshot_id"),
        config=_analysis_config_from_json(_require_field(data, "config")),
        auto_pivots=tuple(_pivot_from_json(item) for item in auto_pivots),
        edit_events=tuple(_edit_command_from_json(item) for item in edit_events),
        tombstones=tuple(_require_str(item, "tombstones") for item in tombstones),
        effective_pivots=tuple(_pivot_from_json(item) for item in effective_pivots),
        history=tuple(_require_int(item, "history") for item in history),
        revision=_require_int(_require_field(data, "revision"), "revision"),
        trade_batch_id=(
            None if trade_batch_id is None else _require_str(trade_batch_id, "trade_batch_id")
        ),
        unlocked_keys=_optional_str_tuple(data, "unlocked_keys"),
        locked_keys=_optional_str_tuple(data, "locked_keys"),
        fill_eligibility=_optional_str_tuple(data, "fill_eligibility"),
    )


def _trade_from_json(payload: object) -> Trade:
    data = _require_mapping(payload, "Trade")
    executed_at = data.get("executed_at")
    sequence = data.get("sequence")
    return Trade(
        trade_id=_require_str(_require_field(data, "trade_id"), "trade_id"),
        ticker=_require_str(_require_field(data, "ticker"), "ticker"),
        trade_date=_parse_date(_require_field(data, "trade_date"), "trade_date"),
        sequence=None if sequence is None else _require_int(sequence, "sequence"),
        executed_at=(None if executed_at is None else _parse_datetime(executed_at, "executed_at")),
        side=cast(TradeSide, _require_enum(TradeSide, _require_field(data, "side"), "side")),
        shares=_require_int(_require_field(data, "shares"), "shares"),
        price=_parse_decimal(_require_field(data, "price"), "price"),
        fee=_parse_optional_decimal(data.get("fee"), "fee"),
        tax=_parse_optional_decimal(data.get("tax"), "tax"),
        currency=_require_str(_require_field(data, "currency"), "currency"),
        source_row_id=_require_str(_require_field(data, "source_row_id"), "source_row_id"),
    )


def _opening_from_json(payload: object) -> OpeningPosition:
    data = _require_mapping(payload, "OpeningPosition")
    return OpeningPosition(
        ticker=_require_str(_require_field(data, "ticker"), "ticker"),
        as_of=_parse_date(_require_field(data, "as_of"), "as_of"),
        shares=_require_int(_require_field(data, "shares"), "shares"),
        total_cost=_parse_decimal(_require_field(data, "total_cost"), "total_cost"),
        cost_method=cast(
            CostMethod,
            _require_enum(CostMethod, _require_field(data, "cost_method"), "cost_method"),
        ),
        provenance=_require_str(_require_field(data, "provenance"), "provenance"),
    )


def _cost_policy_from_json(payload: object) -> CostPolicy:
    data = _require_mapping(payload, "CostPolicy")
    return CostPolicy(
        policy_id=_require_str(_require_field(data, "policy_id"), "policy_id"),
        method=cast(
            CostMethod,
            _require_enum(CostMethod, _require_field(data, "method"), "method"),
        ),
        fee_mode=_require_str(_require_field(data, "fee_mode"), "fee_mode"),
        corporate_action_policy=_require_str(
            _require_field(data, "corporate_action_policy"),
            "corporate_action_policy",
        ),
        currency=_require_str(_require_field(data, "currency"), "currency"),
        rounding_display=_require_str(
            _require_field(data, "rounding_display"),
            "rounding_display",
        ),
        owner_approved=_optional_bool_with_default(data, "owner_approved", False),
    )


def _pnl_row_from_json(payload: object) -> PnlRow:
    data = _require_mapping(payload, "PnlRow")
    return PnlRow(
        date=_parse_date(_require_field(data, "date"), "date"),
        ticker=_require_str(_require_field(data, "ticker"), "ticker"),
        shares=_require_int(_require_field(data, "shares"), "shares"),
        average_cost=_parse_optional_decimal(data.get("average_cost"), "average_cost"),
        remaining_cost=_parse_decimal(_require_field(data, "remaining_cost"), "remaining_cost"),
        close=_parse_decimal(_require_field(data, "close"), "close"),
        market_value=_parse_decimal(_require_field(data, "market_value"), "market_value"),
        unrealized_pnl=_parse_decimal(_require_field(data, "unrealized_pnl"), "unrealized_pnl"),
        policy_id=_require_str(_require_field(data, "policy_id"), "policy_id"),
        calculation_status=_require_str(
            _require_field(data, "calculation_status"),
            "calculation_status",
        ),
    )


def _wave_row_from_json(payload: object) -> WaveRow:
    data = _require_mapping(payload, "WaveRow")
    retrace = data.get("retrace_pct")
    return WaveRow(
        series_id=_require_str(_require_field(data, "series_id"), "series_id"),
        start_pivot_id=_require_str(_require_field(data, "start_pivot_id"), "start_pivot_id"),
        end_pivot_id=_require_str(_require_field(data, "end_pivot_id"), "end_pivot_id"),
        start_date=_parse_date(_require_field(data, "start_date"), "start_date"),
        end_date=_parse_date(_require_field(data, "end_date"), "end_date"),
        start_price=_require_float(_require_field(data, "start_price"), "start_price"),
        end_price=_require_float(_require_field(data, "end_price"), "end_price"),
        direction=_require_str(_require_field(data, "direction"), "direction"),
        price_change=_require_float(_require_field(data, "price_change"), "price_change"),
        change_pct=_require_float(_require_field(data, "change_pct"), "change_pct"),
        bars=_require_int(_require_field(data, "bars"), "bars"),
        retrace_pct=None if retrace is None else _require_float(retrace, "retrace_pct"),
        status=_require_str(_require_field(data, "status"), "status"),
    )
