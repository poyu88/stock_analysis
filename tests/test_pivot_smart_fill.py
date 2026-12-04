"""T06-B Smart Fill Golden Cases (FR-05 / V05b / D03-T06-B).

Synthetic only — not formal Independent UAT. Expectations are hand-derived.
"""

from __future__ import annotations

from datetime import UTC, date, datetime, timedelta
from decimal import Decimal

from app.analytics.zigzag import detect_zigzag, make_zigzag_config, zigzag_series_id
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
from app.editing.reconcile import derive_effective_pivots, reconcile_effective_pivots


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
    snapshot_id: str = "synthetic-t06b-001",
    ticker: str = "2330.TW",
    start: date = date(2024, 1, 2),
    opens: list[float] | None = None,
    closes: list[float] | None = None,
) -> MarketSnapshot:
    assert len(highs) == len(lows)
    days = _trading_days(start, len(highs))
    bars = tuple(
        _bar(
            days[i],
            i,
            high=highs[i],
            low=lows[i],
            open_=None if opens is None else opens[i],
            close=None if closes is None else closes[i],
        )
        for i in range(len(highs))
    )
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
        quality_flags=("SESSION_VALIDATED",),
    )


ALGORITHM = "zigzag-v1"
THRESHOLD = Decimal("0.05")


def _series(ticker: str = "2330.TW", threshold: Decimal = THRESHOLD) -> str:
    return zigzag_series_id(ticker, threshold, ALGORITHM)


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
        threshold=THRESHOLD if "t0.05" in series_id else Decimal("0.20"),
        algorithm_version=ALGORITHM,
    )


def _session(
    snap: MarketSnapshot,
    auto: tuple[Pivot, ...],
    *,
    threshold: Decimal = THRESHOLD,
    revision: int = 1,
    events: tuple[EditCommand, ...] = (),
    tombstones: tuple[str, ...] = (),
    effective: tuple[Pivot, ...] | None = None,
    unlocked_keys: tuple[str, ...] | None = None,
) -> Session:
    eff = auto if effective is None else effective
    if unlocked_keys is None:
        unlocked_keys = tuple(make_tombstone_key(p.series_id, p.date, p.type) for p in eff)
    return Session(
        session_id="test-session",
        active_query=MarketQuery(ticker=snap.ticker, period="1y"),
        snapshot_id=snap.snapshot_id,
        config=AnalysisConfig(
            method=AnalysisMethod.ZIGZAG,
            window=None,
            threshold=threshold,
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


def _base_hl() -> tuple[MarketSnapshot, str, Session, Pivot]:
    snap = _snapshot_from_hl(
        highs=[100.0, 120.0, 110.0, 95.0, 125.0, 130.0],
        lows=[98.0, 115.0, 105.0, 90.0, 118.0, 122.0],
    )
    series = _series()
    h1 = _pivot(snap, series, 1, PivotType.HIGH, 120.0)
    return snap, series, _session(snap, (h1,), effective=(h1,)), h1


def test_sf01_high_high_fills_low() -> None:
    snap, series, session, _h1 = _base_hl()
    result = apply_edit(
        session,
        _cmd(
            command_id="sf01",
            revision=1,
            series_id=series,
            operation=EditOperation.ADD,
            day=snap.bars[5].date,
            pivot_type=PivotType.HIGH,
        ),
        snap,
    )
    assert result.status is EditResultStatus.SUCCESS
    assert result.session is not None
    assert _seq(result.session.effective_pivots) == [
        (1, PivotType.HIGH, 120.0, PivotSource.AUTO, PivotStatus.CONFIRMED),
        (3, PivotType.LOW, 90.0, PivotSource.AUTO_FILL, PivotStatus.MANUAL),
        (5, PivotType.HIGH, 130.0, PivotSource.MANUAL, PivotStatus.MANUAL),
    ]
    assert result.session.effective_pivots[1].confirmed_at_date is None


def test_sf02_low_low_fills_high() -> None:
    snap = _snapshot_from_hl(
        highs=[100.0, 95.0, 110.0, 105.0, 120.0],
        lows=[90.0, 80.0, 100.0, 85.0, 110.0],
    )
    series = _series()
    l0 = _pivot(snap, series, 0, PivotType.LOW, 90.0)
    session = _session(snap, (l0,), effective=(l0,))
    result = apply_edit(
        session,
        _cmd(
            command_id="sf02",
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
    # between L0 and L3, max High is bar2=110
    assert _seq(result.session.effective_pivots) == [
        (0, PivotType.LOW, 90.0, PivotSource.AUTO, PivotStatus.CONFIRMED),
        (2, PivotType.HIGH, 110.0, PivotSource.AUTO_FILL, PivotStatus.MANUAL),
        (3, PivotType.LOW, 85.0, PivotSource.MANUAL, PivotStatus.MANUAL),
    ]


def test_sf03_tie_takes_earliest_bar() -> None:
    snap = _snapshot_from_hl(
        highs=[100.0, 120.0, 110.0, 110.0, 130.0],
        lows=[95.0, 115.0, 90.0, 90.0, 120.0],
    )
    series = _series()
    h1 = _pivot(snap, series, 1, PivotType.HIGH, 120.0)
    session = _session(snap, (h1,), effective=(h1,))
    result = apply_edit(
        session,
        _cmd(
            command_id="sf03",
            revision=1,
            series_id=series,
            operation=EditOperation.ADD,
            day=snap.bars[4].date,
            pivot_type=PivotType.HIGH,
        ),
        snap,
    )
    assert result.status is EditResultStatus.SUCCESS
    assert result.session is not None
    fill = result.session.effective_pivots[1]
    assert fill.bar_idx == 2
    assert fill.price == 90.0
    assert fill.source is PivotSource.AUTO_FILL


def test_b01_remove_auto_fill_conflicts() -> None:
    snap, series, session, _h1 = _base_hl()
    filled = apply_edit(
        session,
        _cmd(
            command_id="b01-add",
            revision=1,
            series_id=series,
            operation=EditOperation.ADD,
            day=snap.bars[5].date,
            pivot_type=PivotType.HIGH,
        ),
        snap,
    )
    assert filled.session is not None
    fill = filled.session.effective_pivots[1]
    assert fill.source is PivotSource.AUTO_FILL
    before = (
        filled.session.revision,
        filled.session.edit_events,
        filled.session.tombstones,
        filled.session.effective_pivots,
    )
    bad = apply_edit(
        filled.session,
        _cmd(
            command_id="b01-rm-fill",
            revision=2,
            series_id=series,
            operation=EditOperation.REMOVE,
            pivot_id=fill.pivot_id,
        ),
        snap,
    )
    assert bad.status is EditResultStatus.CONFLICT
    # Authorized Evolution (Owner 2026-12-02): source-based B01 → Lock gate.
    assert bad.code == "PIVOT_LOCKED"
    assert bad.session is None
    assert (
        filled.session.revision,
        filled.session.edit_events,
        filled.session.tombstones,
        filled.session.effective_pivots,
    ) == before
    assert "鎖定" in bad.message or "Locked" in bad.message


def test_b05_promote_auto_fill_keeps_id() -> None:
    snap, series, session, _h1 = _base_hl()
    filled = apply_edit(
        session,
        _cmd(
            command_id="b05-add-h5",
            revision=1,
            series_id=series,
            operation=EditOperation.ADD,
            day=snap.bars[5].date,
            pivot_type=PivotType.HIGH,
        ),
        snap,
    )
    assert filled.session is not None
    fill = filled.session.effective_pivots[1]
    fill_id = fill.pivot_id
    promoted = apply_edit(
        filled.session,
        _cmd(
            command_id="b05-promote",
            revision=2,
            series_id=series,
            operation=EditOperation.ADD,
            day=fill.date,
            pivot_type=PivotType.LOW,
        ),
        snap,
    )
    assert promoted.status is EditResultStatus.SUCCESS
    assert promoted.session is not None
    mid = promoted.session.effective_pivots[1]
    assert mid.pivot_id == fill_id
    assert mid.source is PivotSource.MANUAL
    assert mid.status is PivotStatus.MANUAL
    assert mid.confirmed_at_date is None
    assert "promoted" in promoted.message.lower() or "MANUAL" in promoted.message


def test_n3_same_bar_opposite_on_auto_fill_precheck() -> None:
    """Non-EV same-bar opposite on AUTO_FILL bar → CONFLICT (T06-C C07 regression).

    Fill bar range is intentionally below EV absolute threshold so this remains a
    non-exception path (Authorized Evolution preserves pe05/SF-17-style rejects).
    """
    snap = _snapshot_from_hl(
        highs=[100.0, 120.0, 115.0, 110.5, 118.0, 130.0],
        lows=[95.0, 110.0, 109.0, 108.5, 109.5, 120.0],
    )
    series = _series()
    h1 = _pivot(snap, series, 1, PivotType.HIGH, 120.0)
    session = _session(snap, (h1,), effective=(h1,))
    step1 = apply_edit(
        session,
        _cmd(
            command_id="n3-add-h5",
            revision=1,
            series_id=series,
            operation=EditOperation.ADD,
            day=snap.bars[5].date,
            pivot_type=PivotType.HIGH,
        ),
        snap,
    )
    assert step1.session is not None
    assert step1.session.effective_pivots[1].bar_idx == 3
    assert step1.session.effective_pivots[1].source is PivotSource.AUTO_FILL
    before = (
        step1.session.revision,
        step1.session.edit_events,
        step1.session.tombstones,
    )
    bad = apply_edit(
        step1.session,
        _cmd(
            command_id="n3-add-h3",
            revision=2,
            series_id=series,
            operation=EditOperation.ADD,
            day=snap.bars[3].date,
            pivot_type=PivotType.HIGH,
        ),
        snap,
    )
    assert bad.status is EditResultStatus.CONFLICT
    assert bad.code == "SAME_BAR_OPPOSITE_TYPE"
    assert bad.session is None
    assert (
        step1.session.revision,
        step1.session.edit_events,
        step1.session.tombstones,
    ) == before


def test_n4_subswing_vs_correction() -> None:
    snap = _snapshot_from_hl(
        highs=[100.0, 120.0, 110.0, 105.0, 115.0, 108.0, 112.0, 95.0, 125.0, 130.0],
        lows=[95.0, 115.0, 100.0, 85.0, 100.0, 90.0, 95.0, 80.0, 118.0, 122.0],
    )
    series = _series()
    h1 = _pivot(snap, series, 1, PivotType.HIGH, 120.0)
    session0 = _session(snap, (h1,), effective=(h1,))
    with_h9 = apply_edit(
        session0,
        _cmd(
            command_id="n4-add-h9",
            revision=1,
            series_id=series,
            operation=EditOperation.ADD,
            day=snap.bars[9].date,
            pivot_type=PivotType.HIGH,
        ),
        snap,
    )
    assert with_h9.session is not None
    # canonical min between 1 and 9 is bar7 low=80
    assert with_h9.session.effective_pivots[1].bar_idx == 7
    assert with_h9.session.effective_pivots[1].source is PivotSource.AUTO_FILL

    # A: ADD H5 → two fills
    sub = apply_edit(
        with_h9.session,
        _cmd(
            command_id="n4-add-h5",
            revision=2,
            series_id=series,
            operation=EditOperation.ADD,
            day=snap.bars[5].date,
            pivot_type=PivotType.HIGH,
        ),
        snap,
    )
    assert sub.status is EditResultStatus.SUCCESS
    assert sub.session is not None
    assert _seq(sub.session.effective_pivots) == [
        (1, PivotType.HIGH, 120.0, PivotSource.AUTO, PivotStatus.CONFIRMED),
        (3, PivotType.LOW, 85.0, PivotSource.AUTO_FILL, PivotStatus.MANUAL),
        (5, PivotType.HIGH, 108.0, PivotSource.MANUAL, PivotStatus.MANUAL),
        (7, PivotType.LOW, 80.0, PivotSource.AUTO_FILL, PivotStatus.MANUAL),
        (9, PivotType.HIGH, 130.0, PivotSource.MANUAL, PivotStatus.MANUAL),
    ]

    # B from with_h9: ADD L3 → correction, L7 disappears
    corr = apply_edit(
        with_h9.session,
        _cmd(
            command_id="n4-add-l3",
            revision=2,
            series_id=series,
            operation=EditOperation.ADD,
            day=snap.bars[3].date,
            pivot_type=PivotType.LOW,
        ),
        snap,
    )
    assert corr.status is EditResultStatus.SUCCESS
    assert corr.session is not None
    assert _seq(corr.session.effective_pivots) == [
        (1, PivotType.HIGH, 120.0, PivotSource.AUTO, PivotStatus.CONFIRMED),
        (3, PivotType.LOW, 85.0, PivotSource.MANUAL, PivotStatus.MANUAL),
        (9, PivotType.HIGH, 130.0, PivotSource.MANUAL, PivotStatus.MANUAL),
    ]


def test_n1_case_b_detect_zigzag_e2e() -> None:
    """OR-N1 Case B: detect_zigzag @0.20 then public apply_edit chain."""
    opens = [76.0, 97.0, 89.0, 125.0, 108.0, 98.0, 110.0, 125.0]
    highs = [77.0, 100.0, 90.0, 130.0, 110.0, 100.0, 117.0, 130.0]
    lows = [75.0, 97.0, 85.0, 125.0, 100.0, 95.0, 110.0, 125.0]
    closes = [76.0, 99.0, 86.0, 129.0, 102.0, 96.0, 116.0, 129.0]
    snap = _snapshot_from_hl(
        highs,
        lows,
        snapshot_id="synthetic-case-b",
        opens=opens,
        closes=closes,
    )
    threshold = Decimal("0.20")
    cfg = make_zigzag_config(threshold)
    auto = detect_zigzag(snap, cfg)
    series = _series(threshold=threshold)
    assert [(p.bar_idx, p.type, p.price, p.status) for p in auto] == [
        (0, PivotType.LOW, 75.0, PivotStatus.CONFIRMED),
        (3, PivotType.HIGH, 130.0, PivotStatus.CONFIRMED),
        (5, PivotType.LOW, 95.0, PivotStatus.CONFIRMED),
        (7, PivotType.HIGH, 130.0, PivotStatus.PROVISIONAL),
    ]
    assert auto[0].confirmed_at_date == snap.bars[1].date
    assert auto[1].confirmed_at_date == snap.bars[4].date
    assert auto[2].confirmed_at_date == snap.bars[6].date
    assert auto[3].confirmed_at_date is None

    session = _session(snap, auto, threshold=threshold)
    assert session.auto_pivots == auto

    s1 = apply_edit(
        session,
        _cmd(
            command_id="cb-rm-l0",
            revision=1,
            series_id=series,
            operation=EditOperation.REMOVE,
            pivot_id=auto[0].pivot_id,
        ),
        snap,
    )
    assert s1.status is EditResultStatus.SUCCESS
    assert s1.session is not None
    assert _seq(s1.session.effective_pivots) == [
        (3, PivotType.HIGH, 130.0, PivotSource.AUTO, PivotStatus.CONFIRMED),
        (5, PivotType.LOW, 95.0, PivotSource.AUTO, PivotStatus.CONFIRMED),
        (7, PivotType.HIGH, 130.0, PivotSource.AUTO, PivotStatus.PROVISIONAL),
    ]

    s2 = apply_edit(
        s1.session,
        _cmd(
            command_id="cb-rm-h3",
            revision=2,
            series_id=series,
            operation=EditOperation.REMOVE,
            pivot_id=auto[1].pivot_id,
        ),
        snap,
    )
    assert s2.status is EditResultStatus.SUCCESS
    assert s2.session is not None
    assert _seq(s2.session.effective_pivots) == [
        (5, PivotType.LOW, 95.0, PivotSource.AUTO, PivotStatus.CONFIRMED),
        (7, PivotType.HIGH, 130.0, PivotSource.AUTO, PivotStatus.PROVISIONAL),
    ]

    s3 = apply_edit(
        s2.session,
        _cmd(
            command_id="cb-add-h1",
            revision=3,
            series_id=series,
            operation=EditOperation.ADD,
            day=snap.bars[1].date,
            pivot_type=PivotType.HIGH,
        ),
        snap,
    )
    assert s3.status is EditResultStatus.SUCCESS
    assert s3.session is not None
    assert _seq(s3.session.effective_pivots) == [
        (1, PivotType.HIGH, 100.0, PivotSource.MANUAL, PivotStatus.MANUAL),
        (5, PivotType.LOW, 95.0, PivotSource.AUTO, PivotStatus.CONFIRMED),
        (7, PivotType.HIGH, 130.0, PivotSource.AUTO, PivotStatus.PROVISIONAL),
    ]

    s4 = apply_edit(
        s3.session,
        _cmd(
            command_id="cb-rm-l5",
            revision=4,
            series_id=series,
            operation=EditOperation.REMOVE,
            pivot_id=auto[2].pivot_id,
        ),
        snap,
    )
    assert s4.status is EditResultStatus.SUCCESS
    assert s4.session is not None
    assert _seq(s4.session.effective_pivots) == [
        (1, PivotType.HIGH, 100.0, PivotSource.MANUAL, PivotStatus.MANUAL),
        (2, PivotType.LOW, 85.0, PivotSource.AUTO_FILL, PivotStatus.MANUAL),
        (7, PivotType.HIGH, 130.0, PivotSource.AUTO, PivotStatus.PROVISIONAL),
    ]
    assert s4.session.auto_pivots == auto
    assert s4.session.revision == 5
    expected_tombs = {
        make_tombstone_key(series, snap.bars[0].date, PivotType.LOW),
        make_tombstone_key(series, snap.bars[3].date, PivotType.HIGH),
        make_tombstone_key(series, snap.bars[5].date, PivotType.LOW),
    }
    assert set(s4.session.tombstones) == expected_tombs


def test_n2_event_replay_prefixes() -> None:
    snap, series, session, h1 = _base_hl()
    # Independent expected tombstones per successful prefix (not taken from SUT alone).
    expected_tombs: list[tuple[str, ...]] = [
        (),  # after ADD H5
        (),  # after ADD L2
        (make_tombstone_key(series, snap.bars[2].date, PivotType.LOW),),
        (),  # after re-ADD L2
        (make_tombstone_key(series, snap.bars[2].date, PivotType.LOW),),
        (make_tombstone_key(series, snap.bars[2].date, PivotType.LOW),),
    ]
    expected_seqs = [
        [
            (1, PivotType.HIGH, 120.0, PivotSource.AUTO, PivotStatus.CONFIRMED),
            (3, PivotType.LOW, 90.0, PivotSource.AUTO_FILL, PivotStatus.MANUAL),
            (5, PivotType.HIGH, 130.0, PivotSource.MANUAL, PivotStatus.MANUAL),
        ],
        [
            (1, PivotType.HIGH, 120.0, PivotSource.AUTO, PivotStatus.CONFIRMED),
            (2, PivotType.LOW, 105.0, PivotSource.MANUAL, PivotStatus.MANUAL),
            (5, PivotType.HIGH, 130.0, PivotSource.MANUAL, PivotStatus.MANUAL),
        ],
        [
            (1, PivotType.HIGH, 120.0, PivotSource.AUTO, PivotStatus.CONFIRMED),
            (3, PivotType.LOW, 90.0, PivotSource.AUTO_FILL, PivotStatus.MANUAL),
            (5, PivotType.HIGH, 130.0, PivotSource.MANUAL, PivotStatus.MANUAL),
        ],
        [
            (1, PivotType.HIGH, 120.0, PivotSource.AUTO, PivotStatus.CONFIRMED),
            (2, PivotType.LOW, 105.0, PivotSource.MANUAL, PivotStatus.MANUAL),
            (5, PivotType.HIGH, 130.0, PivotSource.MANUAL, PivotStatus.MANUAL),
        ],
        [
            (1, PivotType.HIGH, 120.0, PivotSource.AUTO, PivotStatus.CONFIRMED),
            (3, PivotType.LOW, 90.0, PivotSource.AUTO_FILL, PivotStatus.MANUAL),
            (5, PivotType.HIGH, 130.0, PivotSource.MANUAL, PivotStatus.MANUAL),
        ],
        [
            (1, PivotType.HIGH, 120.0, PivotSource.AUTO, PivotStatus.CONFIRMED),
            (3, PivotType.LOW, 90.0, PivotSource.MANUAL, PivotStatus.MANUAL),
            (5, PivotType.HIGH, 130.0, PivotSource.MANUAL, PivotStatus.MANUAL),
        ],
    ]

    commands = [
        _cmd(
            command_id="n2-1",
            revision=1,
            series_id=series,
            operation=EditOperation.ADD,
            day=snap.bars[5].date,
            pivot_type=PivotType.HIGH,
        ),
        _cmd(
            command_id="n2-2",
            revision=2,
            series_id=series,
            operation=EditOperation.ADD,
            day=snap.bars[2].date,
            pivot_type=PivotType.LOW,
        ),
        None,  # filled with REMOVE L2 pivot_id later
        _cmd(
            command_id="n2-4",
            revision=4,
            series_id=series,
            operation=EditOperation.ADD,
            day=snap.bars[2].date,
            pivot_type=PivotType.LOW,
        ),
        None,
        _cmd(
            command_id="n2-6",
            revision=6,
            series_id=series,
            operation=EditOperation.ADD,
            day=snap.bars[3].date,
            pivot_type=PivotType.LOW,
        ),
    ]

    current = session
    success_sessions: list[Session] = []
    for index in range(6):
        if index in {2, 4}:
            target = next(
                p for p in current.effective_pivots if p.bar_idx == 2 and p.type is PivotType.LOW
            )
            cmd = _cmd(
                command_id=f"n2-{index + 1}",
                revision=index + 1,
                series_id=series,
                operation=EditOperation.REMOVE,
                pivot_id=target.pivot_id,
            )
        else:
            cmd = commands[index]
            assert cmd is not None
        result = apply_edit(current, cmd, snap)
        assert result.status is EditResultStatus.SUCCESS, (index, result.code, result.message)
        assert result.session is not None
        assert _seq(result.session.effective_pivots) == expected_seqs[index]
        assert result.session.tombstones == expected_tombs[index]
        assert result.session.revision == index + 2
        assert result.session.auto_pivots == (h1,)

        # Path C: reconcile with independent expected tombs + events
        derived, conflict, _blocked = reconcile_effective_pivots(
            (h1,),
            result.session.edit_events,
            expected_tombs[index],
            snap,
            series_id=series,
            threshold=THRESHOLD,
            algorithm_version=ALGORITHM,
        )
        assert conflict is None
        assert _seq(derived) == expected_seqs[index]

        # Path B: replay the same successful command prefix from the initial session
        replay = session
        for event in result.session.edit_events:
            replay_result = apply_edit(
                replay,
                EditCommand(
                    command_id=event.command_id,
                    expected_revision=replay.revision,
                    series_id=event.series_id,
                    operation=event.operation,
                    date=event.date,
                    pivot_id=event.pivot_id,
                    type=event.type,
                    timestamp=event.timestamp,
                ),
                snap,
            )
            assert replay_result.status is EditResultStatus.SUCCESS
            assert replay_result.session is not None
            replay = replay_result.session
        assert _seq(replay.effective_pivots) == expected_seqs[index]
        assert replay.tombstones == expected_tombs[index]
        assert replay.revision == result.session.revision
        assert [
            (p.pivot_id, p.source, p.status, p.confirmed_at_date) for p in replay.effective_pivots
        ] == [
            (p.pivot_id, p.source, p.status, p.confirmed_at_date)
            for p in result.session.effective_pivots
        ]

        success_sessions.append(result.session)
        current = result.session

    # Step 7: REMOVE L3 (now MANUAL canonical) → CONFLICT; preserve step 6
    l3 = next(p for p in current.effective_pivots if p.bar_idx == 3)
    before = (
        current.revision,
        current.edit_events,
        current.tombstones,
        current.effective_pivots,
    )
    failed = apply_edit(
        current,
        _cmd(
            command_id="n2-7",
            revision=7,
            series_id=series,
            operation=EditOperation.REMOVE,
            pivot_id=l3.pivot_id,
        ),
        snap,
    )
    assert failed.status is EditResultStatus.CONFLICT
    assert failed.code == "REMOVE_REQUIRES_SAME_PIVOT"
    assert (
        current.revision,
        current.edit_events,
        current.tombstones,
        current.effective_pivots,
    ) == before
    assert len(success_sessions) == 6


def test_b03_cancel_manual_correction_restores_fill() -> None:
    snap, series, session, _h1 = _base_hl()
    s1 = apply_edit(
        session,
        _cmd(
            command_id="c-add-h5",
            revision=1,
            series_id=series,
            operation=EditOperation.ADD,
            day=snap.bars[5].date,
            pivot_type=PivotType.HIGH,
        ),
        snap,
    )
    assert s1.session is not None
    s2 = apply_edit(
        s1.session,
        _cmd(
            command_id="c-add-l2",
            revision=2,
            series_id=series,
            operation=EditOperation.ADD,
            day=snap.bars[2].date,
            pivot_type=PivotType.LOW,
        ),
        snap,
    )
    assert s2.session is not None
    assert s2.session.effective_pivots[1].source is PivotSource.MANUAL
    l2 = s2.session.effective_pivots[1]
    s3 = apply_edit(
        s2.session,
        _cmd(
            command_id="c-rm-l2",
            revision=3,
            series_id=series,
            operation=EditOperation.REMOVE,
            pivot_id=l2.pivot_id,
        ),
        snap,
    )
    assert s3.status is EditResultStatus.SUCCESS
    assert s3.session is not None
    assert _seq(s3.session.effective_pivots) == [
        (1, PivotType.HIGH, 120.0, PivotSource.AUTO, PivotStatus.CONFIRMED),
        (3, PivotType.LOW, 90.0, PivotSource.AUTO_FILL, PivotStatus.MANUAL),
        (5, PivotType.HIGH, 130.0, PivotSource.MANUAL, PivotStatus.MANUAL),
    ]


def test_multi_gap_atomic_failure() -> None:
    """Left gap ok conceptually but right canonical tombstoned → whole REJECT."""
    snap = _snapshot_from_hl(
        highs=[100.0, 120.0, 110.0, 115.0, 125.0, 118.0, 130.0],
        lows=[95.0, 115.0, 90.0, 100.0, 110.0, 85.0, 120.0],
    )
    series = _series()
    h1 = _pivot(snap, series, 1, PivotType.HIGH, 120.0)
    tomb = make_tombstone_key(series, snap.bars[5].date, PivotType.LOW)
    # H1-H6 canonical min is bar5=85 → tombstoned → ADD H6 from H1 alone fails.
    session2 = _session(snap, (h1,), effective=(h1,), tombstones=(tomb,))
    bad = apply_edit(
        session2,
        _cmd(
            command_id="mg-add",
            revision=1,
            series_id=series,
            operation=EditOperation.ADD,
            day=snap.bars[6].date,
            pivot_type=PivotType.HIGH,
        ),
        snap,
    )
    assert bad.status is EditResultStatus.CONFLICT
    assert bad.code == "TOMBSTONE_BLOCKS_FILL"
    assert session2.revision == 1
    assert session2.edit_events == ()
    assert bad.message
    assert "not applied" in bad.message.lower() or "unchanged" in bad.message.lower()
    assert "secondary" in bad.message.lower() or "tombstone" in bad.message.lower()


def test_or_n1_derive_base_only_vs_reconcile_conflict() -> None:
    """OR-T06B-N1: derive_effective_pivots stays base-only; conflict via reconcile."""
    snap, series, _session0, h1 = _base_hl()
    # Same-type gap without fill: base is (H1, H5 MANUAL) after a synthetic ADD event
    add_h5 = _cmd(
        command_id="or-n1-add",
        revision=1,
        series_id=series,
        operation=EditOperation.ADD,
        day=snap.bars[5].date,
        pivot_type=PivotType.HIGH,
    )
    base = derive_effective_pivots(
        (h1,),
        (add_h5,),
        (),
        snap,
        series_id=series,
        threshold=THRESHOLD,
        algorithm_version=ALGORITHM,
    )
    assert _seq(base) == [
        (1, PivotType.HIGH, 120.0, PivotSource.AUTO, PivotStatus.CONFIRMED),
        (5, PivotType.HIGH, 130.0, PivotSource.MANUAL, PivotStatus.MANUAL),
    ]
    # Legal empty base
    empty = derive_effective_pivots(
        (),
        (),
        (),
        snap,
        series_id=series,
        threshold=THRESHOLD,
        algorithm_version=ALGORITHM,
    )
    assert empty == ()

    tomb = make_tombstone_key(series, snap.bars[3].date, PivotType.LOW)
    filled, conflict, _blocked = reconcile_effective_pivots(
        (h1,),
        (add_h5,),
        (tomb,),
        snap,
        series_id=series,
        threshold=THRESHOLD,
        algorithm_version=ALGORITHM,
    )
    assert conflict == "TOMBSTONE_BLOCKS_FILL"
    assert filled == ()
    # Must not confuse conflict empty with legal empty base from derive
    assert empty == ()
    assert conflict is not None


def test_feedback_derived_remove_and_promotion_summary() -> None:
    snap, series, session, _h1 = _base_hl()
    filled = apply_edit(
        session,
        _cmd(
            command_id="fb-add",
            revision=1,
            series_id=series,
            operation=EditOperation.ADD,
            day=snap.bars[5].date,
            pivot_type=PivotType.HIGH,
        ),
        snap,
    )
    assert filled.status is EditResultStatus.SUCCESS
    assert filled.session is not None
    assert "total_auto_fill_count=1" in filled.message
    fill = filled.session.effective_pivots[1]
    before = (
        filled.session.revision,
        filled.session.edit_events,
        filled.session.tombstones,
        filled.session.effective_pivots,
    )
    bad = apply_edit(
        filled.session,
        _cmd(
            command_id="fb-rm-fill",
            revision=2,
            series_id=series,
            operation=EditOperation.REMOVE,
            pivot_id=fill.pivot_id,
        ),
        snap,
    )
    assert bad.status is EditResultStatus.CONFLICT
    assert bad.code == "PIVOT_LOCKED"
    assert bad.message
    assert "鎖定" in bad.message or "Locked" in bad.message
    assert (
        filled.session.revision,
        filled.session.edit_events,
        filled.session.tombstones,
        filled.session.effective_pivots,
    ) == before

    promoted = apply_edit(
        filled.session,
        _cmd(
            command_id="fb-promote",
            revision=2,
            series_id=series,
            operation=EditOperation.ADD,
            day=fill.date,
            pivot_type=PivotType.LOW,
        ),
        snap,
    )
    assert promoted.status is EditResultStatus.SUCCESS
    assert promoted.session is not None
    assert promoted.session.effective_pivots[1].pivot_id == fill.pivot_id
    assert promoted.session.effective_pivots[1].source is PivotSource.MANUAL
    # Same pivot_id retained → membership delta may be zero
    assert "added=0" in promoted.message
    assert "removed=0" in promoted.message
    assert "total_auto_fill_count=0" in promoted.message
    assert "promoted" in promoted.message.lower() or "MANUAL" in promoted.message

    noop = apply_edit(
        promoted.session,
        _cmd(
            command_id="fb-noop",
            revision=3,
            series_id=series,
            operation=EditOperation.ADD,
            day=fill.date,
            pivot_type=PivotType.LOW,
        ),
        snap,
    )
    assert noop.status is EditResultStatus.NO_OP
    assert noop.code == "ALREADY_MANUAL"
    assert noop.message
    assert noop.session is None


def test_feedback_error_stale_revision() -> None:
    snap, series, session, _h1 = _base_hl()
    bad = apply_edit(
        session,
        _cmd(
            command_id="fb-stale",
            revision=99,
            series_id=series,
            operation=EditOperation.ADD,
            day=snap.bars[5].date,
            pivot_type=PivotType.HIGH,
        ),
        snap,
    )
    assert bad.status is EditResultStatus.ERROR
    assert bad.code == "STALE_REVISION"
    assert bad.message
    assert "not applied" in bad.message.lower() or "unchanged" in bad.message.lower()
    assert session.revision == 1
    assert session.edit_events == ()
