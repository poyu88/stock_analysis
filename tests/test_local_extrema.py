"""Independent Golden Cases for T04 local extrema (FR-03 / V03 / D02-T04).

Expectations are hand-derived from the approved Owner contract. Synthetic OHLC
only — not real-market UAT.
"""

from __future__ import annotations

from datetime import UTC, date, datetime, timedelta

import pytest

from app.analytics.extrema import (
    ALGORITHM_VERSION,
    PivotSet,
    detect_local_extrema,
    local_extrema_series_id,
    make_local_extrema_config,
)
from app.domain.errors import DomainError
from app.domain.models import (
    AnalysisConfig,
    AnalysisMethod,
    Bar,
    MarketSnapshot,
    PivotSource,
    PivotStatus,
    PivotType,
)


def _bar(
    day: date,
    bar_idx: int,
    *,
    high: float,
    low: float,
    open_: float | None = None,
    close: float | None = None,
) -> Bar:
    """Build a valid Bar with open/close inside [low, high]."""
    mid = (high + low) / 2.0
    return Bar(
        date=day,
        bar_idx=bar_idx,
        open=open_ if open_ is not None else mid,
        high=high,
        low=low,
        close=close if close is not None else mid,
        volume=1000,
    )


def _trading_days(start: date, count: int) -> list[date]:
    """Generate ``count`` weekdays starting at ``start`` (skips Sat/Sun)."""
    days: list[date] = []
    cursor = start
    while len(days) < count:
        if cursor.weekday() < 5:
            days.append(cursor)
        cursor += timedelta(days=1)
    return days


def _snapshot_from_hl(
    highs: list[float],
    lows: list[float],
    *,
    snapshot_id: str = "synthetic-le-001",
    ticker: str = "2330.TW",
    start: date = date(2024, 1, 2),
    quality_flags: tuple[str, ...] = ("SESSION_VALIDATED",),
) -> MarketSnapshot:
    """Build analysis-ready snapshot from parallel high/low sequences."""
    assert len(highs) == len(lows)
    days = _trading_days(start, len(highs))
    bars = tuple(_bar(days[i], i, high=highs[i], low=lows[i]) for i in range(len(highs)))
    return MarketSnapshot(
        snapshot_id=snapshot_id,
        ticker=ticker,
        exchange_tz="Asia/Taipei",
        currency="TWD",
        provider="synthetic",
        fetched_at=datetime(2024, 6, 1, 0, 0, tzinfo=UTC),
        actual_start=bars[0].date if bars else None,
        actual_end=bars[-1].date if bars else None,
        adjustment_mode="raw",
        bars=bars,
        quality_flags=quality_flags,
    )


def _empty_ready_snapshot() -> MarketSnapshot:
    return MarketSnapshot(
        snapshot_id="synthetic-le-empty",
        ticker="2330.TW",
        exchange_tz="Asia/Taipei",
        currency="TWD",
        provider="synthetic",
        fetched_at=datetime(2024, 6, 1, 0, 0, tzinfo=UTC),
        actual_start=None,
        actual_end=None,
        adjustment_mode="raw",
        bars=(),
        quality_flags=("NO_DATA",),
    )


def _cfg(window: int) -> AnalysisConfig:
    return make_local_extrema_config(window)


def _by_type(pivots: PivotSet, pivot_type: PivotType) -> list:
    return [p for p in pivots if p.type is pivot_type]


# ---------------------------------------------------------------------------
# LE-01: single clear high (CONFIRMED)
# ---------------------------------------------------------------------------
def test_le01_single_confirmed_high() -> None:
    """SPEC §5 / V03 / D02-T04: unique peak with full left+right window.

    Hand oracle (n=2):
      idx: 0  1  2  3  4
      H:   10 11 15 12 10
    Only i=2: left 15>=11,15>=10; right 15>=12,15>=10 → CONFIRMED.
    confirmed_at = date of idx 4.
    """
    snap = _snapshot_from_hl(
        highs=[10, 11, 15, 12, 10],
        lows=[9, 10, 14, 11, 9],
    )
    pivots = detect_local_extrema(snap, _cfg(2))
    highs = _by_type(pivots, PivotType.HIGH)
    assert len(highs) == 1
    pivot = highs[0]
    assert pivot.bar_idx == 2
    assert pivot.price == 15.0
    assert pivot.date == snap.bars[2].date
    assert pivot.status is PivotStatus.CONFIRMED
    assert pivot.confirmed_at_date == snap.bars[4].date
    assert pivot.source is PivotSource.AUTO
    assert pivot.window == 2


# ---------------------------------------------------------------------------
# LE-02: single clear low (CONFIRMED)
# ---------------------------------------------------------------------------
def test_le02_single_confirmed_low() -> None:
    """Hand oracle (n=2): unique trough at idx 2 with L=[10,9,5,8,10]."""
    snap = _snapshot_from_hl(
        highs=[11, 10, 6, 9, 11],
        lows=[10, 9, 5, 8, 10],
    )
    lows = _by_type(detect_local_extrema(snap, _cfg(2)), PivotType.LOW)
    assert len(lows) == 1
    pivot = lows[0]
    assert pivot.bar_idx == 2
    assert pivot.price == 5.0
    assert pivot.status is PivotStatus.CONFIRMED
    assert pivot.confirmed_at_date == snap.bars[4].date


# ---------------------------------------------------------------------------
# LE-03: multiple highs and lows (no alternation required)
# ---------------------------------------------------------------------------
def test_le03_multiple_extrema_no_alternation() -> None:
    """Two highs and two lows; consecutive same-type allowed (no ZigZag filter).

    n=1 highs [3,5,4,6,4]:
      i=1: 5>=3,5>=4 → H CONFIRMED
      i=3: 6>=4,6>=4 → H CONFIRMED
    lows [2,1,3,0.5,3]:
      i=1: 1<=2,1<=3 → L CONFIRMED
      i=3: 0.5<=3,0.5<=3 → L CONFIRMED
    """
    snap = _snapshot_from_hl(
        highs=[3, 5, 4, 6, 4],
        lows=[2, 1, 3, 0.5, 3],
    )
    pivots = detect_local_extrema(snap, _cfg(1))
    high_idx = [p.bar_idx for p in _by_type(pivots, PivotType.HIGH)]
    low_idx = [p.bar_idx for p in _by_type(pivots, PivotType.LOW)]
    assert high_idx == [1, 3]
    assert low_idx == [1, 3]


# ---------------------------------------------------------------------------
# LE-04 / LE-05: monotone series → trailing PROVISIONAL only
# ---------------------------------------------------------------------------
def test_le04_monotone_up_trailing_provisional_high() -> None:
    """Strictly rising highs; last bar is PROVISIONAL high (vacuous right).

    n=2, H=[1,2,3,4,5]:
      CONFIRMED candidates need full right — none (each interior loses to right).
      i=4: left 5>=4,5>=3; right empty → PROVISIONAL HIGH.
    """
    snap = _snapshot_from_hl(
        highs=[1, 2, 3, 4, 5],
        lows=[0.5, 1.5, 2.5, 3.5, 4.5],
    )
    highs = _by_type(detect_local_extrema(snap, _cfg(2)), PivotType.HIGH)
    assert len(highs) == 1
    assert highs[0].bar_idx == 4
    assert highs[0].status is PivotStatus.PROVISIONAL
    assert highs[0].confirmed_at_date is None
    assert highs[0].price == 5.0


def test_le05_monotone_down_trailing_provisional_low() -> None:
    """Strictly falling lows; last bar PROVISIONAL low."""
    snap = _snapshot_from_hl(
        highs=[5.5, 4.5, 3.5, 2.5, 1.5],
        lows=[5, 4, 3, 2, 1],
    )
    lows = _by_type(detect_local_extrema(snap, _cfg(2)), PivotType.LOW)
    assert len(lows) == 1
    assert lows[0].bar_idx == 4
    assert lows[0].status is PivotStatus.PROVISIONAL
    assert lows[0].confirmed_at_date is None


# ---------------------------------------------------------------------------
# LE-06 / LE-07: equal / platform extrema — keep all
# ---------------------------------------------------------------------------
def test_le06_fully_equal_prices_keep_all_platform_points() -> None:
    """All highs equal → every i>=n that has comparisons satisfied is kept."""
    snap = _snapshot_from_hl(
        highs=[10, 10, 10, 10, 10],
        lows=[9, 9, 9, 9, 9],
    )
    highs = _by_type(detect_local_extrema(snap, _cfg(2)), PivotType.HIGH)
    # i=2 CONFIRMED (full right); i=3,4 PROVISIONAL
    assert [p.bar_idx for p in highs] == [2, 3, 4]
    assert highs[0].status is PivotStatus.CONFIRMED
    assert highs[0].confirmed_at_date == snap.bars[4].date
    assert highs[1].status is PivotStatus.PROVISIONAL
    assert highs[2].status is PivotStatus.PROVISIONAL


def test_le07_contiguous_plateau_keeps_all_equal_highs() -> None:
    """Plateau 10,10,10 surrounded by 5s; n=2 keeps all three plateau bars."""
    snap = _snapshot_from_hl(
        highs=[5, 5, 10, 10, 10, 5, 5],
        lows=[4, 4, 9, 9, 9, 4, 4],
    )
    highs = _by_type(detect_local_extrema(snap, _cfg(2)), PivotType.HIGH)
    assert [p.bar_idx for p in highs] == [2, 3, 4]
    assert all(p.status is PivotStatus.CONFIRMED for p in highs)
    assert all(p.price == 10.0 for p in highs)


# ---------------------------------------------------------------------------
# LE-08: non-contiguous equal highs
# ---------------------------------------------------------------------------
def test_le08_noncontiguous_equal_highs_both_kept() -> None:
    """H=[5,10,5,10,5], n=1 → HIGH at 1 and 3."""
    snap = _snapshot_from_hl(
        highs=[5, 10, 5, 10, 5],
        lows=[4, 9, 4, 9, 4],
    )
    highs = _by_type(detect_local_extrema(snap, _cfg(1)), PivotType.HIGH)
    assert [p.bar_idx for p in highs] == [1, 3]
    assert all(p.price == 10.0 for p in highs)
    assert all(p.status is PivotStatus.CONFIRMED for p in highs)


# ---------------------------------------------------------------------------
# LE-09 / LE-10: boundaries
# ---------------------------------------------------------------------------
def test_le09_left_incomplete_skips_candidate() -> None:
    """Peak at idx 0/1 with n=2 must not emit (left window incomplete)."""
    snap = _snapshot_from_hl(
        highs=[20, 19, 10, 10, 10],
        lows=[18, 17, 9, 9, 9],
    )
    highs = _by_type(detect_local_extrema(snap, _cfg(2)), PivotType.HIGH)
    assert all(p.bar_idx >= 2 for p in highs)
    assert 0 not in [p.bar_idx for p in highs]
    assert 1 not in [p.bar_idx for p in highs]


def test_le10_right_incomplete_emits_provisional() -> None:
    """n=2, H=[5,6,10,7]: i=2 has full left, one right bar → PROVISIONAL."""
    snap = _snapshot_from_hl(
        highs=[5, 6, 10, 7],
        lows=[4, 5, 9, 6],
    )
    highs = _by_type(detect_local_extrema(snap, _cfg(2)), PivotType.HIGH)
    assert len(highs) == 1
    assert highs[0].bar_idx == 2
    assert highs[0].status is PivotStatus.PROVISIONAL
    assert highs[0].confirmed_at_date is None
    assert highs[0].price == 10.0


# ---------------------------------------------------------------------------
# LE-11 / LE-12: empty and short sequences
# ---------------------------------------------------------------------------
def test_le11_empty_snapshot_returns_empty_pivotset() -> None:
    pivots = detect_local_extrema(_empty_ready_snapshot(), _cfg(5))
    assert pivots == ()
    assert isinstance(pivots, tuple)


def test_le12_short_series_can_still_yield_provisional() -> None:
    """len=3 < 2*2+1 but i=2 can be PROVISIONAL high if left window holds."""
    snap = _snapshot_from_hl(
        highs=[1, 2, 5],
        lows=[0.5, 1.5, 4],
    )
    highs = _by_type(detect_local_extrema(snap, _cfg(2)), PivotType.HIGH)
    assert len(highs) == 1
    assert highs[0].bar_idx == 2
    assert highs[0].status is PivotStatus.PROVISIONAL


def test_le12b_too_short_for_any_left_window_returns_empty() -> None:
    """len=2, n=2 → no index with full left window."""
    snap = _snapshot_from_hl(highs=[1, 9], lows=[0.5, 8])
    assert detect_local_extrema(snap, _cfg(2)) == ()


# ---------------------------------------------------------------------------
# LE-13: independent windows
# ---------------------------------------------------------------------------
def test_le13_different_windows_are_independent() -> None:
    snap = _snapshot_from_hl(
        highs=[5, 6, 10, 6, 5, 4, 3],
        lows=[4, 5, 9, 5, 4, 3, 2],
    )
    w1 = detect_local_extrema(snap, _cfg(1))
    w2 = detect_local_extrema(snap, _cfg(2))
    assert {p.window for p in w1} == {1}
    assert {p.window for p in w2} == {2}
    assert local_extrema_series_id(snap.ticker, 1, ALGORITHM_VERSION) != (
        local_extrema_series_id(snap.ticker, 2, ALGORITHM_VERSION)
    )
    # Peak at 2 is HIGH for both; series_id/window differ.
    h1 = [p for p in w1 if p.type is PivotType.HIGH and p.bar_idx == 2]
    h2 = [p for p in w2 if p.type is PivotType.HIGH and p.bar_idx == 2]
    assert len(h1) == 1 and len(h2) == 1
    assert h1[0].series_id != h2[0].series_id


# ---------------------------------------------------------------------------
# LE-14: calendar gaps use bar_idx distance, not calendar days
# ---------------------------------------------------------------------------
def test_le14_weekend_gaps_use_bar_index_not_calendar() -> None:
    """Dates skip Sat/Sun; window still counts adjacent bar_idx neighbors."""
    # Explicit dates with a weekend gap between idx1 Friday and idx2 Monday.
    days = [
        date(2024, 1, 4),  # Thu
        date(2024, 1, 5),  # Fri
        date(2024, 1, 8),  # Mon (calendar gap 2 days)
        date(2024, 1, 9),  # Tue
        date(2024, 1, 10),  # Wed
    ]
    highs = [5.0, 6.0, 10.0, 6.0, 5.0]
    lows = [4.0, 5.0, 9.0, 5.0, 4.0]
    bars = tuple(_bar(days[i], i, high=highs[i], low=lows[i]) for i in range(5))
    snap = MarketSnapshot(
        snapshot_id="synthetic-le-weekend",
        ticker="2330.TW",
        exchange_tz="Asia/Taipei",
        currency="TWD",
        provider="synthetic",
        fetched_at=datetime(2024, 6, 1, 0, 0, tzinfo=UTC),
        actual_start=days[0],
        actual_end=days[-1],
        adjustment_mode="raw",
        bars=bars,
        quality_flags=("SESSION_VALIDATED",),
    )
    highs_p = _by_type(detect_local_extrema(snap, _cfg(2)), PivotType.HIGH)
    assert len(highs_p) == 1
    assert highs_p[0].bar_idx == 2
    assert highs_p[0].status is PivotStatus.CONFIRMED
    # Right neighbor distance is 2 bars, not calendar days to confirmed_at.
    assert highs_p[0].confirmed_at_date == days[4]


# ---------------------------------------------------------------------------
# LE-15: same bar HIGH + LOW
# ---------------------------------------------------------------------------
def test_le15_same_bar_high_and_low_both_kept() -> None:
    """Wide-range bar is both local high and local low (n=2)."""
    snap = _snapshot_from_hl(
        highs=[10, 11, 20, 11, 10],
        lows=[9, 8, 5, 8, 9],
    )
    pivots = detect_local_extrema(snap, _cfg(2))
    at_2 = [p for p in pivots if p.bar_idx == 2]
    types = {p.type for p in at_2}
    assert types == {PivotType.HIGH, PivotType.LOW}
    high = next(p for p in at_2 if p.type is PivotType.HIGH)
    low = next(p for p in at_2 if p.type is PivotType.LOW)
    assert high.price == 20.0
    assert low.price == 5.0
    # Deterministic sort: same bar_idx → HIGH before LOW.
    idxs = [(p.bar_idx, p.type) for p in pivots if p.bar_idx == 2]
    assert idxs == [(2, PivotType.HIGH), (2, PivotType.LOW)]


# ---------------------------------------------------------------------------
# LE-16: reject non analysis-ready
# ---------------------------------------------------------------------------
def test_le16_rejects_diagnostic_snapshot() -> None:
    snap = _snapshot_from_hl(
        highs=[1, 2, 3, 2, 1],
        lows=[0.5, 1, 2, 1, 0.5],
        quality_flags=("DIAGNOSTIC_ONLY", "SESSION_UNVALIDATED"),
    )
    with pytest.raises(DomainError) as excinfo:
        detect_local_extrema(snap, _cfg(1))
    assert excinfo.value.code == "DATA_QUALITY_ERROR"


def test_le16b_rejects_non_empty_without_session_validated() -> None:
    snap = _snapshot_from_hl(
        highs=[1, 2, 3, 2, 1],
        lows=[0.5, 1, 2, 1, 0.5],
        quality_flags=("GAP_UNKNOWN",),
    )
    with pytest.raises(DomainError) as excinfo:
        detect_local_extrema(snap, _cfg(1))
    assert excinfo.value.code == "DATA_QUALITY_ERROR"


def test_le16c_rejects_non_local_extrema_config() -> None:
    from decimal import Decimal

    snap = _snapshot_from_hl(highs=[1, 2, 3], lows=[0.5, 1, 2])
    bad = AnalysisConfig(
        method=AnalysisMethod.ZIGZAG,
        window=None,
        threshold=Decimal("0.05"),
        override_ranges=(),
        algorithm_version="zz-1",
    )
    with pytest.raises(DomainError) as excinfo:
        detect_local_extrema(snap, bad)
    assert excinfo.value.code == "INVALID_STRUCTURE"


# ---------------------------------------------------------------------------
# OR-T04-N3: algorithm_version must match implemented algorithm
# ---------------------------------------------------------------------------
def test_or_t04_n3_matching_algorithm_version_accepted() -> None:
    """Matching ALGORITHM_VERSION runs and stamps pivots consistently."""
    snap = _snapshot_from_hl(
        highs=[5, 6, 10, 6, 5],
        lows=[4, 5, 9, 5, 4],
        snapshot_id="snap-ver-ok",
    )
    cfg = AnalysisConfig(
        method=AnalysisMethod.LOCAL_EXTREMA,
        window=2,
        threshold=None,
        override_ranges=(),
        algorithm_version=ALGORITHM_VERSION,
    )
    pivots = detect_local_extrema(snap, cfg)
    assert pivots
    expected_series = local_extrema_series_id(snap.ticker, 2, ALGORITHM_VERSION)
    for pivot in pivots:
        assert pivot.algorithm_version == ALGORITHM_VERSION
        assert pivot.series_id == expected_series
        assert ALGORITHM_VERSION in pivot.pivot_id


def test_or_t04_n3_mismatched_algorithm_version_rejected() -> None:
    """Foreign algorithm_version must not silently label v1 output."""
    snap = _snapshot_from_hl(
        highs=[5, 6, 10, 6, 5],
        lows=[4, 5, 9, 5, 4],
        snapshot_id="snap-ver-bad",
    )
    bad = AnalysisConfig(
        method=AnalysisMethod.LOCAL_EXTREMA,
        window=2,
        threshold=None,
        override_ranges=(),
        algorithm_version="local-extrema-v999",
    )
    with pytest.raises(DomainError) as excinfo:
        detect_local_extrema(snap, bad)
    assert excinfo.value.code == "INVALID_VALUE"
    assert "algorithm_version" in excinfo.value.affected


def test_or_t04_n3_version_ids_stable_across_reruns() -> None:
    """Same matching config yields identical IDs on repeated runs."""
    snap = _snapshot_from_hl(
        highs=[5, 6, 10, 6, 5],
        lows=[4, 5, 9, 5, 4],
        snapshot_id="snap-ver-stable",
    )
    cfg = make_local_extrema_config(2)
    first = detect_local_extrema(snap, cfg)
    second = detect_local_extrema(snap, cfg)
    assert first == second
    assert all(p.algorithm_version == ALGORITHM_VERSION for p in first)


# ---------------------------------------------------------------------------
# LE-17 / LE-18: idempotency, IDs, fields, sort, dedupe
# ---------------------------------------------------------------------------
def test_le17_repeated_runs_are_identical() -> None:
    snap = _snapshot_from_hl(
        highs=[5, 6, 10, 6, 5, 8, 4],
        lows=[4, 5, 9, 5, 4, 7, 3],
    )
    a = detect_local_extrema(snap, _cfg(2))
    b = detect_local_extrema(snap, _cfg(2))
    assert a == b


def test_le18_pivot_fields_ids_sort_and_no_duplicate_same_type() -> None:
    snap = _snapshot_from_hl(
        highs=[5, 6, 10, 6, 5],
        lows=[4, 5, 9, 5, 4],
        snapshot_id="snap-id-fields",
    )
    cfg = _cfg(2)
    pivots = detect_local_extrema(snap, cfg)
    assert pivots
    series_id = local_extrema_series_id(snap.ticker, 2, ALGORITHM_VERSION)
    for pivot in pivots:
        assert pivot.ticker == snap.ticker
        assert pivot.snapshot_id == snap.snapshot_id
        assert pivot.series_id == series_id
        assert pivot.source is PivotSource.AUTO
        assert pivot.window == 2
        assert pivot.threshold is None
        assert pivot.algorithm_version == ALGORITHM_VERSION
        assert pivot.pivot_id == (
            f"{snap.snapshot_id}|{series_id}|{pivot.bar_idx}|{pivot.type.value}"
        )
    # Sorted by (bar_idx, type) with HIGH before LOW.
    keys = [(p.bar_idx, p.type.value) for p in pivots]
    assert keys == sorted(keys)
    # No duplicate (bar_idx, type).
    assert len(keys) == len(set(keys))


# ---------------------------------------------------------------------------
# Recompute: PROVISIONAL → CONFIRMED / disappears
# ---------------------------------------------------------------------------
def test_provisional_becomes_confirmed_when_right_window_fills() -> None:
    """Extend series so former PROVISIONAL peak becomes CONFIRMED."""
    short = _snapshot_from_hl(
        highs=[5, 6, 10, 7],
        lows=[4, 5, 9, 6],
        snapshot_id="snap-short",
    )
    short_highs = _by_type(detect_local_extrema(short, _cfg(2)), PivotType.HIGH)
    assert len(short_highs) == 1
    assert short_highs[0].status is PivotStatus.PROVISIONAL

    longer = _snapshot_from_hl(
        highs=[5, 6, 10, 7, 4],
        lows=[4, 5, 9, 6, 3],
        snapshot_id="snap-longer",
    )
    long_highs = _by_type(detect_local_extrema(longer, _cfg(2)), PivotType.HIGH)
    peak = next(p for p in long_highs if p.bar_idx == 2)
    assert peak.status is PivotStatus.CONFIRMED
    assert peak.confirmed_at_date == longer.bars[4].date


def test_provisional_disappears_when_later_bar_breaks_condition() -> None:
    """New higher right bar invalidates previous provisional peak."""
    short = _snapshot_from_hl(
        highs=[5, 6, 10, 7],
        lows=[4, 5, 9, 6],
        snapshot_id="snap-short-2",
    )
    assert any(
        p.bar_idx == 2 and p.status is PivotStatus.PROVISIONAL
        for p in detect_local_extrema(short, _cfg(2))
        if p.type is PivotType.HIGH
    )
    broken = _snapshot_from_hl(
        highs=[5, 6, 10, 7, 12],
        lows=[4, 5, 9, 6, 11],
        snapshot_id="snap-broken",
    )
    highs = _by_type(detect_local_extrema(broken, _cfg(2)), PivotType.HIGH)
    assert all(p.bar_idx != 2 for p in highs)


def test_default_ui_windows_accepted() -> None:
    """API accepts any positive int; defaults 5/10/20/60 are valid."""
    # Need enough bars for left window of 60 → at least 61 positive-priced bars.
    highs = [float(i + 1) for i in range(61)]
    lows = [h - 0.5 for h in highs]
    snap = _snapshot_from_hl(highs=highs, lows=lows)
    for window in (5, 10, 20, 60):
        pivots = detect_local_extrema(snap, _cfg(window))
        assert isinstance(pivots, tuple)
        # Rising series → trailing provisional high at last index.
        highs_p = _by_type(pivots, PivotType.HIGH)
        assert highs_p[-1].bar_idx == 60
        assert highs_p[-1].status is PivotStatus.PROVISIONAL
