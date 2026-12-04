"""T02 domain data-contract tests (synthetic fixtures only; not real market/UAT data)."""

from __future__ import annotations

import json
import math
from datetime import UTC, date, datetime
from decimal import Decimal
from typing import Any

import pytest

from app.domain.contracts import (
    BAR_SCHEMA_FIELDS,
    PIVOT_SCHEMA_FIELDS,
    PNL_ROW_SCHEMA_FIELDS,
    WAVE_ROW_SCHEMA_FIELDS,
    domain_from_json,
    domain_to_json,
    empty_schema_fields,
)
from app.domain.errors import DomainError
from app.domain.models import (
    AnalysisConfig,
    AnalysisMethod,
    Bar,
    CostMethod,
    CostPolicy,
    EditCommand,
    EditOperation,
    MarketQuery,
    MarketSnapshot,
    OpeningPosition,
    OverrideRange,
    Pivot,
    PivotSource,
    PivotStatus,
    PivotType,
    PnlRow,
    Session,
    Trade,
    TradeSide,
    WaveRow,
)


def _sample_bar(**overrides: Any) -> Bar:
    """Build a synthetic valid Bar (not real market data)."""
    payload: dict[str, Any] = {
        "date": date(2024, 1, 2),
        "bar_idx": 0,
        "open": 100.0,
        "high": 110.0,
        "low": 95.0,
        "close": 105.0,
        "volume": 1_000,
    }
    payload.update(overrides)
    return Bar(**payload)


def test_domain_error_exposes_structured_fields() -> None:
    err = DomainError(
        code="INVALID_OHLC",
        message="low exceeds high",
        affected=("low", "high"),
        retryable=False,
    )
    assert err.code == "INVALID_OHLC"
    assert err.message == "low exceeds high"
    assert err.affected == ("low", "high")
    assert err.retryable is False
    assert isinstance(err, Exception)


def test_market_query_defaults_and_accepts_synthetic_ticker() -> None:
    query = MarketQuery(ticker="2330.TW", period="1y")
    assert query.interval == "1d"
    assert query.auto_adjust is False


def test_market_query_rejects_blank_ticker() -> None:
    with pytest.raises(DomainError) as excinfo:
        MarketQuery(ticker="  ", period="1y")
    assert excinfo.value.code == "INVALID_VALUE"
    assert "ticker" in excinfo.value.affected


def test_bar_accepts_valid_ohlc_without_volume() -> None:
    bar = Bar(
        date=date(2024, 1, 3),
        bar_idx=1,
        open=10.0,
        high=12.0,
        low=9.0,
        close=11.0,
    )
    assert bar.volume is None
    assert bar.bar_idx == 1


def test_bar_rejects_ohlc_when_low_above_high() -> None:
    with pytest.raises(DomainError) as excinfo:
        _sample_bar(low=120.0, high=110.0)
    assert excinfo.value.code == "INVALID_OHLC"


def test_bar_rejects_non_positive_and_non_finite_prices() -> None:
    with pytest.raises(DomainError) as excinfo:
        _sample_bar(open=0.0)
    assert excinfo.value.code == "INVALID_VALUE"

    with pytest.raises(DomainError) as excinfo_nan:
        _sample_bar(close=math.nan)
    assert excinfo_nan.value.code == "INVALID_VALUE"

    with pytest.raises(DomainError) as excinfo_inf:
        _sample_bar(high=math.inf)
    assert excinfo_inf.value.code == "INVALID_VALUE"


def test_bar_rejects_negative_bar_idx() -> None:
    with pytest.raises(DomainError) as excinfo:
        _sample_bar(bar_idx=-1)
    assert excinfo.value.code == "INVALID_VALUE"
    assert "bar_idx" in excinfo.value.affected


def test_empty_snapshot_bars_keep_schema_without_invented_dates() -> None:
    """Empty bars must not invent OHLC or calendar fillers (SPEC empty-schema rule)."""
    snap = MarketSnapshot(
        snapshot_id="synthetic-empty-001",
        ticker="2330.TW",
        exchange_tz="Asia/Taipei",
        currency="TWD",
        provider="synthetic",
        fetched_at=datetime(2024, 1, 1, 0, 0, tzinfo=UTC),
        actual_start=None,
        actual_end=None,
        adjustment_mode="raw",
        bars=(),
        quality_flags=("EMPTY_BARS",),
    )
    assert snap.bars == ()
    assert snap.actual_start is None
    assert snap.actual_end is None
    assert empty_schema_fields("bar") == BAR_SCHEMA_FIELDS
    assert "date" in BAR_SCHEMA_FIELDS


def test_snapshot_with_bars_requires_actual_range() -> None:
    bar = _sample_bar()
    with pytest.raises(DomainError) as excinfo:
        MarketSnapshot(
            snapshot_id="synthetic-bars-001",
            ticker="2330.TW",
            exchange_tz="Asia/Taipei",
            currency="TWD",
            provider="synthetic",
            fetched_at=datetime(2024, 1, 1, 0, 0, tzinfo=UTC),
            actual_start=None,
            actual_end=None,
            adjustment_mode="raw",
            bars=(bar,),
            quality_flags=(),
        )
    assert excinfo.value.code == "INVALID_STRUCTURE"


def test_snapshot_rejects_non_increasing_dates_and_duplicate_dates() -> None:
    bars_non_increasing = (
        _sample_bar(date=date(2024, 1, 3), bar_idx=0),
        _sample_bar(date=date(2024, 1, 2), bar_idx=1),
    )
    with pytest.raises(DomainError) as excinfo_non_inc:
        MarketSnapshot(
            snapshot_id="snap-bad-order",
            ticker="2330.TW",
            exchange_tz="Asia/Taipei",
            currency="TWD",
            provider="synthetic",
            fetched_at=datetime(2024, 1, 1, 0, 0, tzinfo=UTC),
            actual_start=date(2024, 1, 2),
            actual_end=date(2024, 1, 3),
            adjustment_mode="raw",
            bars=bars_non_increasing,
            quality_flags=(),
        )
    assert excinfo_non_inc.value.code == "INVALID_STRUCTURE"

    bars_duplicate_date = (
        _sample_bar(date=date(2024, 1, 2), bar_idx=0),
        _sample_bar(date=date(2024, 1, 2), bar_idx=1),
    )
    with pytest.raises(DomainError) as excinfo_dup:
        MarketSnapshot(
            snapshot_id="snap-dup-date",
            ticker="2330.TW",
            exchange_tz="Asia/Taipei",
            currency="TWD",
            provider="synthetic",
            fetched_at=datetime(2024, 1, 1, 0, 0, tzinfo=UTC),
            actual_start=date(2024, 1, 2),
            actual_end=date(2024, 1, 2),
            adjustment_mode="raw",
            bars=bars_duplicate_date,
            quality_flags=(),
        )
    assert excinfo_dup.value.code == "INVALID_STRUCTURE"


def test_snapshot_rejects_non_contiguous_bar_idx_and_mismatched_actual_range() -> None:
    bars_gap_idx = (
        _sample_bar(date=date(2024, 1, 2), bar_idx=0),
        _sample_bar(date=date(2024, 1, 3), bar_idx=2),
    )
    with pytest.raises(DomainError) as excinfo_gap:
        MarketSnapshot(
            snapshot_id="snap-gap-idx",
            ticker="2330.TW",
            exchange_tz="Asia/Taipei",
            currency="TWD",
            provider="synthetic",
            fetched_at=datetime(2024, 1, 1, 0, 0, tzinfo=UTC),
            actual_start=date(2024, 1, 2),
            actual_end=date(2024, 1, 3),
            adjustment_mode="raw",
            bars=bars_gap_idx,
            quality_flags=(),
        )
    assert excinfo_gap.value.code == "INVALID_STRUCTURE"

    with pytest.raises(DomainError) as excinfo_range:
        MarketSnapshot(
            snapshot_id="snap-bad-range",
            ticker="2330.TW",
            exchange_tz="Asia/Taipei",
            currency="TWD",
            provider="synthetic",
            fetched_at=datetime(2024, 1, 1, 0, 0, tzinfo=UTC),
            actual_start=date(2024, 1, 1),
            actual_end=date(2024, 1, 3),
            adjustment_mode="raw",
            bars=(
                _sample_bar(date=date(2024, 1, 2), bar_idx=0),
                _sample_bar(date=date(2024, 1, 3), bar_idx=1),
            ),
            quality_flags=(),
        )
    assert excinfo_range.value.code == "INVALID_STRUCTURE"


def test_analysis_config_zigzag_threshold_is_internal_ratio() -> None:
    cfg = AnalysisConfig(
        method=AnalysisMethod.ZIGZAG,
        window=None,
        threshold=Decimal("0.05"),
        override_ranges=(),
        algorithm_version="zz-synthetic-1",
    )
    assert cfg.threshold == Decimal("0.05")
    payload = domain_to_json(cfg)
    assert payload["threshold"] == "0.05"
    restored = domain_from_json(AnalysisConfig, payload)
    assert restored.threshold == Decimal("0.05")
    assert restored.threshold != Decimal("5")


def test_analysis_config_rejects_percent_scale_threshold() -> None:
    """5 means 500% if treated as ratio; reject values outside SPEC 0.5%-30% band."""
    with pytest.raises(DomainError) as excinfo:
        AnalysisConfig(
            method=AnalysisMethod.ZIGZAG,
            window=None,
            threshold=Decimal("5"),
            override_ranges=(),
            algorithm_version="zz-synthetic-1",
        )
    assert excinfo.value.code == "INVALID_VALUE"
    assert "threshold" in excinfo.value.affected


def test_analysis_config_local_extrema_requires_window() -> None:
    with pytest.raises(DomainError):
        AnalysisConfig(
            method=AnalysisMethod.LOCAL_EXTREMA,
            window=None,
            threshold=None,
            override_ranges=(),
            algorithm_version="le-1",
        )
    cfg = AnalysisConfig(
        method=AnalysisMethod.LOCAL_EXTREMA,
        window=5,
        threshold=None,
        override_ranges=(),
        algorithm_version="le-1",
    )
    assert cfg.window == 5


def test_pivot_accepts_enums_and_nullable_fields() -> None:
    pivot = Pivot(
        pivot_id="p1",
        ticker="2330.TW",
        snapshot_id="snap-1",
        series_id="2330.TW|ZIGZAG|0.05",
        date=date(2024, 1, 2),
        bar_idx=0,
        type=PivotType.HIGH,
        price=110.0,
        source=PivotSource.AUTO,
        status=PivotStatus.CONFIRMED,
        confirmed_at_date=date(2024, 1, 10),
        window=None,
        threshold=Decimal("0.05"),
        algorithm_version="zz-1",
    )
    assert pivot.status is PivotStatus.CONFIRMED
    assert empty_schema_fields("pivot") == PIVOT_SCHEMA_FIELDS


def test_pivot_rejects_invalid_enum_via_constructor_types() -> None:
    with pytest.raises(DomainError) as excinfo:
        Pivot(
            pivot_id="p2",
            ticker="2330.TW",
            snapshot_id="snap-1",
            series_id="series",
            date=date(2024, 1, 2),
            bar_idx=0,
            type=PivotType.HIGH,
            price=110.0,
            source="NOT_A_SOURCE",  # type: ignore[arg-type]
            status=PivotStatus.MANUAL,
            confirmed_at_date=None,
            window=None,
            threshold=None,
            algorithm_version="zz-1",
        )
    assert excinfo.value.code == "INVALID_ENUM"


def test_edit_command_add_requires_date_and_type_without_price() -> None:
    cmd = EditCommand(
        command_id="c1",
        expected_revision=1,
        series_id="series",
        operation=EditOperation.ADD,
        date=date(2024, 1, 2),
        pivot_id=None,
        type=PivotType.HIGH,
        timestamp=datetime(2024, 1, 2, 12, 0, tzinfo=UTC),
    )
    assert cmd.type is PivotType.HIGH
    assert not hasattr(cmd, "price") or getattr(cmd, "price", None) is None

    with pytest.raises(DomainError):
        EditCommand(
            command_id="c2",
            expected_revision=1,
            series_id="series",
            operation=EditOperation.ADD,
            date=None,
            pivot_id=None,
            type=PivotType.HIGH,
            timestamp=datetime(2024, 1, 2, 12, 0, tzinfo=UTC),
        )


def test_edit_command_pair_add_requires_date_without_type() -> None:
    cmd = EditCommand(
        command_id="pair-1",
        expected_revision=1,
        series_id="series",
        operation=EditOperation.PAIR_ADD,
        date=date(2024, 1, 2),
        pivot_id=None,
        type=None,
        timestamp=datetime(2024, 1, 2, 12, 0, tzinfo=UTC),
    )
    assert cmd.operation is EditOperation.PAIR_ADD
    assert cmd.type is None
    with pytest.raises(DomainError) as excinfo:
        EditCommand(
            command_id="pair-bad",
            expected_revision=1,
            series_id="series",
            operation=EditOperation.PAIR_ADD,
            date=date(2024, 1, 2),
            pivot_id=None,
            type=PivotType.HIGH,
            timestamp=datetime(2024, 1, 2, 12, 0, tzinfo=UTC),
        )
    assert excinfo.value.code == "INVALID_STRUCTURE"


def test_edit_command_remove_requires_pivot_id() -> None:
    cmd = EditCommand(
        command_id="c3",
        expected_revision=2,
        series_id="series",
        operation=EditOperation.REMOVE,
        date=None,
        pivot_id="p1",
        type=None,
        timestamp=datetime(2024, 1, 2, 12, 0, tzinfo=UTC),
    )
    assert cmd.pivot_id == "p1"
    with pytest.raises(DomainError):
        EditCommand(
            command_id="c4",
            expected_revision=2,
            series_id="series",
            operation=EditOperation.REMOVE,
            date=None,
            pivot_id=None,
            type=None,
            timestamp=datetime(2024, 1, 2, 12, 0, tzinfo=UTC),
        )


def test_session_structure_and_history_max_bound() -> None:
    query = MarketQuery(ticker="2330.TW", period="1y")
    cfg = AnalysisConfig(
        method=AnalysisMethod.ZIGZAG,
        window=None,
        threshold=Decimal("0.05"),
        override_ranges=(),
        algorithm_version="zz-1",
    )
    session = Session(
        session_id="sess-1",
        active_query=query,
        snapshot_id="snap-1",
        config=cfg,
        auto_pivots=(),
        edit_events=(),
        tombstones=(),
        effective_pivots=(),
        history=(),
        revision=1,
        trade_batch_id=None,
    )
    assert session.revision == 1
    assert len(session.history) <= 30

    with pytest.raises(DomainError) as excinfo:
        Session(
            session_id="sess-1",
            active_query=query,
            snapshot_id="snap-1",
            config=cfg,
            auto_pivots=(),
            edit_events=(),
            tombstones=(),
            effective_pivots=(),
            history=tuple(range(31)),
            revision=1,
            trade_batch_id=None,
        )
    assert excinfo.value.code == "INVALID_STRUCTURE"
    assert "history" in excinfo.value.affected


def test_trade_requires_positive_shares_and_decimal_price() -> None:
    trade = Trade(
        trade_id="t1",
        ticker="2330.TW",
        trade_date=date(2024, 1, 2),
        sequence=1,
        executed_at=None,
        side=TradeSide.BUY,
        shares=100,
        price=Decimal("100.50"),
        fee=None,
        tax=None,
        currency="TWD",
        source_row_id="row-1",
    )
    assert trade.price == Decimal("100.50")
    payload = domain_to_json(trade)
    assert payload["price"] == "100.50"
    restored = domain_from_json(Trade, payload)
    assert restored.price == Decimal("100.50")

    with pytest.raises(DomainError):
        Trade(
            trade_id="t2",
            ticker="2330.TW",
            trade_date=date(2024, 1, 2),
            sequence=1,
            executed_at=None,
            side=TradeSide.SELL,
            shares=0,
            price=Decimal("100.50"),
            fee=None,
            tax=None,
            currency="TWD",
            source_row_id="row-2",
        )


def test_opening_position_allows_explicit_zero_shares() -> None:
    pos = OpeningPosition(
        ticker="2330.TW",
        as_of=date(2023, 12, 29),
        shares=0,
        total_cost=Decimal("0"),
        cost_method=CostMethod.MOVING_AVERAGE_GROSS,
        provenance="synthetic-explicit-zero",
    )
    assert pos.shares == 0
    assert pos.total_cost == Decimal("0")


def test_cost_policy_representable_but_not_owner_approved_for_formal_pnl() -> None:
    policy = CostPolicy(
        policy_id="policy-synth-1",
        method=CostMethod.MOVING_AVERAGE_GROSS,
        fee_mode="gross_excluding_fees_taxes",
        corporate_action_policy="unspecified",
        currency="TWD",
        rounding_display="display_only",
        owner_approved=False,
    )
    assert policy.owner_approved is False
    assert policy.allows_formal_pnl() is False

    approved_looking = CostPolicy(
        policy_id="policy-synth-2",
        method=CostMethod.FIFO,
        fee_mode="unspecified",
        corporate_action_policy="unspecified",
        currency="TWD",
        rounding_display="display_only",
        owner_approved=True,
    )
    # Representation may store the flag; formal use still requires external Owner D01.
    assert approved_looking.owner_approved is True
    assert approved_looking.allows_formal_pnl() is True


def test_pnl_row_average_cost_null_when_flat() -> None:
    row = PnlRow(
        date=date(2024, 1, 2),
        ticker="2330.TW",
        shares=0,
        average_cost=None,
        remaining_cost=Decimal("0"),
        close=Decimal("105"),
        market_value=Decimal("0"),
        unrealized_pnl=Decimal("0"),
        policy_id="policy-synth-1",
        calculation_status="SYNTHETIC_OK",
    )
    assert row.average_cost is None
    assert empty_schema_fields("pnl_row") == PNL_ROW_SCHEMA_FIELDS

    with pytest.raises(DomainError):
        PnlRow(
            date=date(2024, 1, 2),
            ticker="2330.TW",
            shares=0,
            average_cost=Decimal("1"),
            remaining_cost=Decimal("0"),
            close=Decimal("105"),
            market_value=Decimal("0"),
            unrealized_pnl=Decimal("0"),
            policy_id="policy-synth-1",
            calculation_status="SYNTHETIC_OK",
        )


def test_wave_row_empty_collection_schema_and_nullable_retrace() -> None:
    assert empty_schema_fields("wave_row") == WAVE_ROW_SCHEMA_FIELDS
    row = WaveRow(
        series_id="series",
        start_pivot_id="p1",
        end_pivot_id="p2",
        start_date=date(2024, 1, 2),
        end_date=date(2024, 1, 10),
        start_price=100.0,
        end_price=110.0,
        direction="UP",
        price_change=10.0,
        change_pct=0.10,
        bars=5,
        retrace_pct=None,
        status="CONFIRMED",
    )
    assert row.retrace_pct is None
    # change_pct unit vocabulary remains PENDING (not forced to ZigZag threshold rule).
    assert isinstance(row.change_pct, float)


def test_json_round_trip_preserves_versions_and_decimal() -> None:
    query = MarketQuery(ticker="2330.TW", period="1y")
    cfg = AnalysisConfig(
        method=AnalysisMethod.ZIGZAG,
        window=None,
        threshold=Decimal("0.05"),
        override_ranges=(),
        algorithm_version="algo-v-synth-1",
    )
    snap = MarketSnapshot(
        snapshot_id="snap-roundtrip",
        ticker="2330.TW",
        exchange_tz="Asia/Taipei",
        currency="TWD",
        provider="synthetic",
        fetched_at=datetime(2024, 6, 1, 8, 0, tzinfo=UTC),
        actual_start=date(2024, 1, 2),
        actual_end=date(2024, 1, 2),
        adjustment_mode="raw",
        bars=(_sample_bar(),),
        quality_flags=(),
    )
    pivot = Pivot(
        pivot_id="p-rt",
        ticker="2330.TW",
        snapshot_id=snap.snapshot_id,
        series_id="2330.TW|ZIGZAG|0.05",
        date=date(2024, 1, 2),
        bar_idx=0,
        type=PivotType.LOW,
        price=95.0,
        source=PivotSource.MANUAL,
        status=PivotStatus.MANUAL,
        confirmed_at_date=None,
        window=None,
        threshold=Decimal("0.05"),
        algorithm_version="algo-v-synth-1",
    )
    session = Session(
        session_id="sess-rt",
        active_query=query,
        snapshot_id=snap.snapshot_id,
        config=cfg,
        auto_pivots=(),
        edit_events=(),
        tombstones=(),
        effective_pivots=(pivot,),
        history=(1,),
        revision=2,
        trade_batch_id=None,
    )
    payload = domain_to_json(session)
    text = json.dumps(payload)
    restored = domain_from_json(Session, json.loads(text))
    assert restored.revision == 2
    assert restored.config.algorithm_version == "algo-v-synth-1"
    assert restored.config.threshold == Decimal("0.05")
    assert restored.snapshot_id == "snap-roundtrip"
    assert restored.effective_pivots[0].pivot_id == "p-rt"


def test_invalid_date_string_rejected_by_json_loader() -> None:
    raw = {
        "date": "2024-13-40",
        "bar_idx": 0,
        "open": 1.0,
        "high": 1.0,
        "low": 1.0,
        "close": 1.0,
        "volume": None,
    }
    with pytest.raises(DomainError) as excinfo:
        domain_from_json(Bar, raw)
    assert excinfo.value.code in {"INVALID_DATE", "INVALID_VALUE"}


def test_hybrid_config_and_override_range_round_trip() -> None:
    cfg = AnalysisConfig(
        method=AnalysisMethod.HYBRID,
        window=5,
        threshold=Decimal("0.10"),
        override_ranges=(
            OverrideRange(
                start=date(2024, 1, 2),
                end=date(2024, 1, 20),
                threshold=Decimal("0.02"),
            ),
        ),
        algorithm_version="hybrid-synth-1",
    )
    restored = domain_from_json(AnalysisConfig, domain_to_json(cfg))
    assert restored.method is AnalysisMethod.HYBRID
    assert restored.override_ranges[0].threshold == Decimal("0.02")


def test_snapshot_trade_opening_cost_pnl_wave_json_loaders() -> None:
    snap = MarketSnapshot(
        snapshot_id="snap-loaders",
        ticker="2330.TW",
        exchange_tz="Asia/Taipei",
        currency="TWD",
        provider="synthetic",
        fetched_at=datetime(2024, 1, 1, 0, 0, tzinfo=UTC),
        actual_start=date(2024, 1, 2),
        actual_end=date(2024, 1, 2),
        adjustment_mode="raw",
        bars=(_sample_bar(),),
        quality_flags=("OK",),
    )
    assert domain_from_json(MarketSnapshot, domain_to_json(snap)).snapshot_id == "snap-loaders"

    trade = Trade(
        trade_id="t-load",
        ticker="2330.TW",
        trade_date=date(2024, 1, 2),
        sequence=None,
        executed_at=datetime(2024, 1, 2, 1, 0, tzinfo=UTC),
        side=TradeSide.SELL,
        shares=10,
        price=Decimal("99.25"),
        fee=Decimal("0"),
        tax=Decimal("0"),
        currency="TWD",
        source_row_id="r1",
    )
    assert domain_from_json(Trade, domain_to_json(trade)).price == Decimal("99.25")

    opening = OpeningPosition(
        ticker="2330.TW",
        as_of=date(2023, 12, 29),
        shares=10,
        total_cost=Decimal("1000"),
        cost_method=CostMethod.MOVING_AVERAGE_GROSS,
        provenance="synthetic",
    )
    assert domain_from_json(OpeningPosition, domain_to_json(opening)).shares == 10

    policy = CostPolicy(
        policy_id="p-load",
        method=CostMethod.FIFO,
        fee_mode="unspecified",
        corporate_action_policy="unspecified",
        currency="TWD",
        rounding_display="display_only",
        owner_approved=False,
    )
    assert domain_from_json(CostPolicy, domain_to_json(policy)).method is CostMethod.FIFO

    pnl = PnlRow(
        date=date(2024, 1, 2),
        ticker="2330.TW",
        shares=10,
        average_cost=Decimal("100"),
        remaining_cost=Decimal("1000"),
        close=Decimal("110"),
        market_value=Decimal("1100"),
        unrealized_pnl=Decimal("100"),
        policy_id="p-load",
        calculation_status="SYNTHETIC_OK",
    )
    assert domain_from_json(PnlRow, domain_to_json(pnl)).unrealized_pnl == Decimal("100")

    wave = WaveRow(
        series_id="s",
        start_pivot_id="a",
        end_pivot_id="b",
        start_date=date(2024, 1, 2),
        end_date=date(2024, 1, 5),
        start_price=100.0,
        end_price=90.0,
        direction="DOWN",
        price_change=-10.0,
        change_pct=-0.10,
        bars=3,
        retrace_pct=0.25,
        status="PROVISIONAL",
    )
    assert domain_from_json(WaveRow, domain_to_json(wave)).retrace_pct == 0.25


def test_edit_command_json_and_query_round_trip() -> None:
    cmd = EditCommand(
        command_id="c-json",
        expected_revision=3,
        series_id="series",
        operation=EditOperation.UNDO,
        date=None,
        pivot_id=None,
        type=None,
        timestamp=datetime(2024, 1, 2, 12, 0, tzinfo=UTC),
    )
    restored_cmd = domain_from_json(EditCommand, domain_to_json(cmd))
    assert restored_cmd.operation is EditOperation.UNDO

    query = MarketQuery(ticker="2454.TW", period="6mo", interval="1d", auto_adjust=False)
    assert domain_from_json(MarketQuery, domain_to_json(query)).ticker == "2454.TW"


def test_unknown_schema_name_and_unsupported_json_type() -> None:
    with pytest.raises(DomainError) as excinfo:
        empty_schema_fields("not-a-collection")
    assert excinfo.value.code == "INVALID_VALUE"

    with pytest.raises(DomainError):
        domain_to_json(object())

    with pytest.raises(DomainError):
        domain_from_json(dict, {})  # type: ignore[arg-type]


# --- OR-T02-N1 / N2 / N4 remediation tests (independent expected outcomes) ---


def test_or_n1_missing_required_bar_field_raises_domain_error_not_keyerror() -> None:
    """Missing required JSON keys must surface DomainError (not raw KeyError)."""
    raw = {
        "date": "2024-01-02",
        # bar_idx intentionally omitted
        "open": 1.0,
        "high": 1.0,
        "low": 1.0,
        "close": 1.0,
    }
    with pytest.raises(DomainError) as excinfo:
        domain_from_json(Bar, raw)
    assert excinfo.value.code == "INVALID_STRUCTURE"
    assert "bar_idx" in excinfo.value.affected


def test_or_n1_null_required_field_and_nested_session_missing_query() -> None:
    with pytest.raises(DomainError) as excinfo:
        domain_from_json(
            Bar,
            {
                "date": "2024-01-02",
                "bar_idx": None,
                "open": 1.0,
                "high": 1.0,
                "low": 1.0,
                "close": 1.0,
            },
        )
    assert excinfo.value.code == "INVALID_STRUCTURE"
    assert "bar_idx" in excinfo.value.affected

    with pytest.raises(DomainError) as excinfo_session:
        domain_from_json(
            Session,
            {
                "session_id": "sess-x",
                # active_query omitted
                "snapshot_id": "snap",
                "config": {
                    "method": "ZIGZAG",
                    "window": None,
                    "threshold": "0.05",
                    "override_ranges": [],
                    "algorithm_version": "zz-1",
                },
                "auto_pivots": [],
                "edit_events": [],
                "tombstones": [],
                "effective_pivots": [],
                "history": [],
                "revision": 1,
                "trade_batch_id": None,
            },
        )
    assert excinfo_session.value.code == "INVALID_STRUCTURE"
    assert "active_query" in excinfo_session.value.affected


def test_or_n1_optional_volume_may_be_omitted_or_null() -> None:
    base = {
        "date": "2024-01-02",
        "bar_idx": 0,
        "open": 1.0,
        "high": 1.0,
        "low": 1.0,
        "close": 1.0,
    }
    assert domain_from_json(Bar, base).volume is None
    assert domain_from_json(Bar, {**base, "volume": None}).volume is None


def test_or_n2_auto_adjust_accepts_only_json_booleans() -> None:
    ok_true = domain_from_json(
        MarketQuery,
        {"ticker": "2330.TW", "period": "1y", "auto_adjust": True},
    )
    ok_false = domain_from_json(
        MarketQuery,
        {"ticker": "2330.TW", "period": "1y", "auto_adjust": False},
    )
    omitted = domain_from_json(MarketQuery, {"ticker": "2330.TW", "period": "1y"})
    assert ok_true.auto_adjust is True
    assert ok_false.auto_adjust is False
    assert omitted.auto_adjust is False

    for bad in ("true", "false", "yes", "no", "0", "1", 0, 1, None):
        with pytest.raises(DomainError) as excinfo:
            domain_from_json(
                MarketQuery,
                {"ticker": "2330.TW", "period": "1y", "auto_adjust": bad},
            )
        assert excinfo.value.code == "INVALID_VALUE"
        assert "auto_adjust" in excinfo.value.affected


def test_or_n2_owner_approved_rejects_loose_truthy_values() -> None:
    policy_payload = {
        "policy_id": "p1",
        "method": "FIFO",
        "fee_mode": "unspecified",
        "corporate_action_policy": "unspecified",
        "currency": "TWD",
        "rounding_display": "display_only",
    }
    strict_false = domain_from_json(CostPolicy, {**policy_payload, "owner_approved": False})
    assert strict_false.allows_formal_pnl() is False
    strict_true = domain_from_json(CostPolicy, {**policy_payload, "owner_approved": True})
    assert strict_true.allows_formal_pnl() is True
    omitted = domain_from_json(CostPolicy, policy_payload)
    assert omitted.owner_approved is False

    for bad in ("true", "yes", 1, "1", 0, "false", None):
        with pytest.raises(DomainError) as excinfo:
            domain_from_json(CostPolicy, {**policy_payload, "owner_approved": bad})
        assert excinfo.value.code == "INVALID_VALUE"
        assert "owner_approved" in excinfo.value.affected


def test_or_n4_analysis_config_method_parameter_combinations() -> None:
    """SPEC: method uses window OR threshold; LOCAL_EXTREMA must not carry ZigZag threshold."""
    with pytest.raises(DomainError) as excinfo:
        AnalysisConfig(
            method=AnalysisMethod.LOCAL_EXTREMA,
            window=5,
            threshold=Decimal("0.05"),
            override_ranges=(),
            algorithm_version="le-1",
        )
    assert excinfo.value.code == "INVALID_STRUCTURE"
    assert "threshold" in excinfo.value.affected

    with pytest.raises(DomainError) as excinfo_zz:
        AnalysisConfig(
            method=AnalysisMethod.ZIGZAG,
            window=5,
            threshold=Decimal("0.05"),
            override_ranges=(),
            algorithm_version="zz-1",
        )
    assert excinfo_zz.value.code == "INVALID_STRUCTURE"
    assert "window" in excinfo_zz.value.affected


def test_or_n4_json_invalid_enum_is_domain_error() -> None:
    with pytest.raises(DomainError) as excinfo:
        domain_from_json(
            Pivot,
            {
                "pivot_id": "p1",
                "ticker": "2330.TW",
                "snapshot_id": "s1",
                "series_id": "series",
                "date": "2024-01-02",
                "bar_idx": 0,
                "type": "HIGH",
                "price": 100.0,
                "source": "NOT_A_SOURCE",
                "status": "MANUAL",
                "confirmed_at_date": None,
                "window": None,
                "threshold": None,
                "algorithm_version": "v1",
            },
        )
    assert excinfo.value.code == "INVALID_ENUM"
    assert "source" in excinfo.value.affected
