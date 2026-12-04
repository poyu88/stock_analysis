"""T06-B Lock/Historical Intent/Fill Permission Golden Cases (Authorized Evolution).

Synthetic only. Expectations hand-derived. Does not claim V05b PASS.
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
from app.editing import apply_edit, make_tombstone_key, pivot_is_locked

ALGORITHM = "zigzag-v1"
THRESHOLD = Decimal("0.05")


def _bar(day: date, bar_idx: int, *, high: float, low: float) -> Bar:
    mid = (high + low) / 2.0
    return Bar(
        date=day,
        bar_idx=bar_idx,
        open=mid,
        high=high,
        low=low,
        close=mid,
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


def _snapshot(highs: list[float], lows: list[float]) -> MarketSnapshot:
    days = _trading_days(date(2024, 1, 2), len(highs))
    bars = tuple(_bar(days[i], i, high=highs[i], low=lows[i]) for i in range(len(highs)))
    return MarketSnapshot(
        snapshot_id="synthetic-lock-fill-001",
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
        source=PivotSource.AUTO,
        status=PivotStatus.CONFIRMED,
        confirmed_at_date=date(2024, 1, 10),
        window=None,
        threshold=THRESHOLD,
        algorithm_version=ALGORITHM,
    )


def _session(snap: MarketSnapshot, auto: tuple[Pivot, ...], *, revision: int = 1) -> Session:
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
        edit_events=(),
        tombstones=(),
        effective_pivots=auto,
        history=(),
        revision=revision,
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
    allow_fill_keys: tuple[str, ...] = (),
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
        allow_fill_keys=allow_fill_keys,
    )


def _owner_ohlc() -> tuple[MarketSnapshot, str, Session]:
    # D1..D6 matching Owner Case1-5 OHLC shape
    highs = [120.0, 110.0, 118.0, 98.0, 120.0, 130.0]
    lows = [115.0, 105.0, 108.0, 90.0, 110.0, 122.0]
    snap = _snapshot(highs, lows)
    series = _series()
    h1 = _pivot(snap, series, 0, PivotType.HIGH, 120.0)
    return snap, series, _session(snap, (h1,))


def test_lock_defaults_and_manual_unlocked() -> None:
    snap, series, session = _owner_ohlc()
    assert pivot_is_locked(session, session.effective_pivots[0], series_id=series) is True
    added = apply_edit(
        session,
        _cmd(
            command_id="add-h5",
            revision=1,
            series_id=series,
            operation=EditOperation.ADD,
            day=snap.bars[5].date,
            pivot_type=PivotType.HIGH,
        ),
        snap,
    )
    assert added.status is EditResultStatus.SUCCESS
    assert added.session is not None
    fill = added.session.effective_pivots[1]
    manual = added.session.effective_pivots[2]
    assert fill.source is PivotSource.AUTO_FILL
    assert pivot_is_locked(added.session, fill, series_id=series) is True
    assert manual.source is PivotSource.MANUAL
    assert pivot_is_locked(added.session, manual, series_id=series) is False


def test_locked_remove_rejects_auto_fill_without_unlock() -> None:
    snap, series, session = _owner_ohlc()
    added = apply_edit(
        session,
        _cmd(
            command_id="add-h5b",
            revision=1,
            series_id=series,
            operation=EditOperation.ADD,
            day=snap.bars[5].date,
            pivot_type=PivotType.HIGH,
        ),
        snap,
    )
    assert added.session is not None
    fill = added.session.effective_pivots[1]
    bad = apply_edit(
        added.session,
        _cmd(
            command_id="rm-fill-locked",
            revision=2,
            series_id=series,
            operation=EditOperation.REMOVE,
            pivot_id=fill.pivot_id,
        ),
        snap,
    )
    assert bad.status is EditResultStatus.CONFLICT
    assert bad.code == "PIVOT_LOCKED"
    assert bad.session is None


def test_unlock_lock_preserves_source_and_id() -> None:
    snap, series, session = _owner_ohlc()
    added = apply_edit(
        session,
        _cmd(
            command_id="add-h5c",
            revision=1,
            series_id=series,
            operation=EditOperation.ADD,
            day=snap.bars[5].date,
            pivot_type=PivotType.HIGH,
        ),
        snap,
    )
    assert added.session is not None
    fill = added.session.effective_pivots[1]
    unlocked = apply_edit(
        added.session,
        _cmd(
            command_id="unlock-fill",
            revision=2,
            series_id=series,
            operation=EditOperation.UNLOCK,
            pivot_id=fill.pivot_id,
        ),
        snap,
    )
    assert unlocked.status is EditResultStatus.SUCCESS
    assert unlocked.session is not None
    fill2 = unlocked.session.effective_pivots[1]
    assert fill2.pivot_id == fill.pivot_id
    assert fill2.source is PivotSource.AUTO_FILL
    assert pivot_is_locked(unlocked.session, fill2, series_id=series) is False

    # Same-key REMOVE after unlock → still needs same pivot fill → REMOVE_REQUIRES_SAME_PIVOT
    bad = apply_edit(
        unlocked.session,
        _cmd(
            command_id="rm-fill-same",
            revision=3,
            series_id=series,
            operation=EditOperation.REMOVE,
            pivot_id=fill2.pivot_id,
        ),
        snap,
    )
    assert bad.status is EditResultStatus.CONFLICT
    assert bad.code == "REMOVE_REQUIRES_SAME_PIVOT"
    assert bad.session is None
    assert pivot_is_locked(unlocked.session, fill2, series_id=series) is False


def test_remove_h5_fill_vanishes_and_regenerated_fill_defaults_locked() -> None:
    snap, series, session = _owner_ohlc()
    added = apply_edit(
        session,
        _cmd(
            command_id="add-h5d",
            revision=1,
            series_id=series,
            operation=EditOperation.ADD,
            day=snap.bars[5].date,
            pivot_type=PivotType.HIGH,
        ),
        snap,
    )
    assert added.session is not None
    fill = added.session.effective_pivots[1]
    unlocked = apply_edit(
        added.session,
        _cmd(
            command_id="unlock-fill-2",
            revision=2,
            series_id=series,
            operation=EditOperation.UNLOCK,
            pivot_id=fill.pivot_id,
        ),
        snap,
    )
    assert unlocked.session is not None
    # REMOVE H5 (manual unlocked by default)
    h5 = unlocked.session.effective_pivots[2]
    removed = apply_edit(
        unlocked.session,
        _cmd(
            command_id="rm-h5",
            revision=3,
            series_id=series,
            operation=EditOperation.REMOVE,
            pivot_id=h5.pivot_id,
        ),
        snap,
    )
    assert removed.status is EditResultStatus.SUCCESS
    assert removed.session is not None
    assert len(removed.session.effective_pivots) == 1
    assert fill.pivot_id not in {p.pivot_id for p in removed.session.effective_pivots}
    # Re-ADD H5 → new fill default LOCKED (prior unlock not inherited)
    again = apply_edit(
        removed.session,
        _cmd(
            command_id="re-add-h5",
            revision=4,
            series_id=series,
            operation=EditOperation.ADD,
            day=snap.bars[5].date,
            pivot_type=PivotType.HIGH,
        ),
        snap,
    )
    assert again.session is not None
    new_fill = again.session.effective_pivots[1]
    assert new_fill.source is PivotSource.AUTO_FILL
    assert pivot_is_locked(again.session, new_fill, series_id=series) is True


def test_promotion_defaults_unlocked_and_noop_preserves_lock() -> None:
    snap, series, session = _owner_ohlc()
    added = apply_edit(
        session,
        _cmd(
            command_id="add-h5e",
            revision=1,
            series_id=series,
            operation=EditOperation.ADD,
            day=snap.bars[5].date,
            pivot_type=PivotType.HIGH,
        ),
        snap,
    )
    assert added.session is not None
    fill = added.session.effective_pivots[1]
    promoted = apply_edit(
        added.session,
        _cmd(
            command_id="promote-l3",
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
    manual = next(p for p in promoted.session.effective_pivots if p.date == fill.date)
    assert manual.source is PivotSource.MANUAL
    assert pivot_is_locked(promoted.session, manual, series_id=series) is False

    locked = apply_edit(
        promoted.session,
        _cmd(
            command_id="lock-manual",
            revision=3,
            series_id=series,
            operation=EditOperation.LOCK,
            pivot_id=manual.pivot_id,
        ),
        snap,
    )
    assert locked.session is not None
    noop = apply_edit(
        locked.session,
        _cmd(
            command_id="noop-manual",
            revision=4,
            series_id=series,
            operation=EditOperation.ADD,
            day=manual.date,
            pivot_type=PivotType.LOW,
        ),
        snap,
    )
    assert noop.status is EditResultStatus.NO_OP
    assert pivot_is_locked(locked.session, manual, series_id=series) is True


def test_scheme_a_case2_fill_disappears() -> None:
    snap, series, session = _owner_ohlc()
    s1 = apply_edit(
        session,
        _cmd(
            command_id="c2-add-h5",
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
            command_id="c2-add-l2",
            revision=2,
            series_id=series,
            operation=EditOperation.ADD,
            day=snap.bars[1].date,
            pivot_type=PivotType.LOW,
        ),
        snap,
    )
    assert s2.status is EditResultStatus.SUCCESS
    assert s2.session is not None
    assert [p.source for p in s2.session.effective_pivots] == [
        PivotSource.AUTO,
        PivotSource.MANUAL,
        PivotSource.MANUAL,
    ]
    assert s2.session.effective_pivots[1].price == 105.0


def test_fill_permission_atomic_add_and_no_base_restore() -> None:
    """Historical Intent B: ADD+allow_fill_keys atomic; Base tombstone retained."""
    snap2 = _snapshot(
        [100.0, 120.0, 110.0, 95.0, 125.0, 130.0],
        [98.0, 115.0, 105.0, 90.0, 118.0, 122.0],
    )
    series2 = _series()
    h_auto = _pivot(snap2, series2, 1, PivotType.HIGH, 120.0)
    block_key = make_tombstone_key(series2, snap2.bars[3].date, PivotType.LOW)
    base_sess = Session(
        session_id="test-session",
        active_query=MarketQuery(ticker=snap2.ticker, period="1y"),
        snapshot_id=snap2.snapshot_id,
        config=AnalysisConfig(
            method=AnalysisMethod.ZIGZAG,
            window=None,
            threshold=THRESHOLD,
            override_ranges=(),
            algorithm_version=ALGORITHM,
        ),
        auto_pivots=(h_auto,),
        edit_events=(),
        tombstones=(block_key,),
        effective_pivots=(h_auto,),
        history=(),
        revision=1,
    )
    denied = apply_edit(
        base_sess,
        _cmd(
            command_id="fp-deny",
            revision=1,
            series_id=series2,
            operation=EditOperation.ADD,
            day=snap2.bars[5].date,
            pivot_type=PivotType.HIGH,
        ),
        snap2,
    )
    assert denied.status is EditResultStatus.CONFLICT
    assert denied.code == "TOMBSTONE_BLOCKS_FILL"
    assert denied.session is None
    assert "90" in denied.message  # blocked price in diagnostic

    allowed = apply_edit(
        base_sess,
        _cmd(
            command_id="fp-allow",
            revision=1,
            series_id=series2,
            operation=EditOperation.ADD,
            day=snap2.bars[5].date,
            pivot_type=PivotType.HIGH,
            allow_fill_keys=(block_key,),
        ),
        snap2,
    )
    assert allowed.status is EditResultStatus.SUCCESS
    assert allowed.session is not None
    assert block_key in allowed.session.tombstones
    assert block_key in allowed.session.fill_eligibility
    fill = next(p for p in allowed.session.effective_pivots if p.source is PivotSource.AUTO_FILL)
    assert fill.bar_idx == 3
    assert fill.source is PivotSource.AUTO_FILL
    assert all(
        not (p.bar_idx == 3 and p.source is PivotSource.AUTO)
        for p in allowed.session.effective_pivots
    )


def test_stale_revision_rejects_old_fill_permission() -> None:
    snap2 = _snapshot(
        [100.0, 120.0, 110.0, 95.0, 125.0, 130.0], [98.0, 115.0, 105.0, 90.0, 118.0, 122.0]
    )
    series2 = _series()
    h_auto = _pivot(snap2, series2, 1, PivotType.HIGH, 120.0)
    block_key = make_tombstone_key(series2, snap2.bars[3].date, PivotType.LOW)
    base_sess = Session(
        session_id="test-session",
        active_query=MarketQuery(ticker=snap2.ticker, period="1y"),
        snapshot_id=snap2.snapshot_id,
        config=AnalysisConfig(
            method=AnalysisMethod.ZIGZAG,
            window=None,
            threshold=THRESHOLD,
            override_ranges=(),
            algorithm_version=ALGORITHM,
        ),
        auto_pivots=(h_auto,),
        edit_events=(),
        tombstones=(block_key,),
        effective_pivots=(h_auto,),
        history=(),
        revision=2,
    )
    stale = apply_edit(
        base_sess,
        _cmd(
            command_id="stale-allow",
            revision=1,
            series_id=series2,
            operation=EditOperation.ADD,
            day=snap2.bars[5].date,
            pivot_type=PivotType.HIGH,
            allow_fill_keys=(block_key,),
        ),
        snap2,
    )
    assert stale.status is EditResultStatus.ERROR
    assert stale.code == "STALE_REVISION"
