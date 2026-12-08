"""Yahoo Finance adapter (IO boundary only)."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, datetime
from zoneinfo import ZoneInfo

import curl_cffi.requests.exceptions as curl_exceptions
import pandas as pd
import requests
import yfinance as yf  # type: ignore[import-untyped]

from app.domain.errors import DomainError
from app.domain.models import MarketQuery
from app.market.provider import FetchResult

# D07: TW market exchange timezone for session-day comparisons.
_DEFAULT_EXCHANGE_TZ = "Asia/Taipei"


@dataclass(frozen=True)
class YahooAdapterConfig:
    """Yahoo adapter options constrained to T03 contract."""

    timeout_seconds: float = 10.0
    exchange_tz: str = _DEFAULT_EXCHANGE_TZ


class YahooFinanceAdapter:
    """Fetch history from yfinance with explicit contract parameters."""

    def __init__(self, config: YahooAdapterConfig | None = None) -> None:
        """Initialize adapter with bounded network timeout."""
        self._config = config or YahooAdapterConfig()

    def fetch(self, query: MarketQuery) -> FetchResult:
        """Fetch raw data frame from yfinance."""
        try:
            frame = yf.download(
                query.ticker,
                period=query.period,
                interval=query.interval,
                auto_adjust=query.auto_adjust,
                progress=False,
                timeout=self._config.timeout_seconds,
                threads=False,
            )
        except DomainError:
            raise
        except (
            TimeoutError,
            requests.exceptions.Timeout,
            curl_exceptions.Timeout,
        ) as exc:
            raise DomainError(
                code="TIMEOUT",
                message=f"market provider timeout: {exc}",
                affected=("provider",),
                retryable=True,
            ) from exc
        except (
            ConnectionError,
            requests.exceptions.ConnectionError,
            curl_exceptions.ConnectionError,
        ) as exc:
            raise DomainError(
                code="NETWORK_ERROR",
                message=f"network error during market fetch: {exc}",
                affected=("provider",),
                retryable=True,
            ) from exc
        except Exception as exc:
            raise DomainError(
                code="PROVIDER_UNAVAILABLE",
                message=f"yfinance request failed: {exc}",
                affected=("provider",),
                retryable=True,
            ) from exc
        if not isinstance(frame, pd.DataFrame):
            raise DomainError(
                code="PROVIDER_UNAVAILABLE",
                message="yfinance returned unsupported response type",
                affected=("provider",),
                retryable=True,
            )
        # Drop only *today's* trailing incomplete OHLC rows (in-session quote).
        # Historical trailing / mid-history NaN remain for normalize rejection.
        frame = _drop_trailing_incomplete_ohlc_rows(
            frame,
            exchange_tz=self._config.exchange_tz,
        )
        # yfinance empty responses are ambiguous without reliable typed error details.
        return FetchResult(frame=frame, no_data_confirmed=False)


def _ohlc_column_subset(frame: pd.DataFrame) -> list[object]:
    """Return Open/High/Low/Close column keys for flat or MultiIndex frames."""
    columns = frame.columns
    price_names = frozenset({"Open", "High", "Low", "Close"})
    if isinstance(columns, pd.MultiIndex):
        return [col for col in columns if str(col[0]) in price_names]
    return [name for name in ("Open", "High", "Low", "Close") if name in columns]


def _index_trade_date(index_value: object, *, exchange_tz: str) -> date:
    """Convert a DataFrame index value to an exchange-local calendar date."""
    ts = pd.Timestamp(str(index_value))
    zone = ZoneInfo(exchange_tz)
    if ts.tzinfo is None:
        # yfinance daily bars are typically naive midnight in exchange local date.
        return ts.date()
    return ts.tz_convert(zone).date()


def _exchange_today(*, exchange_tz: str, as_of: date | datetime | None = None) -> date:
    """Return 'today' in the exchange timezone (injectable for tests)."""
    if isinstance(as_of, date) and not isinstance(as_of, datetime):
        return as_of
    zone = ZoneInfo(exchange_tz)
    if isinstance(as_of, datetime):
        moment = as_of if as_of.tzinfo is not None else as_of.replace(tzinfo=zone)
        return moment.astimezone(zone).date()
    return datetime.now(tz=zone).date()


def _drop_trailing_incomplete_ohlc_rows(
    frame: pd.DataFrame,
    *,
    exchange_tz: str = _DEFAULT_EXCHANGE_TZ,
    as_of: date | datetime | None = None,
) -> pd.DataFrame:
    """Remove trailing incomplete OHLC rows **only** for the exchange-local today.

    Complete finite OHLC rows (including a finished same-day bar) are kept.
    Historical trailing incomplete rows and mid-history NaN rows are left so
    ``normalize_bars_dataframe`` still raises ``DATA_QUALITY_ERROR`` (T03).
    Empty frames stay empty; this does not fabricate bars or mark success.
    """
    if frame.empty:
        return frame
    subset = _ohlc_column_subset(frame)
    if not subset:
        return frame
    today = _exchange_today(exchange_tz=exchange_tz, as_of=as_of)
    complete = frame.loc[:, subset].notna().all(axis=1)
    drop_from = len(frame)
    for index in range(len(frame) - 1, -1, -1):
        if bool(complete.iloc[index]):
            break
        row_day = _index_trade_date(frame.index[index], exchange_tz=exchange_tz)
        if row_day != today:
            # Historical incomplete trailing bar: do not silently drop.
            break
        drop_from = index
    if drop_from >= len(frame):
        return frame
    return frame.iloc[:drop_from]
