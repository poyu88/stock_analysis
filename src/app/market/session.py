"""Injectable trading-session classification for effective bar filtering."""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from datetime import date
from enum import StrEnum
from typing import Protocol

from app.domain.errors import DomainError
from app.domain.models import Bar, MarketSnapshot


class SessionDayKind(StrEnum):
    """Classification of a calendar date for session filtering."""

    TRADING = "TRADING"
    NON_TRADING = "NON_TRADING"
    UNKNOWN = "UNKNOWN"


class TradingSessionCalendar(Protocol):
    """Trusted trading-session source used by Normalizer/Provider boundary."""

    @property
    def source_id(self) -> str:
        """Stable identifier of the calendar evidence source."""

    def classify(self, day: date) -> SessionDayKind:
        """Classify one date."""

    def non_trading_reason(self, day: date) -> str | None:
        """Return exclusion reason when day is NON_TRADING."""


@dataclass(frozen=True)
class SessionExclusion:
    """One excluded non-trading bar with traceable reason."""

    bar_date: date
    reason: str
    source_id: str


@dataclass(frozen=True)
class SessionFilterReport:
    """Traceable session-filter outcome for quality evidence."""

    ticker: str
    source_id: str
    raw_bar_count: int
    excluded: tuple[SessionExclusion, ...]
    effective_bar_count: int
    snapshot_id: str | None = None


@dataclass(frozen=True)
class LookupTradingSessionCalendar:
    """Weekend + explicit non-trading lookup calendar.

    Weekends are always NON_TRADING. Explicit map covers holidays/typhoon/etc.
    Remaining weekdays are UNKNOWN unless ``assume_unlisted_weekdays_trading``
    is explicitly enabled for synthetic fixtures.

    Analysis-ready production paths should prefer
    ``CoveredTradingDaysCalendar`` with an explicit confirmed trading-day set.
    """

    non_trading_days: Mapping[date, str]
    source_id: str
    assume_unlisted_weekdays_trading: bool = False

    def classify(self, day: date) -> SessionDayKind:
        """Classify using weekend rule then explicit lookup."""
        if day.weekday() >= 5:
            return SessionDayKind.NON_TRADING
        if day in self.non_trading_days:
            return SessionDayKind.NON_TRADING
        if self.assume_unlisted_weekdays_trading:
            return SessionDayKind.TRADING
        return SessionDayKind.UNKNOWN

    def non_trading_reason(self, day: date) -> str | None:
        """Return reason for a NON_TRADING day."""
        if day.weekday() >= 5:
            return "WEEKEND"
        return self.non_trading_days.get(day)


@dataclass(frozen=True)
class CoveredTradingDaysCalendar:
    """Calendar backed by confirmed trading days and an explicit coverage window.

    Within ``[coverage_start, coverage_end]``:
    - weekend => NON_TRADING
    - date in ``trading_days`` => TRADING
    - other weekdays => NON_TRADING (confirmed closed/absent in source set)

    Outside the coverage window => UNKNOWN (must not be treated as verified).
    """

    trading_days: frozenset[date]
    coverage_start: date
    coverage_end: date
    source_id: str

    def classify(self, day: date) -> SessionDayKind:
        """Classify one date against confirmed trading-day coverage."""
        if day < self.coverage_start or day > self.coverage_end:
            return SessionDayKind.UNKNOWN
        if day.weekday() >= 5:
            return SessionDayKind.NON_TRADING
        if day in self.trading_days:
            return SessionDayKind.TRADING
        return SessionDayKind.NON_TRADING

    def non_trading_reason(self, day: date) -> str | None:
        """Return reason for a NON_TRADING day inside coverage."""
        if day < self.coverage_start or day > self.coverage_end:
            return None
        if day.weekday() >= 5:
            return "WEEKEND"
        if day not in self.trading_days:
            return "NOT_IN_CONFIRMED_TRADING_DAYS"
        return None


def calendar_from_official_trading_days(
    trading_days: Iterable[date],
    *,
    source_id: str,
    coverage_start: date | None = None,
    coverage_end: date | None = None,
) -> CoveredTradingDaysCalendar:
    """Build a covered calendar from confirmed exchange trading dates.

    Args:
        trading_days: Confirmed trading dates from a trusted source.
        source_id: Traceable source identifier (for example TWSE/TPEx evidence).
        coverage_start: Inclusive coverage start; defaults to min(trading_days).
        coverage_end: Inclusive coverage end; defaults to max(trading_days).

    Returns:
        CoveredTradingDaysCalendar suitable for analysis-ready filtering.

    Raises:
        DomainError: When the trading-day set is empty or coverage is invalid.
    """
    days = frozenset(trading_days)
    if not days:
        raise DomainError(
            code="INVALID_QUERY",
            message="official trading-day calendar requires a non-empty day set",
            affected=("session_calendar",),
            retryable=False,
        )
    start = coverage_start if coverage_start is not None else min(days)
    end = coverage_end if coverage_end is not None else max(days)
    if end < start:
        raise DomainError(
            code="INVALID_QUERY",
            message="session calendar coverage_end must be >= coverage_start",
            affected=("session_calendar",),
            retryable=False,
        )
    return CoveredTradingDaysCalendar(
        trading_days=days,
        coverage_start=start,
        coverage_end=end,
        source_id=source_id,
    )


def apply_session_filter(
    bars: tuple[Bar, ...],
    *,
    ticker: str,
    calendar: TradingSessionCalendar,
    require_complete: bool = True,
) -> tuple[tuple[Bar, ...], SessionFilterReport, tuple[str, ...]]:
    """Exclude confirmed non-trading bars and renumber ``bar_idx``.

    Args:
        bars: Candidate bars already OHLC-normalized and date-sorted.
        ticker: Ticker for audit metadata.
        calendar: Injectable trusted session source.
        require_complete: When True, UNKNOWN days raise DATA_QUALITY_ERROR.

    Returns:
        Filtered bars, exclusion report, and quality flag deltas.
    """
    kept: list[Bar] = []
    excluded: list[SessionExclusion] = []
    for bar in bars:
        kind = calendar.classify(bar.date)
        if kind is SessionDayKind.NON_TRADING:
            reason = calendar.non_trading_reason(bar.date) or "NON_TRADING"
            excluded.append(
                SessionExclusion(
                    bar_date=bar.date,
                    reason=reason,
                    source_id=calendar.source_id,
                )
            )
            continue
        if kind is SessionDayKind.UNKNOWN:
            if require_complete:
                raise DomainError(
                    code="DATA_QUALITY_ERROR",
                    message=(
                        "trading-session calendar cannot confirm "
                        f"{bar.date.isoformat()} for {ticker!r}"
                    ),
                    affected=("bars", "session_calendar"),
                    retryable=False,
                )
            kept.append(bar)
            continue
        kept.append(bar)

    renumbered = tuple(
        Bar(
            date=item.date,
            bar_idx=idx,
            open=item.open,
            high=item.high,
            low=item.low,
            close=item.close,
            volume=item.volume,
        )
        for idx, item in enumerate(kept)
    )
    report = SessionFilterReport(
        ticker=ticker,
        source_id=calendar.source_id,
        raw_bar_count=len(bars),
        excluded=tuple(excluded),
        effective_bar_count=len(renumbered),
    )
    flags: list[str] = []
    if excluded:
        flags.append("NON_TRADING_BAR_EXCLUDED")
    return renumbered, report, tuple(flags)


def require_analysis_ready_snapshot(snapshot: MarketSnapshot) -> None:
    """Refuse snapshots that are diagnostic or session-unvalidated.

    Downstream analytics (T04+) should call this guard before consuming bars.
    """
    flags = set(snapshot.quality_flags)
    if "DIAGNOSTIC_ONLY" in flags or "SESSION_UNVALIDATED" in flags:
        raise DomainError(
            code="DATA_QUALITY_ERROR",
            message="snapshot is not analysis-ready (diagnostic/unvalidated session)",
            affected=("quality_flags", "bars"),
            retryable=False,
        )
    if snapshot.bars and "SESSION_VALIDATED" not in flags:
        raise DomainError(
            code="DATA_QUALITY_ERROR",
            message="snapshot lacks SESSION_VALIDATED quality flag for analysis use",
            affected=("quality_flags", "bars"),
            retryable=False,
        )
