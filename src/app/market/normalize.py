"""Normalizer and snapshot identity helpers for market data."""

from __future__ import annotations

import hashlib
import json
import math
from datetime import UTC, date, datetime
from decimal import Decimal, InvalidOperation
from numbers import Integral, Real
from typing import TypeAlias, cast

import pandas as pd

from app.domain.errors import DomainError
from app.domain.models import Bar, MarketQuery

IndexDateValue: TypeAlias = int | float | str | date | datetime | pd.Timestamp


def _raise_quality(message: str) -> None:
    raise DomainError(
        code="DATA_QUALITY_ERROR",
        message=message,
        affected=("bars",),
        retryable=False,
    )


def _extract_ticker_frame(frame: pd.DataFrame, ticker: str) -> pd.DataFrame:
    columns = frame.columns
    if not isinstance(columns, pd.MultiIndex):
        return frame
    if ticker in columns.get_level_values(-1):
        selected = frame.xs(ticker, axis=1, level=-1)
        return cast(pd.DataFrame, selected)
    if ticker in columns.get_level_values(0):
        selected = frame.xs(ticker, axis=1, level=0)
        return cast(pd.DataFrame, selected)
    _raise_quality(f"cannot locate ticker {ticker!r} in MultiIndex columns")
    return frame


def _to_trade_date(index_value: IndexDateValue) -> date:
    ts = pd.Timestamp(index_value)
    if ts.tzinfo is not None:
        ts = ts.tz_convert("Asia/Taipei")
    return ts.date()


def _require_finite_positive(value: object, field_name: str) -> float:
    if isinstance(value, bool):
        _raise_quality(f"{field_name} must be numeric")
    if value is None:
        _raise_quality(f"{field_name} must be numeric")
    text = str(value).strip().lower()
    if text in {"", "nan", "nat", "none"}:
        _raise_quality(f"{field_name} must be numeric")
    try:
        number = float(str(value))
    except ValueError:
        _raise_quality(f"{field_name} must be numeric")
    if not math.isfinite(number) or number <= 0:
        _raise_quality(f"{field_name} must be finite positive")
    return number


def _normalize_volume(value: object) -> int | None:
    """Normalize provider volume using strict integer/nullable contract."""
    if value is None or value is pd.NA or value is pd.NaT:
        return None
    if isinstance(value, bool):
        _raise_quality("Volume must be non-negative integer or null")
    if isinstance(value, Integral):
        volume_int = int(value)
        if volume_int < 0:
            _raise_quality("Volume must be non-negative integer or null")
        return volume_int
    if isinstance(value, Real):
        real_value = float(value)
        if math.isnan(real_value):
            return None
        if not math.isfinite(real_value):
            _raise_quality("Volume must be finite when present")
        decimal_value = Decimal(str(value))
        if decimal_value < 0:
            _raise_quality("Volume must be non-negative integer or null")
        if decimal_value != decimal_value.to_integral_value():
            _raise_quality("Volume must be integer-valued when present")
        return int(decimal_value)
    _raise_quality("Volume must be numeric integer or null")
    return None


def normalize_bars_dataframe(frame: pd.DataFrame, ticker: str) -> tuple[Bar, ...]:
    """Normalize provider frame into validated Bar tuples."""
    normalized = _extract_ticker_frame(frame, ticker=ticker).copy()
    if normalized.empty:
        return ()
    required = ("Open", "High", "Low", "Close")
    missing = [name for name in required if name not in normalized.columns]
    if missing:
        _raise_quality(f"missing required OHLC columns: {missing}")

    dates = [_to_trade_date(cast(IndexDateValue, v)) for v in normalized.index]
    if len(set(dates)) != len(dates):
        _raise_quality("duplicate trading dates are not allowed")

    rows = []
    for dt, (_, row) in zip(dates, normalized.iterrows(), strict=True):
        open_ = _require_finite_positive(row["Open"], "Open")
        high = _require_finite_positive(row["High"], "High")
        low = _require_finite_positive(row["Low"], "Low")
        close = _require_finite_positive(row["Close"], "Close")
        if not (low <= open_ <= high and low <= close <= high):
            _raise_quality("OHLC must satisfy low <= open/close <= high")

        volume: int | None = (
            _normalize_volume(row["Volume"]) if "Volume" in normalized.columns else None
        )
        rows.append((dt, open_, high, low, close, volume))

    rows.sort(key=lambda item: item[0])
    bars: list[Bar] = []
    prev_date: date | None = None
    for idx, (dt, open_, high, low, close, volume) in enumerate(rows):
        if prev_date is not None and dt <= prev_date:
            _raise_quality("trading dates must be strictly increasing")
        prev_date = dt
        bars.append(
            Bar(
                date=dt,
                bar_idx=idx,
                open=open_,
                high=high,
                low=low,
                close=close,
                volume=volume,
            )
        )
    return tuple(bars)


def _norm_decimal_text(value: float | int) -> str:
    try:
        dec = Decimal(str(value))
    except (InvalidOperation, ValueError, TypeError) as exc:
        raise DomainError(
            code="DATA_QUALITY_ERROR",
            message=f"cannot canonicalize numeric value: {value!r}",
            affected=("snapshot_id",),
            retryable=False,
        ) from exc
    if not dec.is_finite():
        raise DomainError(
            code="DATA_QUALITY_ERROR",
            message="non-finite number is not allowed in snapshot identity",
            affected=("snapshot_id",),
            retryable=False,
        )
    normalized = dec.normalize()
    text = format(normalized, "f")
    if "." in text:
        text = text.rstrip("0").rstrip(".")
    return text or "0"


def build_snapshot_identity_payload(
    *,
    query: MarketQuery,
    provider: str,
    adjustment_mode: str,
    exchange_tz: str,
    currency: str,
    bars: tuple[Bar, ...],
    quality_flags: tuple[str, ...],
) -> dict[str, object]:
    """Build canonical identity payload for stable snapshot hashing."""
    return {
        "schema_version": "snapshot_identity_v1",
        "provider": provider,
        "ticker": query.ticker,
        "period": query.period,
        "interval": query.interval,
        "adjustment_mode": adjustment_mode,
        "auto_adjust": query.auto_adjust,
        "exchange_tz": exchange_tz,
        "currency": currency,
        "bars": [
            {
                "date": bar.date.isoformat(),
                "bar_idx": bar.bar_idx,
                "open": _norm_decimal_text(bar.open),
                "high": _norm_decimal_text(bar.high),
                "low": _norm_decimal_text(bar.low),
                "close": _norm_decimal_text(bar.close),
                "volume": None if bar.volume is None else int(bar.volume),
            }
            for bar in bars
        ],
        "quality_flags": list(quality_flags),
    }


def build_snapshot_id(payload: dict[str, object]) -> str:
    """Return SHA-256 id from canonical JSON payload."""
    canonical = json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def utc_now() -> datetime:
    """Return timezone-aware UTC datetime for snapshot metadata."""
    return datetime.now(tz=UTC)
