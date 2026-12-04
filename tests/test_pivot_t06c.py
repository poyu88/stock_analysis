"""Independent Golden Cases for T06-C Exceptional Volatility & Same-Bar.

Expectations from SPEC §6.3 (D03-T06-C Frozen). Synthetic OHLC only — not UAT.
"""

from __future__ import annotations

from datetime import UTC, date, datetime, timedelta
from decimal import Decimal

from app.analytics.zigzag import zigzag_series_id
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
from app.editing.ev import is_ev_qualified

ALGORITHM = "zigzag-v1"
THRESHOLD = Decimal("0.05")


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


def _snapshot_ohlc(
    rows: list[tuple[float, float, float, float]],
    *,
    snapshot_id: str = "synthetic-t06c-001",
) -> MarketSnapshot:
    days = _trading_days(date(2024, 1, 2), len(rows))
    bars = tuple(
        _bar(days[i], i, open_=o, high=h, low=low, close=c) for i, (o, h, low, c) in enumerate(rows)
    )
    return MarketSnapshot(
        snapshot_id=snapshot_id,
        ticker="2330.TW",
        exchange_tz="Asia/Taipei",
        currency="TWD",
        provider="synthetic",
        fetched_at=datetime(2024, 6, 1, 0, 0, tzinfo=UTC),
        actual_start=bars[0].date,
        actual_end=bars[-1].date,
        adjustment_mode="raw",
        bars=bars,
        quality_flags=("SESSION_VALIDATED",),
    )


def _series() -> str:
    return zigzag_series_id("2330.TW", THRESHOLD, ALGORITHM)


def _pivot(
    snap: MarketSnapshot,
    series_id: str,
    bar_idx: int,
    pivot_type: PivotType,
    price: float,
    *,
    source: PivotSource = PivotSource.AUTO,
    status: PivotStatus = PivotStatus.CONFIRMED,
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
        confirmed_at_date=bar.date if status is PivotStatus.CONFIRMED else None,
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
) -> Session:
    eff = auto if effective is None else effective
    unlocked = tuple(make_tombstone_key(p.series_id, p.date, p.type) for p in eff)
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
        unlocked_keys=unlocked,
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


def _deadlock_fixture() -> tuple[MarketSnapshot, str, Session, Pivot, Pivot]:
    """Owner dead-lock tape: H@D1(120) → L@D3(95); D2 is EV-wide."""
    snap = _snapshot_ohlc(
        [
            (110.0, 120.0, 105.0, 115.0),
            (115.0, 130.0, 90.0, 120.0),
            (120.0, 125.0, 95.0, 100.0),
        ]
    )
    series = _series()
    h0 = _pivot(
        snap, series, 0, PivotType.HIGH, 120.0, source=PivotSource.MANUAL, status=PivotStatus.MANUAL
    )
    l2 = _pivot(
        snap, series, 2, PivotType.LOW, 95.0, source=PivotSource.MANUAL, status=PivotStatus.MANUAL
    )
    # Empty auto; both anchors are direct MANUAL via synthetic session state.
    session = _session(snap, (), effective=(h0, l2), events=())
    # Rebuild as if MANUALs were added: seed events so derive reproduces anchors.
    add_h = _cmd(
        command_id="seed-h0",
        revision=0,
        series_id=series,
        operation=EditOperation.ADD,
        day=snap.bars[0].date,
        pivot_type=PivotType.HIGH,
    )
    add_l = _cmd(
        command_id="seed-l2",
        revision=0,
        series_id=series,
        operation=EditOperation.ADD,
        day=snap.bars[2].date,
        pivot_type=PivotType.LOW,
    )
    session = _session(
        snap,
        (),
        revision=1,
        events=(add_h, add_l),
        effective=(h0, l2),
    )
    return snap, series, session, h0, l2


def test_ev_dl01_single_add_d2_conflicts_no_same_bar_fill() -> None:
    snap, series, session, _h0, _l2 = _deadlock_fixture()
    assert is_ev_qualified(snap, snap.bars[1].date)

    before = (session.revision, session.edit_events, session.tombstones, session.auto_pivots)
    for pivot_type, command_id in ((PivotType.LOW, "add-l1"), (PivotType.HIGH, "add-h1")):
        result = apply_edit(
            session,
            _cmd(
                command_id=command_id,
                revision=1,
                series_id=series,
                operation=EditOperation.ADD,
                day=snap.bars[1].date,
                pivot_type=pivot_type,
            ),
            snap,
        )
        assert result.status is EditResultStatus.CONFLICT
        assert result.code == "ALTERNATION_CONFLICT"
        assert result.session is None
        assert (
            session.revision,
            session.edit_events,
            session.tombstones,
            session.auto_pivots,
        ) == before


def test_ev_dl02_pair_add_success_structure_order() -> None:
    snap, series, session, _h0, _l2 = _deadlock_fixture()
    auto_before = session.auto_pivots
    result = apply_edit(
        session,
        _cmd(
            command_id="pair-d2",
            revision=1,
            series_id=series,
            operation=EditOperation.PAIR_ADD,
            day=snap.bars[1].date,
        ),
        snap,
    )
    assert result.status is EditResultStatus.SUCCESS
    assert result.session is not None
    eff = result.session.effective_pivots
    assert [(p.bar_idx, p.type, p.price, p.source) for p in eff] == [
        (0, PivotType.HIGH, 120.0, PivotSource.MANUAL),
        (1, PivotType.LOW, 90.0, PivotSource.MANUAL),
        (1, PivotType.HIGH, 130.0, PivotSource.MANUAL),
        (2, PivotType.LOW, 95.0, PivotSource.MANUAL),
    ]
    assert all(p.source is not PivotSource.AUTO_FILL for p in eff)
    assert result.session.auto_pivots == auto_before
    assert result.session.revision == 2
    assert len(result.session.edit_events) == 3
    assert result.session.edit_events[-1].operation is EditOperation.PAIR_ADD


def test_ev_dl02_pair_add_atomic_failure_unchanged() -> None:
    """PAIR_ADD without EV qualification fails atomically."""
    # Quiet middle bar — absolute range too small, relative disabled (<20 history).
    snap = _snapshot_ohlc(
        [
            (110.0, 120.0, 105.0, 115.0),
            (115.0, 116.0, 114.0, 115.0),  # range 2/115 << 8%
            (120.0, 125.0, 95.0, 100.0),
        ]
    )
    series = _series()
    assert not is_ev_qualified(snap, snap.bars[1].date)
    add_h = _cmd(
        command_id="seed-h0",
        revision=0,
        series_id=series,
        operation=EditOperation.ADD,
        day=snap.bars[0].date,
        pivot_type=PivotType.HIGH,
    )
    add_l = _cmd(
        command_id="seed-l2",
        revision=0,
        series_id=series,
        operation=EditOperation.ADD,
        day=snap.bars[2].date,
        pivot_type=PivotType.LOW,
    )
    h0 = _pivot(
        snap, series, 0, PivotType.HIGH, 120.0, source=PivotSource.MANUAL, status=PivotStatus.MANUAL
    )
    l2 = _pivot(
        snap, series, 2, PivotType.LOW, 95.0, source=PivotSource.MANUAL, status=PivotStatus.MANUAL
    )
    session = _session(snap, (), revision=1, events=(add_h, add_l), effective=(h0, l2))
    before = (session.revision, session.edit_events, session.tombstones)
    result = apply_edit(
        session,
        _cmd(
            command_id="pair-fail",
            revision=1,
            series_id=series,
            operation=EditOperation.PAIR_ADD,
            day=snap.bars[1].date,
        ),
        snap,
    )
    assert result.status is EditResultStatus.CONFLICT
    assert result.session is None
    assert (session.revision, session.edit_events, session.tombstones) == before


def test_ev_r2_restore_with_prior_anchor() -> None:
    """Tombstone AUTO L on quiet bar beside AUTO H; restore L without EV (R2)."""
    snap = _snapshot_ohlc(
        [
            (90.0, 95.0, 85.0, 90.0),
            (100.0, 102.0, 98.0, 101.0),  # quiet — not EV
        ]
    )
    series = _series()
    assert not is_ev_qualified(snap, snap.bars[1].date)
    auto_l0 = _pivot(snap, series, 0, PivotType.LOW, 85.0)
    auto_h1 = _pivot(snap, series, 1, PivotType.HIGH, 102.0)
    auto_l1 = _pivot(snap, series, 1, PivotType.LOW, 98.0)
    # Native-style dual on bar1 after L0 (structure LOW→HIGH,LOW).
    session_a = _session(
        snap,
        (auto_l0, auto_h1, auto_l1),
        effective=(auto_l0, auto_h1, auto_l1),
    )
    rem = apply_edit(
        session_a,
        _cmd(
            command_id="rm-l1",
            revision=1,
            series_id=series,
            operation=EditOperation.REMOVE,
            pivot_id=auto_l1.pivot_id,
        ),
        snap,
    )
    assert rem.status is EditResultStatus.SUCCESS
    assert rem.session is not None
    # Promote H1 so opposite is MANUAL when restoring L1.
    promo = apply_edit(
        rem.session,
        _cmd(
            command_id="promo-h1",
            revision=2,
            series_id=series,
            operation=EditOperation.ADD,
            day=snap.bars[1].date,
            pivot_type=PivotType.HIGH,
        ),
        snap,
    )
    assert promo.status is EditResultStatus.SUCCESS
    assert promo.session is not None
    restore = apply_edit(
        promo.session,
        _cmd(
            command_id="restore-l1",
            revision=3,
            series_id=series,
            operation=EditOperation.ADD,
            day=snap.bars[1].date,
            pivot_type=PivotType.LOW,
        ),
        snap,
    )
    assert restore.status is EditResultStatus.SUCCESS
    assert restore.session is not None
    eff = restore.session.effective_pivots
    assert [(p.bar_idx, p.type, p.source) for p in eff] == [
        (0, PivotType.LOW, PivotSource.AUTO),
        (1, PivotType.HIGH, PivotSource.MANUAL),
        (1, PivotType.LOW, PivotSource.MANUAL),
    ]


def test_ev_s1_single_opposite_add_with_ev() -> None:
    """Single ADD opposite on EV bar with prior HIGH → L,H structure."""
    # Build 22 quiet bars then a wide bar so absolute EV passes; prior HIGH on bar0.
    rows: list[tuple[float, float, float, float]] = [(100.0, 101.0, 99.0, 100.0)]
    for _ in range(20):
        rows.append((100.0, 101.0, 99.5, 100.0))
    rows.append((100.0, 130.0, 90.0, 110.0))  # wide; prev_close=100 → range=0.40
    snap = _snapshot_ohlc(rows)
    series = _series()
    wide = snap.bars[-1]
    assert is_ev_qualified(snap, wide.date)
    h0 = _pivot(snap, series, 0, PivotType.HIGH, 101.0)
    # Place AUTO HIGH on wide bar first (same-bar single from auto).
    h_wide = _pivot(snap, series, wide.bar_idx, PivotType.HIGH, 130.0)
    session = _session(snap, (h0, h_wide), effective=(h0, h_wide))
    result = apply_edit(
        session,
        _cmd(
            command_id="add-low-wide",
            revision=1,
            series_id=series,
            operation=EditOperation.ADD,
            day=wide.date,
            pivot_type=PivotType.LOW,
        ),
        snap,
    )
    assert result.status is EditResultStatus.SUCCESS
    assert result.session is not None
    eff = result.session.effective_pivots
    # Between h0 and wide dual there may be fills — ensure wide dual ordered L,H
    # after some prior HIGH (either h0 or a fill). Find same-bar pair at wide.
    pair = [p for p in eff if p.bar_idx == wide.bar_idx]
    assert [(p.type, p.price, p.source) for p in pair] == [
        (PivotType.LOW, 90.0, PivotSource.MANUAL),
        (PivotType.HIGH, 130.0, PivotSource.AUTO),
    ]
    idx = eff.index(pair[0])
    assert idx > 0
    assert eff[idx - 1].type is PivotType.HIGH


def test_ev_c05_pair_add_not_auto_fill() -> None:
    snap, series, session, _, _ = _deadlock_fixture()
    result = apply_edit(
        session,
        _cmd(
            command_id="pair-nofill",
            revision=1,
            series_id=series,
            operation=EditOperation.PAIR_ADD,
            day=snap.bars[1].date,
        ),
        snap,
    )
    assert result.status is EditResultStatus.SUCCESS
    assert result.session is not None
    assert not any(p.source is PivotSource.AUTO_FILL for p in result.session.effective_pivots)


def test_ev_c07_non_exception_pe05_style_still_conflicts() -> None:
    """Quiet same-bar opposite ADD remains CONFLICT (Authorized Evolution non-exception)."""
    snap = _snapshot_ohlc(
        [
            (99.0, 100.0, 98.0, 99.0),
            (118.0, 120.0, 115.0, 118.0),
            (108.0, 110.0, 105.0, 108.0),
            (92.0, 95.0, 90.0, 92.0),
            (120.0, 125.0, 118.0, 120.0),
            (125.0, 130.0, 122.0, 125.0),
        ]
    )
    series = _series()
    h1 = _pivot(snap, series, 1, PivotType.HIGH, 120.0)
    l3 = _pivot(snap, series, 3, PivotType.LOW, 90.0)
    h5 = _pivot(snap, series, 5, PivotType.HIGH, 130.0, status=PivotStatus.PROVISIONAL)
    session = _session(snap, (h1, l3, h5))
    assert not is_ev_qualified(snap, h1.date)
    result = apply_edit(
        session,
        _cmd(
            command_id="pe05-style",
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


def test_ev_auto_set_unchanged_after_pair_add() -> None:
    snap, series, session, _, _ = _deadlock_fixture()
    auto_before = session.auto_pivots
    ohlc_before = tuple((b.open, b.high, b.low, b.close) for b in snap.bars)
    result = apply_edit(
        session,
        _cmd(
            command_id="pair-immut",
            revision=1,
            series_id=series,
            operation=EditOperation.PAIR_ADD,
            day=snap.bars[1].date,
        ),
        snap,
    )
    assert result.status is EditResultStatus.SUCCESS
    assert result.session is not None
    assert result.session.auto_pivots == auto_before
    assert tuple((b.open, b.high, b.low, b.close) for b in snap.bars) == ohlc_before


# --- EV-PARAM / EV-C06 Golden (ICR-T06C-N2; Frozen V05c necessary cases) ---


def _quiet_history_then_target(
    *,
    history_count: int,
    history_high: float,
    history_low: float,
    target_high: float,
    target_low: float,
    base_close: float = 100.0,
) -> MarketSnapshot:
    """Build ``history_count`` same-shape bars then one target (ICR EV-PARAM probes)."""
    rows: list[tuple[float, float, float, float]] = [
        (base_close, base_close + 0.5, base_close - 0.5, base_close)
    ]
    for _ in range(history_count):
        rows.append((base_close, history_high, history_low, base_close))
    mid = (target_high + target_low) / 2.0
    rows.append((mid, target_high, target_low, mid))
    return _snapshot_ohlc(rows, snapshot_id="synthetic-t06c-ev-param")


def test_ev_param_relative_only_qualifies() -> None:
    """C01/C08: absolute fails (<0.08) but relative OR passes (range >= 2*median)."""
    # 20x range=0.02 -> median 0.02; target range=0.05 >= 0.04 and < 0.08.
    snap = _quiet_history_then_target(
        history_count=20,
        history_high=102.0,
        history_low=100.0,
        target_high=105.0,
        target_low=100.0,
    )
    target = snap.bars[-1]
    assert (target.high - target.low) / snap.bars[-2].close < 0.08
    assert is_ev_qualified(snap, target.date)


def test_ev_param_median_zero_uses_absolute_only() -> None:
    """C04: normal_range=0 disables relative; absolute ≥0.08 still qualifies."""
    # Flat history → prior ranges 0 → median 0 → relative off.
    snap_ok = _quiet_history_then_target(
        history_count=20,
        history_high=100.0,
        history_low=100.0,
        target_high=108.0,
        target_low=100.0,
    )
    snap_fail = _quiet_history_then_target(
        history_count=20,
        history_high=100.0,
        history_low=100.0,
        target_high=107.0,
        target_low=100.0,
    )
    assert is_ev_qualified(snap_ok, snap_ok.bars[-1].date)
    assert not is_ev_qualified(snap_fail, snap_fail.bars[-1].date)


def test_ev_param_no_previous_close_unqualified() -> None:
    """C04: first bar / missing previous_close → not EV-qualified."""
    snap = _snapshot_ohlc([(100.0, 120.0, 80.0, 100.0), (100.0, 101.0, 99.0, 100.0)])
    assert not is_ev_qualified(snap, snap.bars[0].date)


def test_ev_param_absolute_threshold_inclusive() -> None:
    """C08: absolute_ok uses ≥ abs_thr=0.08 (inclusive boundary)."""
    # Short history → relative disabled; isolate absolute boundary.
    snap_eq = _snapshot_ohlc(
        [
            (100.0, 100.5, 99.5, 100.0),
            (100.0, 108.0, 100.0, 104.0),  # range 8/100 = 0.08
        ]
    )
    snap_below = _snapshot_ohlc(
        [
            (100.0, 100.5, 99.5, 100.0),
            (100.0, 107.9, 100.0, 104.0),  # range 7.9/100 = 0.079
        ]
    )
    assert is_ev_qualified(snap_eq, snap_eq.bars[1].date)
    assert not is_ev_qualified(snap_below, snap_below.bars[1].date)


def test_ev_c06_no_prior_anchor_pair_add_conflicts() -> None:
    """C06: manual same-bar dual with no prior pivot → CONFLICT; atomic."""
    snap = _snapshot_ohlc(
        [
            (100.0, 101.0, 99.0, 100.0),
            (100.0, 130.0, 90.0, 110.0),  # EV-wide
        ]
    )
    series = _series()
    assert is_ev_qualified(snap, snap.bars[1].date)
    session = _session(snap, (), revision=1, events=(), effective=())
    before = (session.revision, session.edit_events, session.tombstones)
    result = apply_edit(
        session,
        _cmd(
            command_id="pair-no-prior",
            revision=1,
            series_id=series,
            operation=EditOperation.PAIR_ADD,
            day=snap.bars[1].date,
        ),
        snap,
    )
    assert result.status is EditResultStatus.CONFLICT
    assert result.code == "SAME_BAR_OPPOSITE_TYPE"
    assert result.session is None
    assert (session.revision, session.edit_events, session.tombstones) == before


def test_ev_c06_prior_low_pair_add_reorders_high_low() -> None:
    """C06 legal reassignment: prior LOW → same-bar HIGH, LOW."""
    snap = _snapshot_ohlc(
        [
            (90.0, 95.0, 85.0, 90.0),
            (100.0, 130.0, 90.0, 110.0),
        ]
    )
    series = _series()
    assert is_ev_qualified(snap, snap.bars[1].date)
    add_l0 = _cmd(
        command_id="seed-l0",
        revision=0,
        series_id=series,
        operation=EditOperation.ADD,
        day=snap.bars[0].date,
        pivot_type=PivotType.LOW,
    )
    l0 = _pivot(
        snap, series, 0, PivotType.LOW, 85.0, source=PivotSource.MANUAL, status=PivotStatus.MANUAL
    )
    session = _session(snap, (), revision=1, events=(add_l0,), effective=(l0,))
    result = apply_edit(
        session,
        _cmd(
            command_id="pair-after-low",
            revision=1,
            series_id=series,
            operation=EditOperation.PAIR_ADD,
            day=snap.bars[1].date,
        ),
        snap,
    )
    assert result.status is EditResultStatus.SUCCESS
    assert result.session is not None
    assert [(p.bar_idx, p.type, p.price) for p in result.session.effective_pivots] == [
        (0, PivotType.LOW, 85.0),
        (1, PivotType.HIGH, 130.0),
        (1, PivotType.LOW, 90.0),
    ]


def test_ev_c06_remove_prior_anchor_conflicts_atomically() -> None:
    """C06: removing the sole prior of a manual dual → CONFLICT; state unchanged."""
    snap, series, session, h0, _l2 = _deadlock_fixture()
    paired = apply_edit(
        session,
        _cmd(
            command_id="pair-then-rm",
            revision=1,
            series_id=series,
            operation=EditOperation.PAIR_ADD,
            day=snap.bars[1].date,
        ),
        snap,
    )
    assert paired.status is EditResultStatus.SUCCESS
    assert paired.session is not None
    live = paired.session
    before = (live.revision, live.edit_events, live.tombstones, live.effective_pivots)
    # After Pair ADD, H@D1(120) is the sole prior of the D2 dual (L then H).
    result = apply_edit(
        live,
        _cmd(
            command_id="rm-prior-h0",
            revision=live.revision,
            series_id=series,
            operation=EditOperation.REMOVE,
            pivot_id=h0.pivot_id,
        ),
        snap,
    )
    assert result.status is EditResultStatus.CONFLICT
    assert result.code == "SAME_BAR_OPPOSITE_TYPE"
    assert result.session is None
    assert (
        live.revision,
        live.edit_events,
        live.tombstones,
        live.effective_pivots,
    ) == before
