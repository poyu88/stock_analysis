"""Yahoo Finance adapter (IO boundary only)."""

from __future__ import annotations

from dataclasses import dataclass

import curl_cffi.requests.exceptions as curl_exceptions
import pandas as pd
import requests
import yfinance as yf  # type: ignore[import-untyped]

from app.domain.errors import DomainError
from app.domain.models import MarketQuery
from app.market.provider import FetchResult


@dataclass(frozen=True)
class YahooAdapterConfig:
    """Yahoo adapter options constrained to T03 contract."""

    timeout_seconds: float = 10.0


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
        # Drop only trailing incomplete OHLC rows (typical in-session quote).
        # Mid-history NaN remains for normalize to reject (no silent history drop).
        frame = _drop_trailing_incomplete_ohlc_rows(frame)
        # yfinance empty responses are ambiguous without reliable typed error details.
        return FetchResult(frame=frame, no_data_confirmed=False)


def _ohlc_column_subset(frame: pd.DataFrame) -> list[object]:
    """Return Open/High/Low/Close column keys for flat or MultiIndex frames."""
    columns = frame.columns
    price_names = frozenset({"Open", "High", "Low", "Close"})
    if isinstance(columns, pd.MultiIndex):
        return [col for col in columns if str(col[0]) in price_names]
    return [name for name in ("Open", "High", "Low", "Close") if name in columns]


def _drop_trailing_incomplete_ohlc_rows(frame: pd.DataFrame) -> pd.DataFrame:
    """Remove a trailing suffix of rows with any missing OHLC value.

    Complete finite OHLC rows (including a finished same-day bar) are kept.
    Incomplete rows that are **not** in a trailing suffix are left untouched so
    ``normalize_bars_dataframe`` still raises ``DATA_QUALITY_ERROR`` (T03).
    Empty frames stay empty; this does not fabricate bars or mark success.
    """
    if frame.empty:
        return frame
    subset = _ohlc_column_subset(frame)
    if not subset:
        return frame
    complete = frame.loc[:, subset].notna().all(axis=1)
    drop_from = len(frame)
    for index in range(len(frame) - 1, -1, -1):
        if bool(complete.iloc[index]):
            break
        drop_from = index
    if drop_from >= len(frame):
        return frame
    return frame.iloc[:drop_from]
