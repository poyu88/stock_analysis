"""Independent Golden Cases for T05 ZigZag (FR-04 / V04 / D02-T05).

Expectations are hand-derived from the Owner-approved SPEC §5.2 contract.
Synthetic OHLC only — not real-market UAT. Exact-set assertions preferred.
"""

from __future__ import annotations

from datetime import UTC, date, datetime, timedelta
from decimal import Decimal, getcontext

import pytest

import app.analytics as analytics
from app.analytics.zigzag import (
    ALGORITHM_VERSION,
    PivotSet,
    detect_zigzag,
    make_zigzag_config,
    normalize_threshold_token,
    zigzag_series_id,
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
    snapshot_id: str = "synthetic-zz-001",
    ticker: str = "2330.TW",
    start: date = date(2024, 1, 2),
    quality_flags: tuple[str, ...] = ("SESSION_VALIDATED",),
) -> MarketSnapshot:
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
        snapshot_id="synthetic-zz-empty",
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


def _cfg(threshold: str | Decimal = "0.05") -> AnalysisConfig:
    value = threshold if isinstance(threshold, Decimal) else Decimal(threshold)
    return make_zigzag_config(value)


def _expect(
    bar_idx: int,
    pivot_type: PivotType,
    price: float,
    status: PivotStatus,
    confirmed_at: date | None,
) -> tuple[int, PivotType, float, PivotStatus, date | None]:
    return (bar_idx, pivot_type, price, status, confirmed_at)


def _as_tuples(pivots: PivotSet) -> list[tuple[int, PivotType, float, PivotStatus, date | None]]:
    return [(p.bar_idx, p.type, p.price, p.status, p.confirmed_at_date) for p in pivots]


def _assert_exact(pivots: PivotSet, expected: list[tuple]) -> None:
    """Exact-set: length, order, type, price, status, confirmed_at."""
    assert _as_tuples(pivots) == expected
    # Alternation + strict bar_idx increase when non-empty
    for index in range(len(pivots) - 1):
        prev = pivots[index]
        curr = pivots[index + 1]
        assert curr.bar_idx > prev.bar_idx
        assert curr.type is not prev.type


# ---------------------------------------------------------------------------
# ZZ-01 / ZZ-02: empty / single bar / no direction
# ---------------------------------------------------------------------------
def test_zz01_empty_snapshot_returns_empty() -> None:
    assert detect_zigzag(_empty_ready_snapshot(), _cfg()) == ()


def test_zz02_single_bar_returns_empty() -> None:
    snap = _snapshot_from_hl(highs=[100.0], lows=[99.0])
    assert detect_zigzag(snap, _cfg()) == ()


def test_zz02b_neutral_never_reaches_threshold_returns_empty() -> None:
    """Oscillation inside ±5% of init — never establishes direction."""
    snap = _snapshot_from_hl(
        highs=[100.0, 102.0, 101.0, 103.0, 102.5],
        lows=[99.0, 98.5, 99.0, 100.0, 99.5],
    )
    # From low 99, need high>=103.95; from high 100 then 103, need low<=95. etc.
    # Max high 103 < 99*1.05=103.95 if low drifts… after bar1 low=98.5 high=102:
    # still 102 < 98.5*1.05=103.425; down 98.5 <= 100*0.95=95? no.
    assert detect_zigzag(snap, _cfg("0.05")) == ()


# ---------------------------------------------------------------------------
# ZZ-03 / ZZ-04: monotone with direction + provisional (Owner correction)
# ---------------------------------------------------------------------------
def test_zz03_monotone_up_confirmed_low_and_provisional_high() -> None:
    """Rising through +5% from bar0 low → CONFIRMED LOW@0 + PROVISIONAL HIGH@end.

    Hand oracle (p=0.05):
      0: H100 L100  NEUTRAL init
      1: H106 L100  up 106>=105 → CONFIRM LOW@0 @d1; UP high@1=106
      2: H110 L108  new high → high@2=110
      3: H115 L112  new high → high@3=115
      end: PROVISIONAL HIGH@3
    """
    snap = _snapshot_from_hl(
        highs=[100.0, 106.0, 110.0, 115.0],
        lows=[100.0, 100.0, 108.0, 112.0],
    )
    pivots = detect_zigzag(snap, _cfg("0.05"))
    _assert_exact(
        pivots,
        [
            _expect(
                bar_idx=0,
                pivot_type=PivotType.LOW,
                price=100.0,
                status=PivotStatus.CONFIRMED,
                confirmed_at=snap.bars[1].date,
            ),
            _expect(
                bar_idx=3,
                pivot_type=PivotType.HIGH,
                price=115.0,
                status=PivotStatus.PROVISIONAL,
                confirmed_at=None,
            ),
        ],
    )


def test_zz04_monotone_down_confirmed_high_and_provisional_low() -> None:
    """Falling through -5% from bar0 high -> CONFIRMED HIGH@0 + PROVISIONAL LOW@end."""
    snap = _snapshot_from_hl(
        highs=[100.0, 99.0, 94.0, 90.0],
        lows=[100.0, 94.0, 90.0, 85.0],
    )
    # bar1: low 94 <= 100*0.95=95 → CONFIRM HIGH@0 @d1; DOWN low@1=94
    # bar2/3: new lows → provisional LOW@3=85
    pivots = detect_zigzag(snap, _cfg("0.05"))
    _assert_exact(
        pivots,
        [
            _expect(
                bar_idx=0,
                pivot_type=PivotType.HIGH,
                price=100.0,
                status=PivotStatus.CONFIRMED,
                confirmed_at=snap.bars[1].date,
            ),
            _expect(
                bar_idx=3,
                pivot_type=PivotType.LOW,
                price=85.0,
                status=PivotStatus.PROVISIONAL,
                confirmed_at=None,
            ),
        ],
    )


# ---------------------------------------------------------------------------
# ZZ-05: multi reversal exact-set
# ---------------------------------------------------------------------------
def test_zz05_multiple_reversals_exact_set() -> None:
    """Hand oracle p=0.05:

    0: 100/100
    1: 106/100 → CONFIRM L@0 @d1; UP H@1=106
    2: 110/107 → H@2=110
    3: 108/104 → 104<=104.5 CONFIRM H@2 @d3; DOWN L@3=104
    4: 105/100 → L@4=100
    5: 106/101 → 106>=105 CONFIRM L@4 @d5; UP H@5=106
    end: PROVISIONAL H@5
    """
    snap = _snapshot_from_hl(
        highs=[100.0, 106.0, 110.0, 108.0, 105.0, 106.0],
        lows=[100.0, 100.0, 107.0, 104.0, 100.0, 101.0],
    )
    pivots = detect_zigzag(snap, _cfg("0.05"))
    _assert_exact(
        pivots,
        [
            _expect(0, PivotType.LOW, 100.0, PivotStatus.CONFIRMED, snap.bars[1].date),
            _expect(2, PivotType.HIGH, 110.0, PivotStatus.CONFIRMED, snap.bars[3].date),
            _expect(4, PivotType.LOW, 100.0, PivotStatus.CONFIRMED, snap.bars[5].date),
            _expect(5, PivotType.HIGH, 106.0, PivotStatus.PROVISIONAL, None),
        ],
    )


# ---------------------------------------------------------------------------
# ZZ-06 to ZZ-08: threshold below / exact / above
# ---------------------------------------------------------------------------
def test_zz06_below_threshold_stays_neutral_empty() -> None:
    snap = _snapshot_from_hl(
        highs=[100.0, 104.0],
        lows=[100.0, 100.0],
    )
    # 104 < 100*1.05=105 → no direction
    assert detect_zigzag(snap, _cfg("0.05")) == ()


def test_zz07_exact_threshold_establishes_direction() -> None:
    snap = _snapshot_from_hl(
        highs=[100.0, 105.0],
        lows=[100.0, 100.0],
    )
    # 105 >= 100*1.05 → exact
    pivots = detect_zigzag(snap, _cfg("0.05"))
    _assert_exact(
        pivots,
        [
            _expect(0, PivotType.LOW, 100.0, PivotStatus.CONFIRMED, snap.bars[1].date),
            _expect(1, PivotType.HIGH, 105.0, PivotStatus.PROVISIONAL, None),
        ],
    )


def test_zz08_above_threshold_establishes_direction() -> None:
    snap = _snapshot_from_hl(
        highs=[100.0, 110.0],
        lows=[100.0, 100.0],
    )
    pivots = detect_zigzag(snap, _cfg("0.05"))
    _assert_exact(
        pivots,
        [
            _expect(0, PivotType.LOW, 100.0, PivotStatus.CONFIRMED, snap.bars[1].date),
            _expect(1, PivotType.HIGH, 110.0, PivotStatus.PROVISIONAL, None),
        ],
    )


# ---------------------------------------------------------------------------
# ZZ-09: Decimal vs float misjudgment
# ---------------------------------------------------------------------------
def test_zz09_decimal_threshold_avoids_float_false_negative() -> None:
    """peak=29.95, p=0.05 → Decimal product 28.4525; float product is slightly lower.

    Hand check on CPython 3.11:
      float: 29.95 * 0.95 == 28.452499999999997
      Decimal: Decimal('29.95') * Decimal('0.95') == Decimal('28.4525')
      low=28.4525: float comparison ``low <= peak*0.95`` is False (miss);
      Decimal comparison is True (confirm).
    """
    peak = 29.95
    low_exact = 28.4525
    assert not (low_exact <= peak * 0.95)  # float would miss reversal
    assert Decimal(str(low_exact)) <= Decimal(str(peak)) * (Decimal("1") - Decimal("0.05"))

    snap = _snapshot_from_hl(
        highs=[peak, peak, 29.0],
        lows=[peak, peak, low_exact],
    )
    pivots = detect_zigzag(snap, _cfg("0.05"))
    _assert_exact(
        pivots,
        [
            _expect(0, PivotType.HIGH, peak, PivotStatus.CONFIRMED, snap.bars[2].date),
            _expect(2, PivotType.LOW, low_exact, PivotStatus.PROVISIONAL, None),
        ],
    )


# ---------------------------------------------------------------------------
# ZZ-10: separated high_idx/low_idx (prototype mismatch case)
# ---------------------------------------------------------------------------
def test_zz10_separated_indices_avoid_prototype_mismatch() -> None:
    """Separated high_idx/low_idx: HIGH confirmed at bar1, not later low-update bar.

    Hand oracle (p=0.05), stay NEUTRAL until down trigger:
      0: 100/100
      1: 102/100 — update high@1=102
      2: 102/99  — update low@2=99; high remains 102@1
      3: 102/96.9 — 96.9 <= 102*0.95=96.9 → CONFIRM HIGH@1 price 102
         (prototype shared last_idx would wrongly point at bar2)
    """
    snap = _snapshot_from_hl(
        highs=[100.0, 102.0, 102.0, 102.0],
        lows=[100.0, 100.0, 99.0, 96.9],
    )
    pivots = detect_zigzag(snap, _cfg("0.05"))
    _assert_exact(
        pivots,
        [
            _expect(1, PivotType.HIGH, 102.0, PivotStatus.CONFIRMED, snap.bars[3].date),
            _expect(3, PivotType.LOW, 96.9, PivotStatus.PROVISIONAL, None),
        ],
    )


# ---------------------------------------------------------------------------
# ZZ-11: equal price keeps earliest endpoint
# ---------------------------------------------------------------------------
def test_zz11_equal_price_keeps_earliest_endpoint() -> None:
    snap = _snapshot_from_hl(
        highs=[100.0, 106.0, 106.0, 100.0],
        lows=[100.0, 100.0, 101.0, 99.0],
    )
    # bar1: confirm L@0; UP H@1=106
    # bar2: H==106 no move (keep idx 1); L101 > 100.7 so no reversal
    # bar3: L99 <= 106*0.95=100.7 → CONFIRM H@1; DOWN L@3=99
    pivots = detect_zigzag(snap, _cfg("0.05"))
    _assert_exact(
        pivots,
        [
            _expect(0, PivotType.LOW, 100.0, PivotStatus.CONFIRMED, snap.bars[1].date),
            _expect(1, PivotType.HIGH, 106.0, PivotStatus.CONFIRMED, snap.bars[3].date),
            _expect(3, PivotType.LOW, 99.0, PivotStatus.PROVISIONAL, None),
        ],
    )


# ---------------------------------------------------------------------------
# ZZ-12: S1 same-bar extrema first (UP / DOWN)
# ---------------------------------------------------------------------------
def test_zz12_up_same_bar_new_high_skips_reversal() -> None:
    """Prior high 100; bar High=105 Low=94 p=5% → update to 105, do not confirm.

    Hand oracle:
      0: 95/95
      1: 100/95 → CONFIRM L@0; UP H@1=100
      2: 105/94 → new high; skip downward reversal despite L94 <= 100*0.95
      end: PROVISIONAL H@2=105
    """
    snap = _snapshot_from_hl(
        highs=[95.0, 100.0, 105.0],
        lows=[95.0, 95.0, 94.0],
    )
    pivots = detect_zigzag(snap, _cfg("0.05"))
    _assert_exact(
        pivots,
        [
            _expect(0, PivotType.LOW, 95.0, PivotStatus.CONFIRMED, snap.bars[1].date),
            _expect(2, PivotType.HIGH, 105.0, PivotStatus.PROVISIONAL, None),
        ],
    )


def test_zz12b_up_no_new_high_then_reversal() -> None:
    snap = _snapshot_from_hl(
        highs=[95.0, 100.0, 99.0],
        lows=[95.0, 95.0, 94.0],
    )
    # bar1: CONFIRM L@0; UP H@1=100
    # bar2: H99 not > 100; L94 <= 95 → CONFIRM H@1; DOWN L@2=94
    pivots = detect_zigzag(snap, _cfg("0.05"))
    _assert_exact(
        pivots,
        [
            _expect(0, PivotType.LOW, 95.0, PivotStatus.CONFIRMED, snap.bars[1].date),
            _expect(1, PivotType.HIGH, 100.0, PivotStatus.CONFIRMED, snap.bars[2].date),
            _expect(2, PivotType.LOW, 94.0, PivotStatus.PROVISIONAL, None),
        ],
    )


def test_zz12c_down_same_bar_new_low_skips_reversal() -> None:
    snap = _snapshot_from_hl(
        highs=[105.0, 100.0, 106.0],
        lows=[105.0, 99.0, 95.0],
    )
    # bar1: L99 <= 105*0.95=99.75 → CONFIRM H@0; DOWN L@1=99
    # bar2: L95 < 99 → update L@2=95; skip upward reversal despite H106 >= 99*1.05
    pivots = detect_zigzag(snap, _cfg("0.05"))
    _assert_exact(
        pivots,
        [
            _expect(0, PivotType.HIGH, 105.0, PivotStatus.CONFIRMED, snap.bars[1].date),
            _expect(2, PivotType.LOW, 95.0, PivotStatus.PROVISIONAL, None),
        ],
    )


def test_zz12d_down_hold_without_new_low_or_upward_reversal() -> None:
    """DOWN: bar neither new low nor upward reversal → keep provisional low (D02)."""
    snap = _snapshot_from_hl(
        highs=[105.0, 100.0, 100.0],
        lows=[105.0, 99.0, 99.5],
    )
    # bar1: CONFIRM H@0; DOWN L@1=99
    # bar2: L99.5 not < 99; H100 < 99*1.05=103.95 → hold
    pivots = detect_zigzag(snap, _cfg("0.05"))
    _assert_exact(
        pivots,
        [
            _expect(0, PivotType.HIGH, 105.0, PivotStatus.CONFIRMED, snap.bars[1].date),
            _expect(1, PivotType.LOW, 99.0, PivotStatus.PROVISIONAL, None),
        ],
    )


def test_zz12e_up_hold_without_new_high_or_downward_reversal() -> None:
    """UP: bar neither new high nor downward reversal → keep provisional high (OR-T05-N7)."""
    snap = _snapshot_from_hl(
        highs=[95.0, 100.0, 99.0],
        lows=[95.0, 95.0, 96.0],
    )
    # bar1: CONFIRM L@0; UP H@1=100
    # bar2: H99 not > 100; L96 > 100*0.95=95 → hold
    pivots = detect_zigzag(snap, _cfg("0.05"))
    _assert_exact(
        pivots,
        [
            _expect(0, PivotType.LOW, 95.0, PivotStatus.CONFIRMED, snap.bars[1].date),
            _expect(1, PivotType.HIGH, 100.0, PivotStatus.PROVISIONAL, None),
        ],
    )


# ---------------------------------------------------------------------------
# ZZ-13: neutral dual-threshold and start-extremum deferral
# ---------------------------------------------------------------------------
def test_zz13_neutral_both_directions_defers() -> None:
    snap = _snapshot_from_hl(
        highs=[100.0, 106.0, 106.0],
        lows=[100.0, 94.0, 94.0],
    )
    # bar1: up and down both true → defer; update H@1=106 L@1=94
    # bar2: both still true (106>=94*1.05, 94<=106*0.95) → defer; no direction
    assert detect_zigzag(snap, _cfg("0.05")) == ()


def test_zz13b_neutral_up_with_new_low_defers_then_confirms() -> None:
    """Up condition + new lower low → defer; later clear up confirms deferred low."""
    snap = _snapshot_from_hl(
        highs=[100.0, 106.0, 104.0],
        lows=[100.0, 99.0, 101.0],
    )
    # bar1: up 106>=105; down 99<=95? no; new low 99<100 → DEFER; H@1=106 L@1=99
    # bar2: up 104>=99*1.05=103.95; down 101<=106*0.95=100.7? no; new low? no
    #        → CONFIRM L@1 price99 @d2; UP H@2=104
    pivots = detect_zigzag(snap, _cfg("0.05"))
    _assert_exact(
        pivots,
        [
            _expect(1, PivotType.LOW, 99.0, PivotStatus.CONFIRMED, snap.bars[2].date),
            _expect(2, PivotType.HIGH, 104.0, PivotStatus.PROVISIONAL, None),
        ],
    )


# ---------------------------------------------------------------------------
# ZZ-14: prefix stability of confirmed vs provisional recompute
# ---------------------------------------------------------------------------
def test_zz14_confirmed_stable_when_prefix_unchanged() -> None:
    prefix_h = [100.0, 106.0, 110.0, 108.0]
    prefix_l = [100.0, 100.0, 107.0, 104.0]
    short = _snapshot_from_hl(highs=prefix_h, lows=prefix_l, snapshot_id="zz-short")
    long = _snapshot_from_hl(
        highs=[*prefix_h, 105.0, 106.0],
        lows=[*prefix_l, 100.0, 101.0],
        snapshot_id="zz-long",
    )
    short_pivots = detect_zigzag(short, _cfg("0.05"))
    long_pivots = detect_zigzag(long, _cfg("0.05"))
    # short: L@0 conf d1; H@2 conf d3; PROV L@3=104
    short_confirmed = [p for p in short_pivots if p.status is PivotStatus.CONFIRMED]
    long_confirmed = [p for p in long_pivots if p.status is PivotStatus.CONFIRMED]
    assert [(p.bar_idx, p.type, p.price, p.confirmed_at_date) for p in short_confirmed] == [
        (p.bar_idx, p.type, p.price, p.confirmed_at_date) for p in long_confirmed[:2]
    ]
    # long continues: confirm L@4, provisional H@5 — third confirmed appears
    assert len(long_confirmed) == 3
    assert short_pivots[-1].status is PivotStatus.PROVISIONAL
    assert long_pivots[-1].status is PivotStatus.PROVISIONAL
    assert long_pivots[-1].bar_idx == 5


# ---------------------------------------------------------------------------
# ZZ-15: ID / version / errors / D08
# ---------------------------------------------------------------------------
def test_zz15_threshold_normalization_equal_ratios() -> None:
    assert normalize_threshold_token(Decimal("0.05")) == normalize_threshold_token(
        Decimal("0.0500")
    )
    a = zigzag_series_id("2330.TW", Decimal("0.05"), ALGORITHM_VERSION)
    b = zigzag_series_id("2330.TW", Decimal("0.0500"), ALGORITHM_VERSION)
    assert a == b
    assert a == f"2330.TW|ZIGZAG|t0.05|{ALGORITHM_VERSION}"


def test_zz15h_distinct_thresholds_distinct_series_tokens() -> None:
    """Distinct legal ratios must not collide in series_id tokens."""
    ratios = [
        Decimal("0.005"),
        Decimal("0.01"),
        Decimal("0.02"),
        Decimal("0.05"),
        Decimal("0.10"),
        Decimal("0.30"),
    ]
    tokens = [normalize_threshold_token(r) for r in ratios]
    assert len(tokens) == len(set(tokens))


def test_zz15j_unequal_fine_thresholds_keep_distinct_identity() -> None:
    """Unequal legal Decimals must not share series_id after token normalize."""
    base = Decimal("0.05")
    fine = Decimal("0.05000000000000000000000000000001")
    assert base != fine
    # AnalysisConfig has range only — no digit-count cap — so fine ratio is legal.
    assert make_zigzag_config(fine).threshold == fine
    assert normalize_threshold_token(base) != normalize_threshold_token(fine)
    assert zigzag_series_id("2330.TW", base, ALGORITHM_VERSION) != zigzag_series_id(
        "2330.TW", fine, ALGORITHM_VERSION
    )


def test_zz15k_fine_threshold_gate_differs_from_base_ratio() -> None:
    """At Low==95 / peak==100: t=0.05 confirms; slightly larger t does not."""
    base = Decimal("0.05")
    fine = Decimal("0.05000000000000000000000000000001")
    snap = _snapshot_from_hl(
        highs=[100.0, 100.0, 99.0],
        lows=[100.0, 100.0, 95.0],
    )
    with_base = detect_zigzag(snap, _cfg(base))
    with_fine = detect_zigzag(snap, _cfg(fine))
    _assert_exact(
        with_base,
        [
            _expect(0, PivotType.HIGH, 100.0, PivotStatus.CONFIRMED, snap.bars[2].date),
            _expect(2, PivotType.LOW, 95.0, PivotStatus.PROVISIONAL, None),
        ],
    )
    assert with_fine == ()


def test_zz15i_package_version_aliases_are_algorithm_specific() -> None:
    """OR-T05-N3: package ALGORITHM_VERSION stays local-extrema; ZigZag has own alias."""
    assert analytics.ALGORITHM_VERSION == "local-extrema-v1"
    assert analytics.LOCAL_EXTREMA_ALGORITHM_VERSION == "local-extrema-v1"
    assert analytics.ZIGZAG_ALGORITHM_VERSION == "zigzag-v1"
    assert analytics.ALGORITHM_VERSION != analytics.ZIGZAG_ALGORITHM_VERSION


def test_zz09b_decimal_gate_stable_under_low_global_prec() -> None:
    """Gate comparison must not depend on ambient Decimal context precision."""
    peak = 29.95
    low_exact = 28.4525
    snap = _snapshot_from_hl(
        highs=[peak, peak, 29.0],
        lows=[peak, peak, low_exact],
    )
    previous = getcontext().prec
    try:
        getcontext().prec = 3
        pivots = detect_zigzag(snap, _cfg("0.05"))
    finally:
        getcontext().prec = previous
    _assert_exact(
        pivots,
        [
            _expect(0, PivotType.HIGH, peak, PivotStatus.CONFIRMED, snap.bars[2].date),
            _expect(2, PivotType.LOW, low_exact, PivotStatus.PROVISIONAL, None),
        ],
    )


def test_zz15b_deterministic_ids_and_fields() -> None:
    snap = _snapshot_from_hl(highs=[100.0, 105.0], lows=[100.0, 100.0])
    pivots = detect_zigzag(snap, _cfg("0.05"))
    assert len(pivots) == 2
    series = zigzag_series_id(snap.ticker, Decimal("0.05"), ALGORITHM_VERSION)
    first = pivots[0]
    assert first.series_id == series
    assert first.pivot_id == f"{snap.snapshot_id}|{series}|0|LOW"
    assert first.source is PivotSource.AUTO
    assert first.threshold == Decimal("0.05")
    assert first.window is None
    assert first.algorithm_version == ALGORITHM_VERSION
    assert first.ticker == snap.ticker


def test_zz15c_mismatched_algorithm_version_rejected() -> None:
    snap = _snapshot_from_hl(highs=[100.0, 105.0], lows=[100.0, 100.0])
    bad = AnalysisConfig(
        method=AnalysisMethod.ZIGZAG,
        window=None,
        threshold=Decimal("0.05"),
        override_ranges=(),
        algorithm_version="zigzag-v0-wrong",
    )
    with pytest.raises(DomainError) as exc:
        detect_zigzag(snap, bad)
    assert exc.value.code == "INVALID_VALUE"
    assert "algorithm_version" in exc.value.affected


def test_zz15d_wrong_method_rejected() -> None:
    snap = _snapshot_from_hl(highs=[100.0, 105.0], lows=[100.0, 100.0])
    bad = AnalysisConfig(
        method=AnalysisMethod.LOCAL_EXTREMA,
        window=5,
        threshold=None,
        override_ranges=(),
        algorithm_version=ALGORITHM_VERSION,
    )
    with pytest.raises(DomainError) as exc:
        detect_zigzag(snap, bad)
    assert exc.value.code == "INVALID_STRUCTURE"


def test_zz15e_non_analysis_ready_rejected() -> None:
    snap = _snapshot_from_hl(
        highs=[100.0, 105.0],
        lows=[100.0, 100.0],
        quality_flags=("DIAGNOSTIC_ONLY",),
    )
    with pytest.raises(DomainError):
        detect_zigzag(snap, _cfg())


def test_zz15f_idempotent_rerun() -> None:
    snap = _snapshot_from_hl(
        highs=[100.0, 106.0, 110.0, 108.0, 105.0, 106.0],
        lows=[100.0, 100.0, 107.0, 104.0, 100.0, 101.0],
    )
    a = detect_zigzag(snap, _cfg("0.05"))
    b = detect_zigzag(snap, _cfg("0.05"))
    assert a == b


def test_zz15g_weekend_gap_uses_effective_bar_idx() -> None:
    """Dates skip weekend; bar_idx still 0..n-1; confirmation uses effective dates."""
    # Fri + Mon: trading days generator already skips weekends when start=2024-01-02 (Tue)
    # Force a weekend gap explicitly with custom bars
    days = [date(2024, 1, 5), date(2024, 1, 8)]  # Fri, Mon
    bars = (
        _bar(days[0], 0, high=100.0, low=100.0),
        _bar(days[1], 1, high=105.0, low=100.0),
    )
    snap = MarketSnapshot(
        snapshot_id="zz-weekend",
        ticker="2330.TW",
        exchange_tz="Asia/Taipei",
        currency="TWD",
        provider="synthetic",
        fetched_at=datetime(2024, 6, 1, 0, 0, tzinfo=UTC),
        actual_start=days[0],
        actual_end=days[1],
        adjustment_mode="raw",
        bars=bars,
        quality_flags=("SESSION_VALIDATED",),
    )
    pivots = detect_zigzag(snap, _cfg("0.05"))
    _assert_exact(
        pivots,
        [
            _expect(0, PivotType.LOW, 100.0, PivotStatus.CONFIRMED, days[1]),
            _expect(1, PivotType.HIGH, 105.0, PivotStatus.PROVISIONAL, None),
        ],
    )


def test_first_pivot_may_be_bar0() -> None:
    """Direction established on bar1 confirms pivot at bar0."""
    snap = _snapshot_from_hl(highs=[100.0, 105.0], lows=[100.0, 100.0])
    pivots = detect_zigzag(snap, _cfg("0.05"))
    assert pivots[0].bar_idx == 0
