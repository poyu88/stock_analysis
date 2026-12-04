"""T06-B R5 Demotion and Adjacent Manual Pair REMOVE Golden Cases.

Synthetic Auto PivotSet (not detect_zigzag E2E). Hand-derived expectations.
Does not claim V05b PASS.
"""

from __future__ import annotations

from datetime import UTC, date, datetime, timedelta
from decimal import Decimal

import pytest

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
from app.editing import apply_edit, make_tombstone_key, pivot_is_locked, preview_remove_alternatives

ALGORITHM = "zigzag-v1"
THRESHOLD = Decimal("0.05")


def _d(n: int) -> date:
    return date(2024, 1, 1) + timedelta(days=n - 1)


def _snapshot() -> MarketSnapshot:
    # Golden OHLC from Owner R5 prompt (D1..D7).
    rows = [
        (85.0, 90.0, 80.0, 85.0),
        (92.0, 100.0, 90.0, 98.0),
        (110.0, 120.0, 108.0, 115.0),
        (112.0, 118.0, 105.0, 108.0),
        (101.0, 108.0, 100.0, 103.0),
        (110.0, 122.0, 107.0, 120.0),
        (128.0, 140.0, 125.0, 138.0),
    ]
    bars = tuple(
        Bar(
            date=_d(i + 1),
            bar_idx=i,
            open=o,
            high=h,
            low=low,
            close=c,
            volume=1000,
        )
        for i, (o, h, low, c) in enumerate(rows)
    )
    return MarketSnapshot(
        snapshot_id="synthetic-r5-deadlock",
        ticker="SYN",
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
    return zigzag_series_id("SYN", THRESHOLD, ALGORITHM)


def _pivot(
    snap: MarketSnapshot,
    series: str,
    bar_idx: int,
    ptype: PivotType,
    price: float,
    *,
    source: PivotSource = PivotSource.AUTO,
    status: PivotStatus = PivotStatus.CONFIRMED,
) -> Pivot:
    bar = snap.bars[bar_idx]
    return Pivot(
        pivot_id=f"{snap.snapshot_id}|{series}|{bar_idx}|{ptype.value}",
        ticker=snap.ticker,
        snapshot_id=snap.snapshot_id,
        series_id=series,
        date=bar.date,
        bar_idx=bar_idx,
        type=ptype,
        price=price,
        source=source,
        status=status,
        confirmed_at_date=None if status is PivotStatus.MANUAL else bar.date,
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
    unlocked_keys: tuple[str, ...] = (),
    fill_eligibility: tuple[str, ...] = (),
) -> Session:
    eff = auto if effective is None else effective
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
        fill_eligibility=fill_eligibility,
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
    pair_pivot_id: str | None = None,
) -> EditCommand:
    return EditCommand(
        command_id=command_id,
        expected_revision=revision,
        series_id=series_id,
        operation=operation,
        date=day,
        pivot_id=pivot_id,
        type=pivot_type,
        timestamp=datetime.now(tz=UTC),
        allow_fill_keys=allow_fill_keys,
        pair_pivot_id=pair_pivot_id,
    )


def _seq(pivots: tuple[Pivot, ...]) -> list[tuple[int, PivotType, PivotSource]]:
    return [(p.bar_idx, p.type, p.source) for p in pivots]


def _deadlock_manual_pair() -> tuple[MarketSnapshot, str, Session, Pivot, Pivot]:
    """L1 AUTO, H4 AUTO; ADD L3; Promote H2 -> two adjacent MANUAL."""
    snap = _snapshot()
    series = _series()
    l1 = _pivot(snap, series, 0, PivotType.LOW, 80.0)
    h4 = _pivot(snap, series, 6, PivotType.HIGH, 140.0)
    session = _session(snap, (l1, h4))
    r1 = apply_edit(
        session,
        _cmd(
            command_id="add-l3",
            revision=1,
            series_id=series,
            operation=EditOperation.ADD,
            day=snap.bars[4].date,
            pivot_type=PivotType.LOW,
        ),
        snap,
    )
    assert r1.status is EditResultStatus.SUCCESS
    assert r1.session is not None
    assert _seq(r1.session.effective_pivots) == [
        (0, PivotType.LOW, PivotSource.AUTO),
        (2, PivotType.HIGH, PivotSource.AUTO_FILL),
        (4, PivotType.LOW, PivotSource.MANUAL),
        (6, PivotType.HIGH, PivotSource.AUTO),
    ]
    h2 = next(p for p in r1.session.effective_pivots if p.bar_idx == 2)
    r2 = apply_edit(
        r1.session,
        _cmd(
            command_id="promo-h2",
            revision=2,
            series_id=series,
            operation=EditOperation.ADD,
            day=h2.date,
            pivot_type=PivotType.HIGH,
        ),
        snap,
    )
    assert r2.status is EditResultStatus.SUCCESS
    assert r2.session is not None
    assert _seq(r2.session.effective_pivots) == [
        (0, PivotType.LOW, PivotSource.AUTO),
        (2, PivotType.HIGH, PivotSource.MANUAL),
        (4, PivotType.LOW, PivotSource.MANUAL),
        (6, PivotType.HIGH, PivotSource.AUTO),
    ]
    h2m = next(p for p in r2.session.effective_pivots if p.bar_idx == 2)
    l3m = next(p for p in r2.session.effective_pivots if p.bar_idx == 4)
    assert not pivot_is_locked(r2.session, h2m, series_id=series)
    assert not pivot_is_locked(r2.session, l3m, series_id=series)
    return snap, series, r2.session, h2m, l3m


def test_case_a_remove_h2_requires_same_pivot() -> None:
    snap, series, session, h2, _l3 = _deadlock_manual_pair()
    failed = apply_edit(
        session,
        _cmd(
            command_id="rm-h2",
            revision=session.revision,
            series_id=series,
            operation=EditOperation.REMOVE,
            pivot_id=h2.pivot_id,
        ),
        snap,
    )
    assert failed.status is EditResultStatus.CONFLICT
    assert failed.code == "REMOVE_REQUIRES_SAME_PIVOT"
    assert failed.session is None


def test_case_b_remove_l3_requires_same_pivot() -> None:
    snap, series, session, _h2, l3 = _deadlock_manual_pair()
    failed = apply_edit(
        session,
        _cmd(
            command_id="rm-l3",
            revision=session.revision,
            series_id=series,
            operation=EditOperation.REMOVE,
            pivot_id=l3.pivot_id,
        ),
        snap,
    )
    assert failed.status is EditResultStatus.CONFLICT
    assert failed.code == "REMOVE_REQUIRES_SAME_PIVOT"


def test_case_c_demote_h2_then_remove_l3() -> None:
    snap, series, session, h2, l3 = _deadlock_manual_pair()
    demoted = apply_edit(
        session,
        _cmd(
            command_id="demote-h2",
            revision=session.revision,
            series_id=series,
            operation=EditOperation.DEMOTE,
            pivot_id=h2.pivot_id,
            day=h2.date,
            pivot_type=h2.type,
        ),
        snap,
    )
    assert demoted.status is EditResultStatus.SUCCESS
    assert demoted.session is not None
    assert _seq(demoted.session.effective_pivots) == [
        (0, PivotType.LOW, PivotSource.AUTO),
        (2, PivotType.HIGH, PivotSource.AUTO_FILL),
        (4, PivotType.LOW, PivotSource.MANUAL),
        (6, PivotType.HIGH, PivotSource.AUTO),
    ]
    h2_fill = next(p for p in demoted.session.effective_pivots if p.bar_idx == 2)
    assert pivot_is_locked(demoted.session, h2_fill, series_id=series)

    removed = apply_edit(
        demoted.session,
        _cmd(
            command_id="rm-l3-after-demote",
            revision=demoted.session.revision,
            series_id=series,
            operation=EditOperation.REMOVE,
            pivot_id=l3.pivot_id,
        ),
        snap,
    )
    assert removed.status is EditResultStatus.SUCCESS
    assert removed.session is not None
    assert _seq(removed.session.effective_pivots) == [
        (0, PivotType.LOW, PivotSource.AUTO),
        (6, PivotType.HIGH, PivotSource.AUTO),
    ]


def test_case_d_pair_remove_h2_l3() -> None:
    snap, series, session, h2, l3 = _deadlock_manual_pair()
    result = apply_edit(
        session,
        _cmd(
            command_id="pair-rm",
            revision=session.revision,
            series_id=series,
            operation=EditOperation.REMOVE,
            pivot_id=h2.pivot_id,
            pair_pivot_id=l3.pivot_id,
        ),
        snap,
    )
    assert result.status is EditResultStatus.SUCCESS
    assert result.session is not None
    assert result.session.revision == session.revision + 1
    assert _seq(result.session.effective_pivots) == [
        (0, PivotType.LOW, PivotSource.AUTO),
        (6, PivotType.HIGH, PivotSource.AUTO),
    ]
    assert len(result.session.edit_events) == len(session.edit_events) + 1


def test_direct_add_manual_rejects_demote() -> None:
    snap = _snapshot()
    series = _series()
    l1 = _pivot(snap, series, 0, PivotType.LOW, 80.0)
    h4 = _pivot(snap, series, 6, PivotType.HIGH, 140.0)
    session = _session(snap, (l1, h4))
    added = apply_edit(
        session,
        _cmd(
            command_id="direct-l3",
            revision=1,
            series_id=series,
            operation=EditOperation.ADD,
            day=snap.bars[4].date,
            pivot_type=PivotType.LOW,
        ),
        snap,
    )
    assert added.status is EditResultStatus.SUCCESS
    assert added.session is not None
    l3 = next(p for p in added.session.effective_pivots if p.bar_idx == 4)
    failed = apply_edit(
        added.session,
        _cmd(
            command_id="demote-direct",
            revision=added.session.revision,
            series_id=series,
            operation=EditOperation.DEMOTE,
            pivot_id=l3.pivot_id,
            day=l3.date,
            pivot_type=l3.type,
        ),
        snap,
    )
    assert failed.status is EditResultStatus.CONFLICT
    assert failed.code == "NOT_PROMOTION_TARGET"


def test_pair_remove_rejects_non_adjacent_and_autofill() -> None:
    snap, series, session, h2, l3 = _deadlock_manual_pair()
    # Insert another manual beyond to create non-adjacent attempt via wrong ids:
    # Use AUTO neighbor: pair H2 with H4 (AUTO) must fail.
    h4 = next(p for p in session.effective_pivots if p.bar_idx == 6)
    bad = apply_edit(
        session,
        _cmd(
            command_id="pair-bad-auto",
            revision=session.revision,
            series_id=series,
            operation=EditOperation.REMOVE,
            pivot_id=h2.pivot_id,
            pair_pivot_id=h4.pivot_id,
        ),
        snap,
    )
    assert bad.status is EditResultStatus.CONFLICT
    assert bad.code in {"PAIR_REMOVE_INVALID", "PAIR_NOT_MANUAL"}

    # After demote, H2 is AUTO_FILL — pair with L3 must fail Source check.
    demoted = apply_edit(
        session,
        _cmd(
            command_id="demote-for-src",
            revision=session.revision,
            series_id=series,
            operation=EditOperation.DEMOTE,
            pivot_id=h2.pivot_id,
            day=h2.date,
            pivot_type=h2.type,
        ),
        snap,
    )
    assert demoted.status is EditResultStatus.SUCCESS
    assert demoted.session is not None
    h2f = next(p for p in demoted.session.effective_pivots if p.bar_idx == 2)
    assert h2f.source is PivotSource.AUTO_FILL
    bad2 = apply_edit(
        demoted.session,
        _cmd(
            command_id="pair-fill",
            revision=demoted.session.revision,
            series_id=series,
            operation=EditOperation.REMOVE,
            pivot_id=h2f.pivot_id,
            pair_pivot_id=l3.pivot_id,
        ),
        snap,
    )
    assert bad2.status is EditResultStatus.CONFLICT
    assert bad2.code in {"PAIR_REMOVE_INVALID", "PAIR_NOT_MANUAL"}


def test_pair_remove_rejects_locked_member() -> None:
    snap, series, session, h2, l3 = _deadlock_manual_pair()
    locked = apply_edit(
        session,
        _cmd(
            command_id="lock-h2",
            revision=session.revision,
            series_id=series,
            operation=EditOperation.LOCK,
            pivot_id=h2.pivot_id,
        ),
        snap,
    )
    assert locked.status is EditResultStatus.SUCCESS
    assert locked.session is not None
    failed = apply_edit(
        locked.session,
        _cmd(
            command_id="pair-locked",
            revision=locked.session.revision,
            series_id=series,
            operation=EditOperation.REMOVE,
            pivot_id=h2.pivot_id,
            pair_pivot_id=l3.pivot_id,
        ),
        snap,
    )
    assert failed.status is EditResultStatus.CONFLICT
    assert failed.code == "PIVOT_LOCKED"


def test_preview_alternatives_for_deadlock() -> None:
    snap, _series_id, session, h2, l3 = _deadlock_manual_pair()
    alts = preview_remove_alternatives(session, snap, h2.pivot_id)
    kinds = {item.kind for item in alts}
    assert "DEMOTE" in kinds
    assert "PAIR_RIGHT" in kinds or "PAIR_LEFT" in kinds
    pair = next(item for item in alts if item.kind.startswith("PAIR_"))
    assert set(pair.pivot_ids) == {h2.pivot_id, l3.pivot_id}


def test_allow_fill_keys_rejects_unrelated() -> None:
    snap = _snapshot()
    series = _series()
    l1 = _pivot(snap, series, 0, PivotType.LOW, 80.0)
    h4 = _pivot(snap, series, 6, PivotType.HIGH, 140.0)
    # Tombstone the future fill H2, then ADD L3 requiring that fill.
    h2_key = make_tombstone_key(series, snap.bars[2].date, PivotType.HIGH)
    junk_key = make_tombstone_key(series, snap.bars[5].date, PivotType.LOW)
    session = _session(snap, (l1, h4), tombstones=(h2_key,))
    blocked = apply_edit(
        session,
        _cmd(
            command_id="add-need-fill",
            revision=1,
            series_id=series,
            operation=EditOperation.ADD,
            day=snap.bars[4].date,
            pivot_type=PivotType.LOW,
        ),
        snap,
    )
    assert blocked.status is EditResultStatus.CONFLICT
    assert blocked.code == "TOMBSTONE_BLOCKS_FILL"

    bad = apply_edit(
        session,
        _cmd(
            command_id="add-bad-perm",
            revision=1,
            series_id=series,
            operation=EditOperation.ADD,
            day=snap.bars[4].date,
            pivot_type=PivotType.LOW,
            allow_fill_keys=(h2_key, junk_key),
        ),
        snap,
    )
    assert bad.status is EditResultStatus.CONFLICT
    assert bad.code == "INVALID_ALLOW_FILL_KEYS"

    ok = apply_edit(
        session,
        _cmd(
            command_id="add-ok-perm",
            revision=1,
            series_id=series,
            operation=EditOperation.ADD,
            day=snap.bars[4].date,
            pivot_type=PivotType.LOW,
            allow_fill_keys=(h2_key,),
        ),
        snap,
    )
    assert ok.status is EditResultStatus.SUCCESS


def test_demote_and_pair_event_replay() -> None:
    snap, series, session, h2, l3 = _deadlock_manual_pair()
    result = apply_edit(
        session,
        _cmd(
            command_id="pair-replay",
            revision=session.revision,
            series_id=series,
            operation=EditOperation.REMOVE,
            pivot_id=h2.pivot_id,
            pair_pivot_id=l3.pivot_id,
        ),
        snap,
    )
    assert result.status is EditResultStatus.SUCCESS
    assert result.session is not None

    # Replay from initial auto-only session through all events.
    base = _session(snap, session.auto_pivots)
    replay = base
    for event in result.session.edit_events:
        out = apply_edit(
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
                allow_fill_keys=event.allow_fill_keys,
                pair_pivot_id=event.pair_pivot_id,
            ),
            snap,
        )
        assert out.status is EditResultStatus.SUCCESS
        assert out.session is not None
        replay = out.session
    assert _seq(replay.effective_pivots) == _seq(result.session.effective_pivots)
    assert replay.revision == result.session.revision


def test_r5_04_locked_manual_rejects_demote_and_preview() -> None:
    snap, series, session, h2, _l3 = _deadlock_manual_pair()
    locked = apply_edit(
        session,
        _cmd(
            command_id="lock-h2-demote",
            revision=session.revision,
            series_id=series,
            operation=EditOperation.LOCK,
            pivot_id=h2.pivot_id,
        ),
        snap,
    )
    assert locked.status is EditResultStatus.SUCCESS
    assert locked.session is not None
    before = locked.session
    failed = apply_edit(
        before,
        _cmd(
            command_id="demote-locked",
            revision=before.revision,
            series_id=series,
            operation=EditOperation.DEMOTE,
            pivot_id=h2.pivot_id,
            day=h2.date,
            pivot_type=h2.type,
        ),
        snap,
    )
    assert failed.status is EditResultStatus.CONFLICT
    assert failed.code == "PIVOT_LOCKED"
    assert before.revision == locked.session.revision
    assert before.edit_events == locked.session.edit_events
    alts = preview_remove_alternatives(before, snap, h2.pivot_id)
    assert all(item.kind != "DEMOTE" for item in alts)


def test_r5_04_auto_promotion_demote_restores_auto() -> None:
    snap = _snapshot()
    series = _series()
    l1 = _pivot(snap, series, 0, PivotType.LOW, 80.0)
    h2 = _pivot(snap, series, 2, PivotType.HIGH, 120.0)
    l3 = _pivot(snap, series, 4, PivotType.LOW, 100.0)
    h4 = _pivot(snap, series, 6, PivotType.HIGH, 140.0)
    # Synthetic Auto PivotSet already includes H2 as AUTO (not fill).
    session = _session(snap, (l1, h2, l3, h4))
    promo = apply_edit(
        session,
        _cmd(
            command_id="promo-auto-h2",
            revision=1,
            series_id=series,
            operation=EditOperation.ADD,
            day=h2.date,
            pivot_type=PivotType.HIGH,
        ),
        snap,
    )
    assert promo.status is EditResultStatus.SUCCESS
    assert promo.session is not None
    h2m = next(p for p in promo.session.effective_pivots if p.bar_idx == 2)
    assert h2m.source is PivotSource.MANUAL
    demoted = apply_edit(
        promo.session,
        _cmd(
            command_id="demote-auto-h2",
            revision=promo.session.revision,
            series_id=series,
            operation=EditOperation.DEMOTE,
            pivot_id=h2m.pivot_id,
            day=h2m.date,
            pivot_type=h2m.type,
        ),
        snap,
    )
    assert demoted.status is EditResultStatus.SUCCESS
    assert demoted.session is not None
    restored = next(p for p in demoted.session.effective_pivots if p.bar_idx == 2)
    assert restored.source is PivotSource.AUTO


def test_r5_04_successful_single_remove_has_no_preview_alts() -> None:
    snap = _snapshot()
    series = _series()
    l1 = _pivot(snap, series, 0, PivotType.LOW, 80.0)
    h4 = _pivot(snap, series, 6, PivotType.HIGH, 140.0)
    session = _session(snap, (l1, h4))
    # Unlock end AUTO then remove — should succeed; preview on remaining end empty of pair/demote.
    unlocked = apply_edit(
        session,
        _cmd(
            command_id="unlock-h4",
            revision=1,
            series_id=series,
            operation=EditOperation.UNLOCK,
            pivot_id=h4.pivot_id,
        ),
        snap,
    )
    assert unlocked.status is EditResultStatus.SUCCESS
    assert unlocked.session is not None
    removed = apply_edit(
        unlocked.session,
        _cmd(
            command_id="rm-h4-ok",
            revision=unlocked.session.revision,
            series_id=series,
            operation=EditOperation.REMOVE,
            pivot_id=h4.pivot_id,
        ),
        snap,
    )
    assert removed.status is EditResultStatus.SUCCESS
    assert removed.session is not None
    # Preview on sole remaining pivot should not invent pair/demote options.
    alts = preview_remove_alternatives(removed.session, snap, l1.pivot_id)
    assert alts == ()


def test_r5_09_lh_mirror_pair_remove() -> None:
    """LH deadlock mirror: pair-remove with LOW as primary pivot_id."""
    snap2, series2, session, h2, l3 = _deadlock_manual_pair()
    result = apply_edit(
        session,
        _cmd(
            command_id="pair-lh",
            revision=session.revision,
            series_id=series2,
            operation=EditOperation.REMOVE,
            pivot_id=l3.pivot_id,
            pair_pivot_id=h2.pivot_id,
        ),
        snap2,
    )
    assert result.status is EditResultStatus.SUCCESS
    assert result.session is not None
    assert _seq(result.session.effective_pivots) == [
        (0, PivotType.LOW, PivotSource.AUTO),
        (6, PivotType.HIGH, PivotSource.AUTO),
    ]


def test_r5_09_non_adjacent_with_middle_auto_or_fill() -> None:
    snap, series, session, h2, l3 = _deadlock_manual_pair()
    # Add another MANUAL beyond H4-equivalent by promoting nothing — pair H2 with far AUTO H4.
    h4 = next(p for p in session.effective_pivots if p.bar_idx == 6)
    l1 = next(p for p in session.effective_pivots if p.bar_idx == 0)
    before = (
        session.revision,
        session.edit_events,
        session.tombstones,
        session.effective_pivots,
        session.fill_eligibility,
        session.unlocked_keys,
        session.locked_keys,
    )
    # Middle AUTO between L1 and L3 if we skip H2 — pair L1+L3 across H2 MANUAL.
    bad = apply_edit(
        session,
        _cmd(
            command_id="pair-across",
            revision=session.revision,
            series_id=series,
            operation=EditOperation.REMOVE,
            pivot_id=l1.pivot_id,
            pair_pivot_id=l3.pivot_id,
        ),
        snap,
    )
    assert bad.status is EditResultStatus.CONFLICT
    assert (
        session.revision,
        session.edit_events,
        session.tombstones,
        session.effective_pivots,
        session.fill_eligibility,
        session.unlocked_keys,
        session.locked_keys,
    ) == before

    # After demote H2 is AUTO_FILL between L1 and L3 — still not MANUAL pair.
    demoted = apply_edit(
        session,
        _cmd(
            command_id="demote-mid",
            revision=session.revision,
            series_id=series,
            operation=EditOperation.DEMOTE,
            pivot_id=h2.pivot_id,
            day=h2.date,
            pivot_type=h2.type,
        ),
        snap,
    )
    assert demoted.status is EditResultStatus.SUCCESS
    assert demoted.session is not None
    h2f = next(p for p in demoted.session.effective_pivots if p.bar_idx == 2)
    assert h2f.source is PivotSource.AUTO_FILL
    before2 = (
        demoted.session.revision,
        demoted.session.edit_events,
        demoted.session.tombstones,
        demoted.session.effective_pivots,
        demoted.session.fill_eligibility,
    )
    bad2 = apply_edit(
        demoted.session,
        _cmd(
            command_id="pair-l1-l3-over-fill",
            revision=demoted.session.revision,
            series_id=series,
            operation=EditOperation.REMOVE,
            pivot_id=l1.pivot_id,
            pair_pivot_id=l3.pivot_id,
        ),
        snap,
    )
    assert bad2.status is EditResultStatus.CONFLICT
    assert (
        demoted.session.revision,
        demoted.session.edit_events,
        demoted.session.tombstones,
        demoted.session.effective_pivots,
        demoted.session.fill_eligibility,
    ) == before2
    _ = h4  # silence unused in some linters


def test_r5_09_pair_not_applicable_without_same_pivot_conflict() -> None:
    """Terminal MANUAL removable alone must not accept Pair REMOVE."""
    snap = _snapshot()
    series = _series()
    l1 = _pivot(snap, series, 0, PivotType.LOW, 80.0)
    h4 = _pivot(snap, series, 6, PivotType.HIGH, 140.0)
    session = _session(snap, (l1, h4))
    # Promote both ends; single end REMOVE succeeds, so Pair must be rejected.
    p1 = apply_edit(
        session,
        _cmd(
            command_id="promo-l1",
            revision=1,
            series_id=series,
            operation=EditOperation.ADD,
            day=l1.date,
            pivot_type=PivotType.LOW,
        ),
        snap,
    )
    assert p1.status is EditResultStatus.SUCCESS
    assert p1.session is not None
    p2 = apply_edit(
        p1.session,
        _cmd(
            command_id="promo-h4",
            revision=p1.session.revision,
            series_id=series,
            operation=EditOperation.ADD,
            day=h4.date,
            pivot_type=PivotType.HIGH,
        ),
        snap,
    )
    assert p2.status is EditResultStatus.SUCCESS
    assert p2.session is not None
    a2 = next(p for p in p2.session.effective_pivots if p.bar_idx == 0)
    b2 = next(p for p in p2.session.effective_pivots if p.bar_idx == 6)
    single = apply_edit(
        p2.session,
        _cmd(
            command_id="single-end",
            revision=p2.session.revision,
            series_id=series,
            operation=EditOperation.REMOVE,
            pivot_id=b2.pivot_id,
        ),
        snap,
    )
    assert single.status is EditResultStatus.SUCCESS
    # Fresh promoted ends for pair attempt
    p2b = apply_edit(
        p1.session,
        _cmd(
            command_id="promo-h4-b",
            revision=p1.session.revision,
            series_id=series,
            operation=EditOperation.ADD,
            day=h4.date,
            pivot_type=PivotType.HIGH,
        ),
        snap,
    )
    assert p2b.status is EditResultStatus.SUCCESS
    assert p2b.session is not None
    a2 = next(p for p in p2b.session.effective_pivots if p.bar_idx == 0)
    b2 = next(p for p in p2b.session.effective_pivots if p.bar_idx == 6)
    before = (
        p2b.session.revision,
        p2b.session.edit_events,
        p2b.session.tombstones,
        p2b.session.effective_pivots,
    )
    paired = apply_edit(
        p2b.session,
        _cmd(
            command_id="pair-ends",
            revision=p2b.session.revision,
            series_id=series,
            operation=EditOperation.REMOVE,
            pivot_id=a2.pivot_id,
            pair_pivot_id=b2.pivot_id,
        ),
        snap,
    )
    assert paired.status is EditResultStatus.CONFLICT
    assert paired.code == "PAIR_REMOVE_NOT_APPLICABLE"
    assert (
        p2b.session.revision,
        p2b.session.edit_events,
        p2b.session.tombstones,
        p2b.session.effective_pivots,
    ) == before


def test_r5_09_left_right_candidates_no_triple() -> None:
    """L1m-H2m-L3m: preview offers both side pairs independently; never three ids.

    After removing left pair, the third MANUAL (L3) must remain.
    """
    snap, series, session, _h2, _l3 = _deadlock_manual_pair()
    # Promote L1 AUTO → MANUAL so Effective has three adjacent MANUAL: L1m-H2m-L3m (+H4 AUTO).
    l1 = next(p for p in session.effective_pivots if p.bar_idx == 0)
    promo_l1 = apply_edit(
        session,
        _cmd(
            command_id="promo-l1-lr",
            revision=session.revision,
            series_id=series,
            operation=EditOperation.ADD,
            day=l1.date,
            pivot_type=PivotType.LOW,
        ),
        snap,
    )
    assert promo_l1.status is EditResultStatus.SUCCESS
    assert promo_l1.session is not None
    mid = promo_l1.session
    assert _seq(mid.effective_pivots)[:3] == [
        (0, PivotType.LOW, PivotSource.MANUAL),
        (2, PivotType.HIGH, PivotSource.MANUAL),
        (4, PivotType.LOW, PivotSource.MANUAL),
    ]
    h3 = next(p for p in mid.effective_pivots if p.bar_idx == 2)
    l1m = next(p for p in mid.effective_pivots if p.bar_idx == 0)
    l3m = next(p for p in mid.effective_pivots if p.bar_idx == 4)
    alts = preview_remove_alternatives(mid, snap, h3.pivot_id)
    kinds = {item.kind for item in alts}
    assert "PAIR_LEFT" in kinds
    assert "PAIR_RIGHT" in kinds
    assert all(len(item.pivot_ids) == 2 for item in alts if item.kind.startswith("PAIR_"))
    assert all(len(item.pivot_ids) <= 2 for item in alts)
    left = next(item for item in alts if item.kind == "PAIR_LEFT")
    right = next(item for item in alts if item.kind == "PAIR_RIGHT")
    assert set(left.pivot_ids) == {l1m.pivot_id, h3.pivot_id}
    assert set(right.pivot_ids) == {h3.pivot_id, l3m.pivot_id}

    # Execute left pair only; third MANUAL L3 must remain (no silent triple delete).
    paired = apply_edit(
        mid,
        _cmd(
            command_id="pair-left-only",
            revision=mid.revision,
            series_id=series,
            operation=EditOperation.REMOVE,
            pivot_id=h3.pivot_id,
            pair_pivot_id=l1m.pivot_id,
        ),
        snap,
    )
    assert paired.status is EditResultStatus.SUCCESS
    assert paired.session is not None
    remaining = _seq(paired.session.effective_pivots)
    assert (4, PivotType.LOW, PivotSource.MANUAL) in remaining
    assert (2, PivotType.HIGH, PivotSource.MANUAL) not in remaining
    assert (0, PivotType.LOW, PivotSource.MANUAL) not in remaining


def test_r5_09_duplicate_pair_ids_rejected_at_command() -> None:
    with pytest.raises(DomainError):
        _cmd(
            command_id="dup",
            revision=1,
            series_id=_series(),
            operation=EditOperation.REMOVE,
            pivot_id="same",
            pair_pivot_id="same",
        )


def test_r5_09_stale_revision_pair_rejected() -> None:
    snap, series, session, h2, l3 = _deadlock_manual_pair()
    before = (
        session.revision,
        session.edit_events,
        session.tombstones,
        session.effective_pivots,
    )
    stale = apply_edit(
        session,
        _cmd(
            command_id="pair-stale",
            revision=session.revision - 1,
            series_id=series,
            operation=EditOperation.REMOVE,
            pivot_id=h2.pivot_id,
            pair_pivot_id=l3.pivot_id,
        ),
        snap,
    )
    assert stale.status is EditResultStatus.ERROR
    assert stale.code == "STALE_REVISION"
    assert (
        session.revision,
        session.edit_events,
        session.tombstones,
        session.effective_pivots,
    ) == before
