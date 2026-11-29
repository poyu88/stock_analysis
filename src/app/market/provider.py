"""Public market provider contract for T03."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass, replace
from datetime import datetime
from typing import Literal, Protocol

import pandas as pd

from app.domain.errors import DomainError
from app.domain.models import MarketQuery, MarketSnapshot
from app.market.normalize import (
    build_snapshot_id,
    build_snapshot_identity_payload,
    normalize_bars_dataframe,
    utc_now,
)
from app.market.session import SessionFilterReport, TradingSessionCalendar, apply_session_filter

SUPPORTED_PERIODS = frozenset({"6mo", "1y", "2y", "3y"})
SUPPORTED_INTERVAL = "1d"
SUPPORTED_INDEX = "^TWII"
SnapshotPurpose = Literal["analysis", "diagnostic"]


@dataclass(frozen=True)
class FetchResult:
    """Raw adapter output and no-data confidence."""

    frame: pd.DataFrame
    no_data_confirmed: bool


class Adapter(Protocol):
    """External adapter protocol for provider IO boundary."""

    def fetch(self, query: MarketQuery) -> FetchResult:
        """Fetch raw frame for the given query."""


class MarketDataProvider:
    """Fetch and normalize market snapshots using injected adapter."""

    def __init__(
        self,
        adapter: Adapter | Callable[[MarketQuery], FetchResult],
        *,
        provider_name: str = "yfinance",
        exchange_tz: str = "Asia/Taipei",
        currency: str = "TWD",
        adjustment_mode: str = "raw",
        session_calendar: TradingSessionCalendar | None = None,
        require_complete_session_calendar: bool = True,
    ) -> None:
        """Initialize provider with explicit source metadata and IO adapter.

        Args:
            adapter: External market IO adapter or callable.
            provider_name: Snapshot provider label.
            exchange_tz: Exchange timezone for trade dates.
            currency: Snapshot currency.
            adjustment_mode: Price adjustment mode label.
            session_calendar: Trusted trading-session source required for
                analysis-ready fetches.
            require_complete_session_calendar: When a calendar is provided,
                UNKNOWN session days raise DATA_QUALITY_ERROR.
        """
        self._adapter = adapter
        self._provider_name = provider_name
        self._exchange_tz = exchange_tz
        self._currency = currency
        self._adjustment_mode = adjustment_mode
        self._session_calendar = session_calendar
        self._require_complete_session_calendar = require_complete_session_calendar
        self.last_session_filter_report: SessionFilterReport | None = None

    def fetch_snapshot(
        self,
        query: MarketQuery,
        *,
        fetched_at: datetime | None = None,
        purpose: SnapshotPurpose = "analysis",
    ) -> MarketSnapshot:
        """Fetch normalized snapshot or raise DomainError.

        ``purpose="analysis"`` (default) is the formal analytics entry and
        requires a trusted ``session_calendar``. ``purpose="diagnostic"`` may
        return session-unvalidated bars marked ``DIAGNOSTIC_ONLY`` and must not
        be consumed by T04+ analytics without ``require_analysis_ready_snapshot``.
        """
        if purpose not in {"analysis", "diagnostic"}:
            raise DomainError(
                code="INVALID_QUERY",
                message=f"unsupported snapshot purpose: {purpose!r}",
                affected=("purpose",),
                retryable=False,
            )
        self._validate_query(query)
        if purpose == "analysis" and self._session_calendar is None:
            raise DomainError(
                code="INVALID_QUERY",
                message="analysis-ready fetch requires a trusted session_calendar",
                affected=("session_calendar",),
                retryable=False,
            )

        result = self._call_adapter(query)
        bars = normalize_bars_dataframe(result.frame, ticker=query.ticker)
        self.last_session_filter_report = None
        quality_flags: tuple[str, ...] = ()

        if purpose == "diagnostic" and self._session_calendar is None:
            if bars:
                quality_flags = ("GAP_UNKNOWN", "SESSION_UNVALIDATED", "DIAGNOSTIC_ONLY")
        elif bars and self._session_calendar is not None:
            bars, report, session_flags = apply_session_filter(
                bars,
                ticker=query.ticker,
                calendar=self._session_calendar,
                require_complete=self._require_complete_session_calendar,
            )
            self.last_session_filter_report = report
            quality_flags = tuple(
                dict.fromkeys(("GAP_UNKNOWN", *session_flags, "SESSION_VALIDATED"))
            )
            if not bars:
                raise DomainError(
                    code="DATA_QUALITY_ERROR",
                    message=(
                        "all bars excluded as non-trading after session validation; "
                        "refusing analysis-ready empty snapshot from non-empty raw feed"
                    ),
                    affected=("bars", "session_calendar"),
                    retryable=False,
                )
        elif bars:
            quality_flags = ("GAP_UNKNOWN",)

        if not bars:
            if not result.no_data_confirmed:
                raise DomainError(
                    code="PROVIDER_UNAVAILABLE",
                    message="provider returned empty data without reliable no-data evidence",
                    affected=("provider", "bars"),
                    retryable=True,
                )
            quality_flags = ("NO_DATA",)

        payload = build_snapshot_identity_payload(
            query=query,
            provider=self._provider_name,
            adjustment_mode=self._adjustment_mode,
            exchange_tz=self._exchange_tz,
            currency=self._currency,
            bars=bars,
            quality_flags=quality_flags,
        )
        snapshot_id = build_snapshot_id(payload)
        if self.last_session_filter_report is not None:
            self.last_session_filter_report = replace(
                self.last_session_filter_report,
                snapshot_id=snapshot_id,
            )
        actual_start = bars[0].date if bars else None
        actual_end = bars[-1].date if bars else None
        return MarketSnapshot(
            snapshot_id=snapshot_id,
            ticker=query.ticker,
            exchange_tz=self._exchange_tz,
            currency=self._currency,
            provider=self._provider_name,
            fetched_at=fetched_at or utc_now(),
            actual_start=actual_start,
            actual_end=actual_end,
            adjustment_mode=self._adjustment_mode,
            bars=bars,
            quality_flags=quality_flags,
        )

    @staticmethod
    def _validate_query(query: MarketQuery) -> None:
        if query.period not in SUPPORTED_PERIODS:
            raise DomainError(
                code="INVALID_QUERY",
                message=f"unsupported period: {query.period!r}",
                affected=("period",),
                retryable=False,
            )
        if query.interval != SUPPORTED_INTERVAL:
            raise DomainError(
                code="INVALID_QUERY",
                message=f"unsupported interval: {query.interval!r}",
                affected=("interval",),
                retryable=False,
            )
        if query.auto_adjust is not False:
            raise DomainError(
                code="INVALID_QUERY",
                message="auto_adjust must be False for T03 raw price contract",
                affected=("auto_adjust",),
                retryable=False,
            )
        ticker = query.ticker
        if ticker == SUPPORTED_INDEX:
            return
        if ticker.endswith(".TW") or ticker.endswith(".TWO"):
            return
        raise DomainError(
            code="INVALID_TICKER",
            message=f"unsupported ticker market scope: {ticker!r}",
            affected=("ticker",),
            retryable=False,
        )

    def _call_adapter(self, query: MarketQuery) -> FetchResult:
        # Adapter owns third-party specific mapping; provider enforces public boundary.
        try:
            if callable(self._adapter) and not hasattr(self._adapter, "fetch"):
                return self._adapter(query)
            return self._adapter.fetch(query)
        except DomainError:
            raise
        except TimeoutError as exc:
            raise DomainError(
                code="TIMEOUT",
                message=f"market provider timeout: {exc}",
                affected=("provider",),
                retryable=True,
            ) from exc
        except ConnectionError as exc:
            raise DomainError(
                code="NETWORK_ERROR",
                message=f"network error during market fetch: {exc}",
                affected=("provider",),
                retryable=True,
            ) from exc
        except Exception as exc:
            raise DomainError(
                code="ADAPTER_ERROR",
                message=f"adapter execution failed: {exc}",
                affected=("provider",),
                retryable=False,
            ) from exc
