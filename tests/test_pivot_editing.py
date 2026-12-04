"""Independent Golden Cases for T06-A Core Pivot Editing (FR-05 / V05a / D03-T06-A).

Expectations are hand-derived from SPEC §6.1. Synthetic OHLC only — not UAT.
Exact-sequence assertions preferred (effective / events / tombstones / revision).
"""

from __future__ import annotations

from datetime import UTC, date, datetime, timedelta
from decimal import Decimal

import pytest

from app.analytics.extrema import local_extrema_series_id
from app.analytics.zigzag import zigzag_series_id
from app.domain.errors import DomainError
from app.domain.models import (
    AnalysisConfig,
    AnalysisMethod,
    Bar,
    EditCommand,
    EditOperation,
    EditResultStatus,
    MarketQuery,
    MarketSnapshot,
    Pivot,
    PivotSource,
    PivotStatus,
    PivotType,
    Session,
)
from app.editing import apply_edit, make_tombstone_key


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
    snapshot_id: str = "synthetic-edit-001",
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


ALGORITHM = "zigzag-v1"
THRESHOLD = Decimal("0.05")


def _series(ticker: str = "2330.TW") -> str:
    return zigzag_series_id(ticker, THRESHOLD, ALGORITHM)


def _pivot(
    snap: MarketSnapshot,
    series_id: str,
    bar_idx: int,
    pivot_type: PivotType,
    price: float,
    *,
    source: PivotSource = PivotSource.AUTO,
    status: PivotStatus = PivotStatus.CONFIRMED,
    confirmed_at: date | None = date(2024, 1, 10),
) -> Pivot:
    bar = snap.bars[bar_idx]
    return Pivot(
        pivot_id=f"{snap.snapshot_id}|{series_id}|{bar_idx}|{pivot_type.value}",
        ticker=snap.ticker,
        snapshot_id=snap.snapshot_id,
        series_id=series_id,
        date=bar.date,
        bar_idx=bar_idx,
        type=pivot_type,
        price=price,
        source=source,
        status=status,
        confirmed_at_date=confirmed_at,
        window=None,
        threshold=THRESHOLD,
        algorithm_version=ALGORITHM,
    )


def _session(
    snap: MarketSnapshot,
    auto: tuple[Pivot, ...],
    *,
    revision: int = 1,
    events: tuple[EditCommand, ...] = (),
    tombstones: tuple[str, ...] = (),
    effective: tuple[Pivot, ...] | None = None,
    unlocked_keys: tuple[str, ...] | None = None,
) -> Session:
    eff = auto if effective is None else effective
    # Legacy REMOVE fixtures pre-unlock autos (Lock gate Authorized Evolution).
    if unlocked_keys is None:
        unlocked_keys = tuple(make_tombstone_key(p.series_id, p.date, p.type) for p in eff)
    return Session(
        session_id="test-session",
        active_query=MarketQuery(ticker=snap.ticker, period="1y"),
        snapshot_id=snap.snapshot_id,
        config=AnalysisConfig(
            method=AnalysisMethod.ZIGZAG,
            window=None,
            threshold=THRESHOLD,
            override_ranges=(),
            algorithm_version=ALGORITHM,
        ),
        auto_pivots=auto,
        edit_events=events,
        tombstones=tombstones,
        effective_pivots=eff,
        history=(),
        revision=revision,
        trade_batch_id=None,
        unlocked_keys=unlocked_keys,
    )


def _cmd(
    *,
    command_id: str,
    revision: int,
    series_id: str,
    operation: EditOperation,
    day: date | None = None,
    pivot_id: str | None = None,
    pivot_type: PivotType | None = None,
) -> EditCommand:
    return EditCommand(
        command_id=command_id,
        expected_revision=revision,
        series_id=series_id,
        operation=operation,
        date=day,
        pivot_id=pivot_id,
        type=pivot_type,
        timestamp=datetime(2024, 7, 1, 12, 0, tzinfo=UTC),
    )


def _seq(pivots: tuple[Pivot, ...]) -> list[tuple[int, PivotType, float, PivotSource, PivotStatus]]:
    return [(p.bar_idx, p.type, p.price, p.source, p.status) for p in pivots]


def _base_fixture() -> tuple[MarketSnapshot, str, Session, Pivot, Pivot, Pivot]:
    """H@1(120) → L@3(90) → H@5(130) on a 6-bar synthetic tape."""
    snap = _snapshot_from_hl(
        highs=[100.0, 120.0, 110.0, 95.0, 125.0, 130.0],
        lows=[98.0, 115.0, 105.0, 90.0, 118.0, 122.0],
    )
    series = _series()
    h1 = _pivot(snap, series, 1, PivotType.HIGH, 120.0)
    l3 = _pivot(snap, series, 3, PivotType.LOW, 90.0)
    h5 = _pivot(
        snap,
        series,
        5,
        PivotType.HIGH,
        130.0,
        status=PivotStatus.PROVISIONAL,
        confirmed_at=None,
    )
    auto = (h1, l3, h5)
    return snap, series, _session(snap, auto), h1, l3, h5


# ---------------------------------------------------------------------------
# PE-01: ADD real High/Low prices
# ---------------------------------------------------------------------------
def test_pe01_add_uses_real_high_and_low_prices() -> None:
    snap = _snapshot_from_hl(highs=[100.0, 120.0, 110.0], lows=[95.0, 100.0, 90.0])
    series = _series()
    h0 = _pivot(snap, series, 0, PivotType.HIGH, 100.0)
    session = _session(snap, (h0,))
    result = apply_edit(
        session,
        _cmd(
            command_id="add-low-2",
            revision=1,
            series_id=series,
            operation=EditOperation.ADD,
            day=snap.bars[2].date,
            pivot_type=PivotType.LOW,
        ),
        snap,
    )
    assert result.status is EditResultStatus.SUCCESS
    assert result.session is not None
    assert result.session.revision == 2
    assert result.session.auto_pivots == (h0,)
    eff = result.session.effective_pivots
    assert _seq(eff) == [
        (0, PivotType.HIGH, 100.0, PivotSource.AUTO, PivotStatus.CONFIRMED),
        (2, PivotType.LOW, 90.0, PivotSource.MANUAL, PivotStatus.MANUAL),
    ]
    assert eff[1].confirmed_at_date is None
    assert snap.bars[2].low == 90.0


def test_pe01b_add_high_uses_bar_high() -> None:
    snap = _snapshot_from_hl(highs=[100.0, 80.0, 110.0], lows=[90.0, 70.0, 100.0])
    series = _series()
    l0 = _pivot(snap, series, 0, PivotType.LOW, 90.0)
    session = _session(snap, (l0,))
    result = apply_edit(
        session,
        _cmd(
            command_id="add-high-2",
            revision=1,
            series_id=series,
            operation=EditOperation.ADD,
            day=snap.bars[2].date,
            pivot_type=PivotType.HIGH,
        ),
        snap,
    )
    assert result.status is EditResultStatus.SUCCESS
    assert result.session is not None
    assert result.session.effective_pivots[-1].price == 110.0
    assert result.session.effective_pivots[-1].price == snap.bars[2].high


# ---------------------------------------------------------------------------
# PE-02: empty auto + first ADD
# ---------------------------------------------------------------------------
def test_pe02_add_to_empty_auto_succeeds() -> None:
    snap = _snapshot_from_hl(highs=[100.0, 110.0], lows=[90.0, 95.0])
    series = _series()
    session = _session(snap, ())
    result = apply_edit(
        session,
        _cmd(
            command_id="add-first",
            revision=1,
            series_id=series,
            operation=EditOperation.ADD,
            day=snap.bars[0].date,
            pivot_type=PivotType.HIGH,
        ),
        snap,
    )
    assert result.status is EditResultStatus.SUCCESS
    assert result.session is not None
    assert _seq(result.session.effective_pivots) == [
        (0, PivotType.HIGH, 100.0, PivotSource.MANUAL, PivotStatus.MANUAL),
    ]


# ---------------------------------------------------------------------------
# PE-03: AUTO → MANUAL upgrade preserves pivot_id, clears confirmed_at
# ---------------------------------------------------------------------------
def test_pe03_add_upgrades_auto_same_type_to_manual() -> None:
    snap, series, session, h1, l3, h5 = _base_fixture()
    result = apply_edit(
        session,
        _cmd(
            command_id="upgrade-h1",
            revision=1,
            series_id=series,
            operation=EditOperation.ADD,
            day=h1.date,
            pivot_type=PivotType.HIGH,
        ),
        snap,
    )
    assert result.status is EditResultStatus.SUCCESS
    assert result.session is not None
    upgraded = result.session.effective_pivots[0]
    assert upgraded.pivot_id == h1.pivot_id
    assert upgraded.source is PivotSource.MANUAL
    assert upgraded.status is PivotStatus.MANUAL
    assert upgraded.confirmed_at_date is None
    assert upgraded.price == 120.0
    # untouched AUTO fields on other points
    assert result.session.effective_pivots[1] == l3
    assert result.session.effective_pivots[2].status is PivotStatus.PROVISIONAL
    assert result.session.auto_pivots == (h1, l3, h5)


def test_pe03b_manual_same_type_is_no_op() -> None:
    snap, series, session, h1, l3, h5 = _base_fixture()
    manual_h1 = Pivot(
        pivot_id=h1.pivot_id,
        ticker=h1.ticker,
        snapshot_id=h1.snapshot_id,
        series_id=h1.series_id,
        date=h1.date,
        bar_idx=h1.bar_idx,
        type=h1.type,
        price=h1.price,
        source=PivotSource.MANUAL,
        status=PivotStatus.MANUAL,
        confirmed_at_date=None,
        window=None,
        threshold=THRESHOLD,
        algorithm_version=ALGORITHM,
    )
    session = _session(
        snap,
        (h1, l3, h5),
        events=(),
        effective=(manual_h1, l3, h5),
    )
    # Seed as if already upgraded via prior successful ADD in events
    prior = _cmd(
        command_id="prior-upgrade",
        revision=0,
        series_id=series,
        operation=EditOperation.ADD,
        day=h1.date,
        pivot_type=PivotType.HIGH,
    )
    session = Session(
        session_id=session.session_id,
        active_query=session.active_query,
        snapshot_id=session.snapshot_id,
        config=session.config,
        auto_pivots=(h1, l3, h5),
        edit_events=(prior,),
        tombstones=(),
        effective_pivots=(manual_h1, l3, h5),
        history=(),
        revision=1,
    )
    before = (
        session.revision,
        session.edit_events,
        session.tombstones,
        session.effective_pivots,
        session.auto_pivots,
    )
    result = apply_edit(
        session,
        _cmd(
            command_id="dup-manual",
            revision=1,
            series_id=series,
            operation=EditOperation.ADD,
            day=h1.date,
            pivot_type=PivotType.HIGH,
        ),
        snap,
    )
    assert result.status is EditResultStatus.NO_OP
    assert result.session is None
    assert (
        session.revision,
        session.edit_events,
        session.tombstones,
        session.effective_pivots,
        session.auto_pivots,
    ) == before


# ---------------------------------------------------------------------------
# PE-04: needs smart fill → SUCCESS + AUTO_FILL (T06-B Authorized Evolution)
# ---------------------------------------------------------------------------
def test_pe04_add_same_type_with_middle_bars_smart_fills() -> None:
    snap, series, _session0, h1, _l3, _h5 = _base_fixture()
    # start H@1 only, ADD H@5 → fill L@3(90)
    session = _session(snap, (h1,), effective=(h1,))
    result = apply_edit(
        session,
        _cmd(
            command_id="add-h5-needs-fill",
            revision=1,
            series_id=series,
            operation=EditOperation.ADD,
            day=snap.bars[5].date,
            pivot_type=PivotType.HIGH,
        ),
        snap,
    )
    assert result.status is EditResultStatus.SUCCESS
    assert result.code == "OK"
    assert result.session is not None
    assert _seq(result.session.effective_pivots) == [
        (1, PivotType.HIGH, 120.0, PivotSource.AUTO, PivotStatus.CONFIRMED),
        (3, PivotType.LOW, 90.0, PivotSource.AUTO_FILL, PivotStatus.MANUAL),
        (5, PivotType.HIGH, 130.0, PivotSource.MANUAL, PivotStatus.MANUAL),
    ]
    assert result.session.revision == 2
    assert len(result.session.edit_events) == 1
    assert "total_auto_fill_count=1" in result.message
    assert "added=" in result.message


# ---------------------------------------------------------------------------
# PE-05: same-bar opposite type → CONFLICT
# ---------------------------------------------------------------------------
def test_pe05_add_opposite_type_same_bar_conflicts() -> None:
    snap, series, session, h1, l3, h5 = _base_fixture()
    result = apply_edit(
        session,
        _cmd(
            command_id="add-low-on-h1",
            revision=1,
            series_id=series,
            operation=EditOperation.ADD,
            day=h1.date,
            pivot_type=PivotType.LOW,
        ),
        snap,
    )
    assert result.status is EditResultStatus.CONFLICT
    assert result.code == "SAME_BAR_OPPOSITE_TYPE"
    assert result.session is None
    assert session.effective_pivots == (h1, l3, h5)


# ---------------------------------------------------------------------------
# PE-06: invalid date / not analysis-ready
# ---------------------------------------------------------------------------
def test_pe06_add_invalid_date_errors() -> None:
    snap, series, session, *_ = _base_fixture()
    result = apply_edit(
        session,
        _cmd(
            command_id="bad-date",
            revision=1,
            series_id=series,
            operation=EditOperation.ADD,
            day=date(2099, 1, 1),
            pivot_type=PivotType.HIGH,
        ),
        snap,
    )
    assert result.status is EditResultStatus.ERROR
    assert result.code == "INVALID_DATE"
    assert result.session is None


def test_pe06b_non_ready_snapshot_errors() -> None:
    snap = _snapshot_from_hl(
        highs=[100.0, 120.0],
        lows=[90.0, 100.0],
        quality_flags=("DIAGNOSTIC_ONLY", "SESSION_UNVALIDATED"),
    )
    series = _series()
    h0 = _pivot(snap, series, 0, PivotType.HIGH, 100.0)
    session = _session(snap, (h0,))
    result = apply_edit(
        session,
        _cmd(
            command_id="diag",
            revision=1,
            series_id=series,
            operation=EditOperation.ADD,
            day=snap.bars[1].date,
            pivot_type=PivotType.LOW,
        ),
        snap,
    )
    assert result.status is EditResultStatus.ERROR
    assert result.code == "DATA_QUALITY_ERROR"
    assert result.session is None


# ---------------------------------------------------------------------------
# PE-07: legal REMOVE first / last
# ---------------------------------------------------------------------------
def test_pe07_remove_first_when_remainder_legal() -> None:
    snap, series, session, h1, l3, h5 = _base_fixture()
    result = apply_edit(
        session,
        _cmd(
            command_id="rm-first",
            revision=1,
            series_id=series,
            operation=EditOperation.REMOVE,
            pivot_id=h1.pivot_id,
        ),
        snap,
    )
    assert result.status is EditResultStatus.SUCCESS
    assert result.session is not None
    assert _seq(result.session.effective_pivots) == [
        (3, PivotType.LOW, 90.0, PivotSource.AUTO, PivotStatus.CONFIRMED),
        (5, PivotType.HIGH, 130.0, PivotSource.AUTO, PivotStatus.PROVISIONAL),
    ]
    key = make_tombstone_key(series, h1.date, PivotType.HIGH)
    assert key in result.session.tombstones
    assert result.session.auto_pivots == (h1, l3, h5)
    assert result.session.revision == 2


def test_pe07b_remove_last_when_remainder_legal() -> None:
    snap, series, session, _h1, _l3, h5 = _base_fixture()
    result = apply_edit(
        session,
        _cmd(
            command_id="rm-last",
            revision=1,
            series_id=series,
            operation=EditOperation.REMOVE,
            pivot_id=h5.pivot_id,
        ),
        snap,
    )
    assert result.status is EditResultStatus.SUCCESS
    assert result.session is not None
    assert _seq(result.session.effective_pivots) == [
        (1, PivotType.HIGH, 120.0, PivotSource.AUTO, PivotStatus.CONFIRMED),
        (3, PivotType.LOW, 90.0, PivotSource.AUTO, PivotStatus.CONFIRMED),
    ]
    assert make_tombstone_key(series, h5.date, PivotType.HIGH) in result.session.tombstones


# ---------------------------------------------------------------------------
# PE-08: REMOVE middle canonical → CONFLICT (tombstone blocks fill); no commit
# ---------------------------------------------------------------------------
def test_pe08_remove_middle_canonical_tombstone_blocks_fill() -> None:
    snap, series, session, _h1, l3, _h5 = _base_fixture()
    before = (session.revision, session.edit_events, session.tombstones, session.effective_pivots)
    result = apply_edit(
        session,
        _cmd(
            command_id="rm-mid",
            revision=1,
            series_id=series,
            operation=EditOperation.REMOVE,
            pivot_id=l3.pivot_id,
        ),
        snap,
    )
    assert result.status is EditResultStatus.CONFLICT
    # Authorized Evolution: same-key canonical after unlock → REMOVE_REQUIRES_SAME_PIVOT
    assert result.code == "REMOVE_REQUIRES_SAME_PIVOT"
    assert result.session is None
    assert (
        session.revision,
        session.edit_events,
        session.tombstones,
        session.effective_pivots,
    ) == before
    assert session.tombstones == ()
    assert "未生效" in result.message or "unchanged" in result.message.lower()


# ---------------------------------------------------------------------------
# PE-09: tombstone suppresses AUTO revival; re-ADD clears
# ---------------------------------------------------------------------------
def test_pe09_tombstone_suppresses_auto_and_readd_clears() -> None:
    snap, series, session, h1, l3, h5 = _base_fixture()
    rm = apply_edit(
        session,
        _cmd(
            command_id="rm-h5",
            revision=1,
            series_id=series,
            operation=EditOperation.REMOVE,
            pivot_id=h5.pivot_id,
        ),
        snap,
    )
    assert rm.status is EditResultStatus.SUCCESS
    assert rm.session is not None
    key = make_tombstone_key(series, h5.date, PivotType.HIGH)
    assert key in rm.session.tombstones
    assert all(p.pivot_id != h5.pivot_id for p in rm.session.effective_pivots)

    readd = apply_edit(
        rm.session,
        _cmd(
            command_id="readd-h5",
            revision=2,
            series_id=series,
            operation=EditOperation.ADD,
            day=h5.date,
            pivot_type=PivotType.HIGH,
        ),
        snap,
    )
    assert readd.status is EditResultStatus.SUCCESS
    assert readd.session is not None
    assert key not in readd.session.tombstones
    last = readd.session.effective_pivots[-1]
    assert last.bar_idx == 5
    assert last.source is PivotSource.MANUAL
    assert last.status is PivotStatus.MANUAL
    assert last.price == 130.0
    assert readd.session.auto_pivots == (h1, l3, h5)


# ---------------------------------------------------------------------------
# PE-10: failed re-ADD keeps tombstone
# ---------------------------------------------------------------------------
def test_pe10_failed_readd_keeps_tombstone() -> None:
    snap, series, session, _h1, l3, h5 = _base_fixture()
    # remove h5, then ADD opposite type on L3's bar → SAME_BAR; HIGH tombstone remains
    # (T06-B: ADD LOW@5 after L3 would smart-fill successfully — covered by pe10b)
    rm = apply_edit(
        session,
        _cmd(
            command_id="rm-h5b",
            revision=1,
            series_id=series,
            operation=EditOperation.REMOVE,
            pivot_id=h5.pivot_id,
        ),
        snap,
    )
    assert rm.status is EditResultStatus.SUCCESS
    assert rm.session is not None
    key = make_tombstone_key(series, h5.date, PivotType.HIGH)
    before = (
        rm.session.revision,
        rm.session.edit_events,
        rm.session.tombstones,
        rm.session.effective_pivots,
    )
    bad = apply_edit(
        rm.session,
        _cmd(
            command_id="bad-readd-opposite-on-l3",
            revision=2,
            series_id=series,
            operation=EditOperation.ADD,
            day=l3.date,
            pivot_type=PivotType.HIGH,
        ),
        snap,
    )
    assert bad.status is EditResultStatus.CONFLICT
    assert bad.code == "SAME_BAR_OPPOSITE_TYPE"
    assert bad.session is None
    assert key in rm.session.tombstones
    assert (
        rm.session.revision,
        rm.session.edit_events,
        rm.session.tombstones,
        rm.session.effective_pivots,
    ) == before
    assert "not applied" in bad.message.lower() or "unchanged" in bad.message.lower()


def test_pe10b_add_low_after_remove_high_smart_fills_and_keeps_high_tombstone() -> None:
    """T06-B evolution of the former pe10 LOW@5 path: SUCCESS with fill.

    HIGH@5 tombstone remains (ADD is LOW, different semantic key). pe09 covers
    successful same-key re-ADD that clears the HIGH tombstone.
    """
    snap, series, session, h1, l3, h5 = _base_fixture()
    rm = apply_edit(
        session,
        _cmd(
            command_id="rm-h5-pe10b",
            revision=1,
            series_id=series,
            operation=EditOperation.REMOVE,
            pivot_id=h5.pivot_id,
        ),
        snap,
    )
    assert rm.status is EditResultStatus.SUCCESS
    assert rm.session is not None
    high_key = make_tombstone_key(series, h5.date, PivotType.HIGH)
    result = apply_edit(
        rm.session,
        _cmd(
            command_id="add-low-5-fill",
            revision=2,
            series_id=series,
            operation=EditOperation.ADD,
            day=h5.date,
            pivot_type=PivotType.LOW,
        ),
        snap,
    )
    assert result.status is EditResultStatus.SUCCESS
    assert result.session is not None
    assert high_key in result.session.tombstones
    assert _seq(result.session.effective_pivots) == [
        (1, PivotType.HIGH, 120.0, PivotSource.AUTO, PivotStatus.CONFIRMED),
        (3, PivotType.LOW, 90.0, PivotSource.AUTO, PivotStatus.CONFIRMED),
        (4, PivotType.HIGH, 125.0, PivotSource.AUTO_FILL, PivotStatus.MANUAL),
        (5, PivotType.LOW, 122.0, PivotSource.MANUAL, PivotStatus.MANUAL),
    ]
    assert result.session.auto_pivots == (h1, l3, h5)


# ---------------------------------------------------------------------------
# PE-11: zero amplitude / price direction
# ---------------------------------------------------------------------------
def test_pe11_add_zero_amplitude_high_then_low_conflicts() -> None:
    """HIGH@100 then ADD LOW priced 100 → ZERO_AMPLITUDE (not PRICE_DIRECTION)."""
    snap2 = _snapshot_from_hl(highs=[100.0, 105.0], lows=[90.0, 100.0])
    series = _series()
    h0b = _pivot(snap2, series, 0, PivotType.HIGH, 100.0)
    session2 = _session(snap2, (h0b,))
    before = (
        session2.revision,
        session2.edit_events,
        session2.tombstones,
        session2.effective_pivots,
        session2.auto_pivots,
    )
    bars_before = tuple((b.date, b.open, b.high, b.low, b.close) for b in snap2.bars)
    result = apply_edit(
        session2,
        _cmd(
            command_id="zero-amp-hl",
            revision=1,
            series_id=series,
            operation=EditOperation.ADD,
            day=snap2.bars[1].date,
            pivot_type=PivotType.LOW,
        ),
        snap2,
    )
    assert result.status is EditResultStatus.CONFLICT
    assert result.code == "ZERO_AMPLITUDE"
    assert result.session is None
    assert (
        session2.revision,
        session2.edit_events,
        session2.tombstones,
        session2.effective_pivots,
        session2.auto_pivots,
    ) == before
    assert tuple((b.date, b.open, b.high, b.low, b.close) for b in snap2.bars) == bars_before


def test_pe11b_zero_amplitude_conflicts() -> None:
    snap = _snapshot_from_hl(highs=[100.0, 100.0], lows=[90.0, 100.0])
    series = _series()
    h0 = _pivot(snap, series, 0, PivotType.HIGH, 100.0)
    session = _session(snap, (h0,))
    result = apply_edit(
        session,
        _cmd(
            command_id="zero-amp",
            revision=1,
            series_id=series,
            operation=EditOperation.ADD,
            day=snap.bars[1].date,
            pivot_type=PivotType.LOW,
        ),
        snap,
    )
    assert result.status is EditResultStatus.CONFLICT
    assert result.code == "ZERO_AMPLITUDE"


def test_pe11c_price_direction_low_then_lower_high_conflicts() -> None:
    """Independent Golden: prior LOW=100, ADD HIGH with High=90 → PRICE_DIRECTION_CONFLICT.

    Alternation is satisfied (LOW→HIGH) but price direction is illegal.
    Characterization if already green under SPEC §6.1 — no fabricated RED.
    """
    snap = _snapshot_from_hl(highs=[110.0, 90.0], lows=[100.0, 80.0])
    series = _series()
    l0 = _pivot(snap, series, 0, PivotType.LOW, 100.0)
    session = _session(snap, (l0,))
    before = (
        session.revision,
        session.edit_events,
        session.tombstones,
        session.effective_pivots,
        session.auto_pivots,
    )
    bars_before = tuple((b.date, b.open, b.high, b.low, b.close) for b in snap.bars)
    result = apply_edit(
        session,
        _cmd(
            command_id="bad-dir-lh",
            revision=1,
            series_id=series,
            operation=EditOperation.ADD,
            day=snap.bars[1].date,
            pivot_type=PivotType.HIGH,
        ),
        snap,
    )
    assert result.status is EditResultStatus.CONFLICT
    assert result.code == "PRICE_DIRECTION_CONFLICT"
    assert result.session is None
    assert (
        session.revision,
        session.edit_events,
        session.tombstones,
        session.effective_pivots,
        session.auto_pivots,
    ) == before
    assert session.effective_pivots == (l0,)
    assert tuple((b.date, b.open, b.high, b.low, b.close) for b in snap.bars) == bars_before


def test_pe11d_price_direction_high_then_higher_low_conflicts() -> None:
    """Symmetric Golden: prior HIGH=100, ADD LOW with Low=110 → PRICE_DIRECTION_CONFLICT."""
    snap = _snapshot_from_hl(highs=[100.0, 120.0], lows=[90.0, 110.0])
    series = _series()
    h0 = _pivot(snap, series, 0, PivotType.HIGH, 100.0)
    session = _session(snap, (h0,))
    before = (
        session.revision,
        session.edit_events,
        session.tombstones,
        session.effective_pivots,
        session.auto_pivots,
    )
    result = apply_edit(
        session,
        _cmd(
            command_id="bad-dir-hl",
            revision=1,
            series_id=series,
            operation=EditOperation.ADD,
            day=snap.bars[1].date,
            pivot_type=PivotType.LOW,
        ),
        snap,
    )
    assert result.status is EditResultStatus.CONFLICT
    assert result.code == "PRICE_DIRECTION_CONFLICT"
    assert result.session is None
    assert (
        session.revision,
        session.edit_events,
        session.tombstones,
        session.effective_pivots,
        session.auto_pivots,
    ) == before


# ---------------------------------------------------------------------------
# PE-12: LE series not editable
# ---------------------------------------------------------------------------
def test_pe12_local_extrema_series_not_editable() -> None:
    snap, _series0, session, *_rest = _base_fixture()
    le_series = local_extrema_series_id(snap.ticker, 5, "local-extrema-v1")
    result = apply_edit(
        session,
        _cmd(
            command_id="le-add",
            revision=1,
            series_id=le_series,
            operation=EditOperation.ADD,
            day=snap.bars[2].date,
            pivot_type=PivotType.LOW,
        ),
        snap,
    )
    assert result.status is EditResultStatus.ERROR
    assert result.code == "SERIES_NOT_EDITABLE"
    assert result.session is None


# ---------------------------------------------------------------------------
# PE-13: snapshot / ticker / series isolation
# ---------------------------------------------------------------------------
def test_pe13_snapshot_mismatch_errors() -> None:
    _snap, series, session, *_ = _base_fixture()
    other = _snapshot_from_hl(
        highs=[100.0, 120.0, 110.0, 95.0, 125.0, 130.0],
        lows=[98.0, 115.0, 105.0, 90.0, 118.0, 122.0],
        snapshot_id="other-snap",
    )
    result = apply_edit(
        session,
        _cmd(
            command_id="snap-mis",
            revision=1,
            series_id=series,
            operation=EditOperation.ADD,
            day=other.bars[2].date,
            pivot_type=PivotType.LOW,
        ),
        other,
    )
    assert result.status is EditResultStatus.ERROR
    assert result.code == "SNAPSHOT_MISMATCH"


def test_pe13b_wrong_series_id_errors() -> None:
    snap, _, session, *_ = _base_fixture()
    result = apply_edit(
        session,
        _cmd(
            command_id="bad-series",
            revision=1,
            series_id="2330.TW|ZIGZAG|t0.05|wrong-ver",
            operation=EditOperation.ADD,
            day=snap.bars[2].date,
            pivot_type=PivotType.LOW,
        ),
        snap,
    )
    assert result.status is EditResultStatus.ERROR
    assert result.code == "SERIES_MISMATCH"


# ---------------------------------------------------------------------------
# PE-14: stale revision / duplicate command_id / unsupported op
# ---------------------------------------------------------------------------
def test_pe14_stale_revision_errors() -> None:
    snap, series, session, *_ = _base_fixture()
    result = apply_edit(
        session,
        _cmd(
            command_id="stale",
            revision=0,
            series_id=series,
            operation=EditOperation.ADD,
            day=snap.bars[2].date,
            pivot_type=PivotType.LOW,
        ),
        snap,
    )
    assert result.status is EditResultStatus.ERROR
    assert result.code == "STALE_REVISION"


def test_pe14b_duplicate_command_id_is_no_op() -> None:
    snap, series, session, _h1, _l3, h5 = _base_fixture()
    first = apply_edit(
        session,
        _cmd(
            command_id="same-id",
            revision=1,
            series_id=series,
            operation=EditOperation.REMOVE,
            pivot_id=h5.pivot_id,
        ),
        snap,
    )
    assert first.status is EditResultStatus.SUCCESS
    assert first.session is not None
    second = apply_edit(
        first.session,
        _cmd(
            command_id="same-id",
            revision=2,
            series_id=series,
            operation=EditOperation.REMOVE,
            pivot_id=h5.pivot_id,
        ),
        snap,
    )
    assert second.status is EditResultStatus.NO_OP
    assert second.session is None
    assert first.session.revision == 2


def test_pe14c_unsupported_operation_errors() -> None:
    snap, series, session, *_ = _base_fixture()
    result = apply_edit(
        session,
        _cmd(
            command_id="undo",
            revision=1,
            series_id=series,
            operation=EditOperation.UNDO,
        ),
        snap,
    )
    assert result.status is EditResultStatus.ERROR
    assert result.code == "UNSUPPORTED_OPERATION"


# ---------------------------------------------------------------------------
# PE-15: REMOVE missing pivot_id target
# ---------------------------------------------------------------------------
def test_pe15_remove_missing_pivot_errors() -> None:
    snap, series, session, *_ = _base_fixture()
    result = apply_edit(
        session,
        _cmd(
            command_id="rm-missing",
            revision=1,
            series_id=series,
            operation=EditOperation.REMOVE,
            pivot_id="no-such-pivot",
        ),
        snap,
    )
    assert result.status is EditResultStatus.ERROR
    assert result.code == "PIVOT_NOT_FOUND"
    assert session.tombstones == ()
    assert session.revision == 1


# ---------------------------------------------------------------------------
# PE-16: OHLC / auto immutability on success and failure
# ---------------------------------------------------------------------------
def test_pe16_ohlc_and_auto_immutable() -> None:
    snap, series, session, h1, l3, h5 = _base_fixture()
    bars_before = tuple((b.date, b.open, b.high, b.low, b.close) for b in snap.bars)
    auto_before = session.auto_pivots
    ok = apply_edit(
        session,
        _cmd(
            command_id="rm-ok",
            revision=1,
            series_id=series,
            operation=EditOperation.REMOVE,
            pivot_id=h5.pivot_id,
        ),
        snap,
    )
    assert ok.status is EditResultStatus.SUCCESS
    assert ok.session is not None
    assert ok.session.auto_pivots == auto_before == (h1, l3, h5)
    assert tuple((b.date, b.open, b.high, b.low, b.close) for b in snap.bars) == bars_before

    bad = apply_edit(
        session,
        _cmd(
            command_id="rm-bad",
            revision=1,
            series_id=series,
            operation=EditOperation.REMOVE,
            pivot_id=l3.pivot_id,
        ),
        snap,
    )
    assert bad.status is EditResultStatus.CONFLICT
    assert session.auto_pivots == auto_before
    assert tuple((b.date, b.open, b.high, b.low, b.close) for b in snap.bars) == bars_before


# ---------------------------------------------------------------------------
# PE-17: legal ADD after opposite endpoint
# ---------------------------------------------------------------------------
def test_pe17_add_alternating_extension() -> None:
    snap, series, _session0, h1, _l3, _h5 = _base_fixture()
    session = _session(snap, (h1,), effective=(h1,))
    result = apply_edit(
        session,
        _cmd(
            command_id="add-l3",
            revision=1,
            series_id=series,
            operation=EditOperation.ADD,
            day=snap.bars[3].date,
            pivot_type=PivotType.LOW,
        ),
        snap,
    )
    assert result.status is EditResultStatus.SUCCESS
    assert result.session is not None
    assert _seq(result.session.effective_pivots) == [
        (1, PivotType.HIGH, 120.0, PivotSource.AUTO, PivotStatus.CONFIRMED),
        (3, PivotType.LOW, 90.0, PivotSource.MANUAL, PivotStatus.MANUAL),
    ]


# ---------------------------------------------------------------------------
# PE-18: remove all pivots allowed
# ---------------------------------------------------------------------------
def test_pe18_remove_last_remaining_pivot_to_empty() -> None:
    snap = _snapshot_from_hl(highs=[100.0], lows=[90.0])
    series = _series()
    h0 = _pivot(snap, series, 0, PivotType.HIGH, 100.0)
    session = _session(snap, (h0,))
    result = apply_edit(
        session,
        _cmd(
            command_id="rm-only",
            revision=1,
            series_id=series,
            operation=EditOperation.REMOVE,
            pivot_id=h0.pivot_id,
        ),
        snap,
    )
    assert result.status is EditResultStatus.SUCCESS
    assert result.session is not None
    assert result.session.effective_pivots == ()
    assert make_tombstone_key(series, h0.date, PivotType.HIGH) in result.session.tombstones


# ---------------------------------------------------------------------------
# PE-19+: OR-N2 defensive / isolation (characterization where already green)
# ---------------------------------------------------------------------------
def test_pe19_non_zigzag_session_config_not_editable() -> None:
    snap = _snapshot_from_hl(highs=[100.0, 110.0], lows=[90.0, 95.0])
    series = _series()
    h0 = _pivot(snap, series, 0, PivotType.HIGH, 100.0)
    session = Session(
        session_id="test-session",
        active_query=MarketQuery(ticker=snap.ticker, period="1y"),
        snapshot_id=snap.snapshot_id,
        config=AnalysisConfig(
            method=AnalysisMethod.LOCAL_EXTREMA,
            window=5,
            threshold=None,
            override_ranges=(),
            algorithm_version="local-extrema-v1",
        ),
        auto_pivots=(h0,),
        edit_events=(),
        tombstones=(),
        effective_pivots=(h0,),
        history=(),
        revision=1,
    )
    result = apply_edit(
        session,
        _cmd(
            command_id="le-cfg",
            revision=1,
            series_id=series,
            operation=EditOperation.ADD,
            day=snap.bars[1].date,
            pivot_type=PivotType.LOW,
        ),
        snap,
    )
    assert result.status is EditResultStatus.ERROR
    assert result.code == "SERIES_NOT_EDITABLE"
    assert result.session is None
    assert session.revision == 1
    assert session.edit_events == ()


def test_pe20_ticker_mismatch_errors() -> None:
    snap, series, session, *_ = _base_fixture()
    other = _snapshot_from_hl(
        highs=[100.0, 120.0, 110.0, 95.0, 125.0, 130.0],
        lows=[98.0, 115.0, 105.0, 90.0, 118.0, 122.0],
        snapshot_id=snap.snapshot_id,
        ticker="2317.TW",
    )
    result = apply_edit(
        session,
        _cmd(
            command_id="ticker-mis",
            revision=1,
            series_id=series,
            operation=EditOperation.ADD,
            day=other.bars[2].date,
            pivot_type=PivotType.LOW,
        ),
        other,
    )
    assert result.status is EditResultStatus.ERROR
    assert result.code == "TICKER_MISMATCH"
    assert result.session is None


def test_pe21_remove_foreign_series_pivot_id_is_not_found() -> None:
    """Foreign-series pivot_id is absent from derived effective → PIVOT_NOT_FOUND.

    The post-find ``target.series_id != series_id`` guard is unreachable because
    derive filters by editable series_id first (OR-N2 unreachable note).
    """
    snap, series, session, *_ = _base_fixture()
    foreign_id = f"{snap.snapshot_id}|OTHER|ZIGZAG|t0.05|{ALGORITHM}|1|HIGH"
    result = apply_edit(
        session,
        _cmd(
            command_id="rm-foreign",
            revision=1,
            series_id=series,
            operation=EditOperation.REMOVE,
            pivot_id=foreign_id,
        ),
        snap,
    )
    assert result.status is EditResultStatus.ERROR
    assert result.code == "PIVOT_NOT_FOUND"
    assert result.session is None
    assert session.tombstones == ()


def test_pe22_edit_command_add_missing_fields_rejected_by_domain() -> None:
    """ADD without date/type cannot construct EditCommand (unreachable in apply_edit)."""
    with pytest.raises(DomainError) as excinfo:
        EditCommand(
            command_id="bad-add",
            expected_revision=1,
            series_id=_series(),
            operation=EditOperation.ADD,
            date=None,
            pivot_id=None,
            type=None,
            timestamp=datetime(2024, 7, 1, 12, 0, tzinfo=UTC),
        )
    assert excinfo.value.code == "INVALID_STRUCTURE"


def test_pe23_edit_command_remove_missing_pivot_id_rejected_by_domain() -> None:
    """REMOVE without pivot_id cannot construct EditCommand (unreachable in apply_edit)."""
    with pytest.raises(DomainError) as excinfo:
        EditCommand(
            command_id="bad-rm",
            expected_revision=1,
            series_id=_series(),
            operation=EditOperation.REMOVE,
            date=None,
            pivot_id=None,
            type=None,
            timestamp=datetime(2024, 7, 1, 12, 0, tzinfo=UTC),
        )
    assert excinfo.value.code == "INVALID_STRUCTURE"


def test_pe24_reset_and_reconfigure_unsupported() -> None:
    snap, series, session, *_ = _base_fixture()
    for op, cid in (
        (EditOperation.RESET, "reset-op"),
        (EditOperation.RECONFIGURE, "reconfig-op"),
    ):
        result = apply_edit(
            session,
            _cmd(command_id=cid, revision=1, series_id=series, operation=op),
            snap,
        )
        assert result.status is EditResultStatus.ERROR
        assert result.code == "UNSUPPORTED_OPERATION"
        assert result.session is None
