"""T03 market provider tests using synthetic data and controlled adapters."""

from __future__ import annotations

import hashlib
import json
from datetime import UTC, date, datetime
from decimal import Decimal

import curl_cffi.requests.exceptions as curl_exc
import pandas as pd
import pytest
import requests

from app.domain.errors import DomainError
from app.domain.models import Bar, MarketQuery
from app.market.normalize import build_snapshot_id, normalize_bars_dataframe
from app.market.provider import FetchResult, MarketDataProvider
from app.market.session import (
    CoveredTradingDaysCalendar,
    LookupTradingSessionCalendar,
    calendar_from_official_trading_days,
    require_analysis_ready_snapshot,
)


def _df_basic() -> pd.DataFrame:
    index = pd.to_datetime(["2024-01-02", "2024-01-03"])
    return pd.DataFrame(
        {
            "Open": [100.0, 101.0],
            "High": [110.0, 111.0],
            "Low": [99.0, 100.0],
            "Close": [105.0, 106.0],
            "Volume": [1000, 1200],
        },
        index=index,
    )


def _query() -> MarketQuery:
    return MarketQuery(ticker="2330.TW", period="1y", interval="1d", auto_adjust=False)


def _basic_calendar() -> CoveredTradingDaysCalendar:
    """Confirmed trading days for synthetic 2024-01-02/03 fixtures."""
    return calendar_from_official_trading_days(
        [date(2024, 1, 2), date(2024, 1, 3)],
        source_id="SYNTHETIC_BASIC_TRADING_DAYS",
    )


def _new_yahoo_provider() -> MarketDataProvider:
    from app.market.yahoo import YahooFinanceAdapter

    return MarketDataProvider(YahooFinanceAdapter(), session_calendar=_basic_calendar())


class _ObjectAdapter:
    def __init__(self, exc: BaseException) -> None:
        self._exc = exc

    def fetch(self, query: MarketQuery) -> FetchResult:
        raise self._exc


def _callable_adapter_factory(exc: BaseException):
    def _adapter(query: MarketQuery) -> FetchResult:
        raise exc

    return _adapter


def test_provider_success_with_data_and_snapshot_id_stable_for_fetched_at() -> None:
    frame = _df_basic()
    provider = MarketDataProvider(
        lambda query: FetchResult(frame=frame, no_data_confirmed=False),
        session_calendar=_basic_calendar(),
    )

    snapshot_a = provider.fetch_snapshot(
        _query(),
        fetched_at=datetime(2026, 1, 1, 0, 0, tzinfo=UTC),
    )
    snapshot_b = provider.fetch_snapshot(
        _query(),
        fetched_at=datetime(2026, 1, 1, 1, 0, tzinfo=UTC),
    )

    assert len(snapshot_a.bars) == 2
    assert snapshot_a.adjustment_mode == "raw"
    assert "GAP_UNKNOWN" in snapshot_a.quality_flags
    assert "SESSION_VALIDATED" in snapshot_a.quality_flags
    require_analysis_ready_snapshot(snapshot_a)
    assert snapshot_a.snapshot_id == snapshot_b.snapshot_id


def test_provider_rejects_invalid_period_interval_or_ticker() -> None:
    provider = MarketDataProvider(
        lambda query: FetchResult(frame=_df_basic(), no_data_confirmed=False)
    )

    with pytest.raises(DomainError) as bad_period:
        provider.fetch_snapshot(
            MarketQuery(ticker="2330.TW", period="5y", interval="1d", auto_adjust=False)
        )
    assert bad_period.value.code == "INVALID_QUERY"

    with pytest.raises(DomainError) as bad_interval:
        provider.fetch_snapshot(
            MarketQuery(ticker="2330.TW", period="1y", interval="1h", auto_adjust=False)
        )
    assert bad_interval.value.code == "INVALID_QUERY"

    with pytest.raises(DomainError) as bad_ticker:
        provider.fetch_snapshot(
            MarketQuery(ticker="AAPL", period="1y", interval="1d", auto_adjust=False)
        )
    assert bad_ticker.value.code == "INVALID_TICKER"


def test_provider_empty_without_confirmation_is_not_success_no_data() -> None:
    empty = pd.DataFrame(columns=["Open", "High", "Low", "Close"])
    provider = MarketDataProvider(
        lambda query: FetchResult(frame=empty, no_data_confirmed=False),
        session_calendar=_basic_calendar(),
    )
    with pytest.raises(DomainError) as excinfo:
        provider.fetch_snapshot(_query())
    assert excinfo.value.code == "PROVIDER_UNAVAILABLE"


def test_provider_success_no_data_requires_confirmation() -> None:
    empty = pd.DataFrame(columns=["Open", "High", "Low", "Close"])
    provider = MarketDataProvider(
        lambda query: FetchResult(frame=empty, no_data_confirmed=True),
        session_calendar=_basic_calendar(),
    )
    snapshot = provider.fetch_snapshot(_query())
    assert snapshot.bars == ()
    assert snapshot.actual_start is None and snapshot.actual_end is None
    assert "NO_DATA" in snapshot.quality_flags


def test_yahoo_adapter_drops_only_today_trailing_incomplete_ohlc_rows() -> None:
    """Only exchange-today trailing NaN OHLC is dropped; history stays for normalize."""
    from app.market.yahoo import _drop_trailing_incomplete_ohlc_rows

    today = date(2024, 1, 4)
    index = pd.to_datetime(["2024-01-02", "2024-01-03", "2024-01-04"])
    trailing_today = pd.DataFrame(
        {
            "Open": [100.0, 101.0, float("nan")],
            "High": [110.0, 111.0, float("nan")],
            "Low": [99.0, 100.0, float("nan")],
            "Close": [105.0, 106.0, float("nan")],
            "Volume": [1000, 1200, 0],
        },
        index=index,
    )
    cleaned = _drop_trailing_incomplete_ohlc_rows(
        trailing_today,
        exchange_tz="Asia/Taipei",
        as_of=today,
    )
    assert len(cleaned) == 2
    assert float(cleaned.iloc[-1]["Close"]) == 106.0

    # Historical trailing incomplete must NOT be dropped (normalize rejects).
    hist = pd.DataFrame(
        {
            "Open": [100.0, 101.0, float("nan")],
            "High": [110.0, 111.0, float("nan")],
            "Low": [99.0, 100.0, float("nan")],
            "Close": [105.0, 106.0, float("nan")],
            "Volume": [1000, 1200, 0],
        },
        index=pd.to_datetime(["2020-01-02", "2020-01-03", "2020-01-06"]),
    )
    kept_hist = _drop_trailing_incomplete_ohlc_rows(
        hist,
        exchange_tz="Asia/Taipei",
        as_of=today,
    )
    assert len(kept_hist) == 3
    with pytest.raises(DomainError) as hist_err:
        normalize_bars_dataframe(kept_hist, ticker="2330.TW")
    assert hist_err.value.code == "DATA_QUALITY_ERROR"

    # Finished same-day bar with finite OHLC must be kept.
    complete_day = pd.DataFrame(
        {
            "Open": [100.0, 102.0],
            "High": [110.0, 112.0],
            "Low": [99.0, 101.0],
            "Close": [105.0, 108.0],
            "Volume": [1000, 1300],
        },
        index=pd.to_datetime(["2024-01-02", "2024-01-04"]),
    )
    assert (
        len(
            _drop_trailing_incomplete_ohlc_rows(
                complete_day,
                exchange_tz="Asia/Taipei",
                as_of=today,
            )
        )
        == 2
    )

    # Mid-history NaN must remain so normalize can still reject (no silent drop).
    mid_nan = pd.DataFrame(
        {
            "Open": [100.0, float("nan"), 102.0],
            "High": [110.0, float("nan"), 112.0],
            "Low": [99.0, float("nan"), 101.0],
            "Close": [105.0, float("nan"), 108.0],
            "Volume": [1000, 0, 1300],
        },
        index=index,
    )
    kept_mid = _drop_trailing_incomplete_ohlc_rows(
        mid_nan,
        exchange_tz="Asia/Taipei",
        as_of=today,
    )
    assert len(kept_mid) == 3
    assert pd.isna(kept_mid.iloc[1]["Close"])
    with pytest.raises(DomainError) as mid_err:
        normalize_bars_dataframe(kept_mid, ticker="2330.TW")
    assert mid_err.value.code == "DATA_QUALITY_ERROR"

    columns = pd.MultiIndex.from_tuples(
        [
            ("Open", "2330.TW"),
            ("High", "2330.TW"),
            ("Low", "2330.TW"),
            ("Close", "2330.TW"),
            ("Volume", "2330.TW"),
        ]
    )
    multi = pd.DataFrame(
        [
            [100.0, 110.0, 99.0, 105.0, 1000],
            [float("nan"), float("nan"), float("nan"), float("nan"), 0],
        ],
        index=pd.to_datetime(["2024-01-02", "2024-01-04"]),
    )
    multi.columns = columns
    cleaned_multi = _drop_trailing_incomplete_ohlc_rows(
        multi,
        exchange_tz="Asia/Taipei",
        as_of=today,
    )
    assert len(cleaned_multi) == 1


def test_normalize_supports_multiindex_with_ticker_level() -> None:
    index = pd.to_datetime(["2024-01-02", "2024-01-03"])
    columns = pd.MultiIndex.from_tuples(
        [
            ("Open", "2330.TW"),
            ("High", "2330.TW"),
            ("Low", "2330.TW"),
            ("Close", "2330.TW"),
            ("Volume", "2330.TW"),
        ]
    )
    frame = pd.DataFrame(
        [
            [100.0, 110.0, 99.0, 105.0, 1000],
            [101.0, 111.0, 100.0, 106.0, 1200],
        ],
        index=index,
    )
    frame.columns = columns

    bars = normalize_bars_dataframe(frame, ticker="2330.TW")
    assert bars[0].bar_idx == 0
    assert bars[1].bar_idx == 1
    assert bars[0].date == date(2024, 1, 2)


def test_normalize_rejects_duplicate_dates_nan_and_invalid_ohlc() -> None:
    dup_index = pd.to_datetime(["2024-01-02", "2024-01-02"])
    frame_dup = pd.DataFrame(
        {
            "Open": [100.0, 101.0],
            "High": [110.0, 111.0],
            "Low": [99.0, 100.0],
            "Close": [105.0, 106.0],
        },
        index=dup_index,
    )
    with pytest.raises(DomainError) as dup:
        normalize_bars_dataframe(frame_dup, ticker="2330.TW")
    assert dup.value.code == "DATA_QUALITY_ERROR"

    frame_nan = _df_basic()
    frame_nan.loc[frame_nan.index[0], "Open"] = float("nan")
    with pytest.raises(DomainError) as nan_err:
        normalize_bars_dataframe(frame_nan, ticker="2330.TW")
    assert nan_err.value.code == "DATA_QUALITY_ERROR"

    frame_bad = _df_basic()
    frame_bad.loc[frame_bad.index[0], "Low"] = 200.0
    with pytest.raises(DomainError) as bad_ohlc:
        normalize_bars_dataframe(frame_bad, ticker="2330.TW")
    assert bad_ohlc.value.code == "DATA_QUALITY_ERROR"


def test_snapshot_identity_payload_and_provider_path_consistent() -> None:
    """Serialization consistency check using SUT helpers (not independent oracle)."""
    provider = MarketDataProvider(
        lambda query: FetchResult(frame=_df_basic(), no_data_confirmed=False),
        session_calendar=_basic_calendar(),
    )
    snapshot = provider.fetch_snapshot(
        _query(),
        fetched_at=datetime(2026, 1, 1, 0, 0, tzinfo=UTC),
    )
    snapshot2 = provider.fetch_snapshot(
        _query(),
        fetched_at=datetime(2026, 1, 1, 2, 0, tzinfo=UTC),
    )
    assert snapshot.snapshot_id == snapshot2.snapshot_id


def test_snapshot_identity_golden_case_independent_oracle() -> None:
    """Independent golden case with manual canonical JSON and expected SHA-256."""
    frame = pd.DataFrame(
        {
            "Open": [100.0, 100.5],
            "High": [101.0, 101.5],
            "Low": [99.5, 100.0],
            "Close": [100.25, 101.25],
            "Volume": [123, 456.0],
        },
        index=pd.to_datetime(["2024-01-02", "2024-01-03"]),
    )
    provider = MarketDataProvider(
        lambda query: FetchResult(frame=frame, no_data_confirmed=False),
        session_calendar=_basic_calendar(),
    )
    snapshot = provider.fetch_snapshot(
        _query(),
        fetched_at=datetime(2026, 1, 1, 0, 0, tzinfo=UTC),
    )

    # Manual canonical payload: no normalize/build helper call.
    # SESSION_VALIDATED is part of analysis-ready identity semantics (D08).
    canonical_payload = {
        "adjustment_mode": "raw",
        "auto_adjust": False,
        "bars": [
            {
                "bar_idx": 0,
                "close": "100.25",
                "date": "2024-01-02",
                "high": "101",
                "low": "99.5",
                "open": "100",
                "volume": 123,
            },
            {
                "bar_idx": 1,
                "close": "101.25",
                "date": "2024-01-03",
                "high": "101.5",
                "low": "100",
                "open": "100.5",
                "volume": 456,
            },
        ],
        "currency": "TWD",
        "exchange_tz": "Asia/Taipei",
        "interval": "1d",
        "period": "1y",
        "provider": "yfinance",
        "quality_flags": ["GAP_UNKNOWN", "SESSION_VALIDATED"],
        "schema_version": "snapshot_identity_v1",
        "ticker": "2330.TW",
    }
    canonical_json = json.dumps(
        canonical_payload,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    )
    expected_hash = hashlib.sha256(canonical_json.encode("utf-8")).hexdigest()
    assert snapshot.snapshot_id == expected_hash


def test_snapshot_identity_changes_on_semantic_changes() -> None:
    provider = MarketDataProvider(
        lambda query: FetchResult(frame=_df_basic(), no_data_confirmed=False),
        session_calendar=_basic_calendar(),
    )
    base = provider.fetch_snapshot(_query(), fetched_at=datetime(2026, 1, 1, 0, 0, tzinfo=UTC))
    changed_query = provider.fetch_snapshot(
        MarketQuery(ticker="2330.TW", period="2y", interval="1d", auto_adjust=False),
        fetched_at=datetime(2026, 1, 1, 0, 0, tzinfo=UTC),
    )
    changed_data = MarketDataProvider(
        lambda query: FetchResult(
            frame=pd.DataFrame(
                {
                    "Open": [100.0, 101.0],
                    "High": [110.0, 112.0],
                    "Low": [99.0, 100.0],
                    "Close": [105.0, 106.0],
                    "Volume": [1000, 1200],
                },
                index=pd.to_datetime(["2024-01-02", "2024-01-03"]),
            ),
            no_data_confirmed=False,
        ),
        session_calendar=_basic_calendar(),
    ).fetch_snapshot(_query(), fetched_at=datetime(2026, 1, 1, 0, 0, tzinfo=UTC))
    changed_meta = MarketDataProvider(
        lambda query: FetchResult(frame=_df_basic(), no_data_confirmed=False),
        exchange_tz="UTC",
        session_calendar=_basic_calendar(),
    ).fetch_snapshot(_query(), fetched_at=datetime(2026, 1, 1, 0, 0, tzinfo=UTC))
    assert base.snapshot_id != changed_query.snapshot_id
    assert base.snapshot_id != changed_data.snapshot_id
    assert base.snapshot_id != changed_meta.snapshot_id


def test_snapshot_identity_decimal_equivalent_and_precision() -> None:
    bars_a = (Bar(date=date(2024, 1, 2), bar_idx=0, open=100.0, high=101.0, low=99.0, close=100.1),)
    bars_b = (
        Bar(
            date=date(2024, 1, 2),
            bar_idx=0,
            open=float(Decimal("100.0000")),
            high=float(Decimal("101.000")),
            low=float(Decimal("99.00000")),
            close=float(Decimal("100.1000")),
        ),
    )
    payload_a = {
        "schema_version": "snapshot_identity_v1",
        "provider": "yfinance",
        "ticker": "2330.TW",
        "period": "1y",
        "interval": "1d",
        "adjustment_mode": "raw",
        "auto_adjust": False,
        "exchange_tz": "Asia/Taipei",
        "currency": "TWD",
        "bars": [
            {
                "date": bars_a[0].date.isoformat(),
                "bar_idx": bars_a[0].bar_idx,
                "open": "100",
                "high": "101",
                "low": "99",
                "close": "100.1",
                "volume": None,
            }
        ],
        "quality_flags": [],
    }
    payload_b = {
        **payload_a,
        "bars": [
            {
                "date": bars_b[0].date.isoformat(),
                "bar_idx": bars_b[0].bar_idx,
                "open": "100",
                "high": "101",
                "low": "99",
                "close": "100.1",
                "volume": None,
            }
        ],
    }
    assert build_snapshot_id(payload_a) == build_snapshot_id(payload_b)

    payload_high_precision = {
        **payload_a,
        "bars": [
            {
                "date": "2024-01-02",
                "bar_idx": 0,
                "open": "100.000000000000000001",
                "high": "101",
                "low": "99",
                "close": "100.1",
                "volume": None,
            }
        ],
    }
    assert build_snapshot_id(payload_a) != build_snapshot_id(payload_high_precision)


def test_snapshot_identity_quality_flags_semantics_and_input_order() -> None:
    ordered = {
        "schema_version": "snapshot_identity_v1",
        "provider": "yfinance",
        "ticker": "2330.TW",
        "period": "1y",
        "interval": "1d",
        "adjustment_mode": "raw",
        "auto_adjust": False,
        "exchange_tz": "Asia/Taipei",
        "currency": "TWD",
        "bars": [],
        "quality_flags": ["NO_DATA"],
    }
    reordered = {
        "quality_flags": ["NO_DATA"],
        "bars": [],
        "currency": "TWD",
        "exchange_tz": "Asia/Taipei",
        "auto_adjust": False,
        "adjustment_mode": "raw",
        "interval": "1d",
        "period": "1y",
        "ticker": "2330.TW",
        "provider": "yfinance",
        "schema_version": "snapshot_identity_v1",
    }
    changed_flags = {**ordered, "quality_flags": []}
    assert build_snapshot_id(ordered) == build_snapshot_id(reordered)
    assert build_snapshot_id(ordered) != build_snapshot_id(changed_flags)


def test_normalize_volume_contract() -> None:
    index = pd.to_datetime(["2024-01-02"])
    base = {"Open": [100.0], "High": [110.0], "Low": [99.0], "Close": [105.0], "Volume": [1000]}

    assert (
        normalize_bars_dataframe(pd.DataFrame(base, index=index), ticker="2330.TW")[0].volume
        == 1000
    )
    assert (
        normalize_bars_dataframe(
            pd.DataFrame({**base, "Volume": [123.0]}, index=index), ticker="2330.TW"
        )[0].volume
        == 123
    )
    assert (
        normalize_bars_dataframe(
            pd.DataFrame({**base, "Volume": [pd.NA]}, index=index), ticker="2330.TW"
        )[0].volume
        is None
    )

    for bad_volume in (123.9, -0.9, -1, float("inf"), float("-inf"), True):
        with pytest.raises(DomainError) as excinfo:
            normalize_bars_dataframe(
                pd.DataFrame({**base, "Volume": [bad_volume]}, index=index),
                ticker="2330.TW",
            )
        assert excinfo.value.code == "DATA_QUALITY_ERROR"


def test_normalize_volume_large_integer_boundary() -> None:
    index = pd.to_datetime(["2024-01-02"])
    huge = 9_007_199_254_740_991  # 2^53 - 1
    frame = pd.DataFrame(
        {
            "Open": [100.0],
            "High": [110.0],
            "Low": [99.0],
            "Close": [105.0],
            "Volume": [huge],
        },
        index=index,
    )
    bars = normalize_bars_dataframe(frame, ticker="2330.TW")
    assert bars[0].volume == huge


def test_yahoo_adapter_timeout_and_network_mapping(monkeypatch: pytest.MonkeyPatch) -> None:
    import yfinance as yf

    provider = _new_yahoo_provider()

    def raise_timeout(*args: object, **kwargs: object) -> pd.DataFrame:
        raise curl_exc.Timeout("curl timeout")

    monkeypatch.setattr(yf, "download", raise_timeout)
    with pytest.raises(DomainError) as timeout_err:
        provider.fetch_snapshot(_query())
    assert timeout_err.value.code == "TIMEOUT"
    assert timeout_err.value.retryable is True
    assert timeout_err.value.__cause__ is not None

    def raise_network(*args: object, **kwargs: object) -> pd.DataFrame:
        raise requests.exceptions.ConnectionError("network down")

    monkeypatch.setattr(yf, "download", raise_network)
    with pytest.raises(DomainError) as network_err:
        provider.fetch_snapshot(_query())
    assert network_err.value.code == "NETWORK_ERROR"

    def raise_builtin_connection(*args: object, **kwargs: object) -> pd.DataFrame:
        raise ConnectionError("builtin connection")

    monkeypatch.setattr(yf, "download", raise_builtin_connection)
    with pytest.raises(DomainError) as builtin_conn:
        provider.fetch_snapshot(_query())
    assert builtin_conn.value.code == "NETWORK_ERROR"

    assert network_err.value.retryable is True
    assert network_err.value.__cause__ is not None

    def raise_request_exception(*args: object, **kwargs: object) -> pd.DataFrame:
        raise requests.exceptions.RequestException("non-network-base-exception")

    monkeypatch.setattr(yf, "download", raise_request_exception)
    with pytest.raises(DomainError) as req_err:
        provider.fetch_snapshot(_query())
    assert req_err.value.code == "PROVIDER_UNAVAILABLE"


def test_yahoo_adapter_builtin_error_and_domain_passthrough(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import yfinance as yf

    provider = _new_yahoo_provider()

    def raise_builtin_timeout(*args: object, **kwargs: object) -> pd.DataFrame:
        raise TimeoutError("builtin timeout")

    monkeypatch.setattr(yf, "download", raise_builtin_timeout)
    with pytest.raises(DomainError) as timeout_err:
        provider.fetch_snapshot(_query())
    assert timeout_err.value.code == "TIMEOUT"

    custom = DomainError(
        code="PROVIDER_UNAVAILABLE",
        message="pre-classified",
        affected=("provider",),
        retryable=True,
    )

    def raise_domain(*args: object, **kwargs: object) -> pd.DataFrame:
        raise custom

    monkeypatch.setattr(yf, "download", raise_domain)
    with pytest.raises(DomainError) as passthrough:
        provider.fetch_snapshot(_query())
    assert passthrough.value is custom


def test_yahoo_adapter_passes_owner_approved_query_contract(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import yfinance as yf

    from app.market.yahoo import YahooFinanceAdapter

    captured: dict[str, object] = {}

    def fake_download(*args: object, **kwargs: object) -> pd.DataFrame:
        captured["kwargs"] = kwargs
        return pd.DataFrame()

    monkeypatch.setattr(yf, "download", fake_download)
    adapter = YahooFinanceAdapter()
    query = MarketQuery(ticker="2330.TW", period="3y", interval="1d", auto_adjust=False)
    result = adapter.fetch(query)
    assert isinstance(result.frame, pd.DataFrame)
    assert result.no_data_confirmed is False
    kwargs = captured["kwargs"]
    assert kwargs["period"] == "3y"
    assert kwargs["interval"] == "1d"
    assert kwargs["auto_adjust"] is False


@pytest.mark.parametrize("adapter_kind", ["object", "callable"])
@pytest.mark.parametrize(
    ("raised", "expected_code", "expected_retryable"),
    [
        (TimeoutError("timeout"), "TIMEOUT", True),
        (ConnectionError("connection"), "NETWORK_ERROR", True),
        (RuntimeError("boom"), "ADAPTER_ERROR", False),
    ],
)
def test_provider_boundary_maps_adapter_exceptions(
    adapter_kind: str,
    raised: BaseException,
    expected_code: str,
    expected_retryable: bool,
) -> None:
    adapter = (
        _ObjectAdapter(raised) if adapter_kind == "object" else _callable_adapter_factory(raised)
    )
    provider = MarketDataProvider(adapter, session_calendar=_basic_calendar())
    with pytest.raises(DomainError) as excinfo:
        provider.fetch_snapshot(_query())
    assert excinfo.value.code == expected_code
    assert excinfo.value.retryable is expected_retryable
    assert excinfo.value.__cause__ is raised


@pytest.mark.parametrize("adapter_kind", ["object", "callable"])
def test_provider_boundary_domain_error_passthrough(adapter_kind: str) -> None:
    original = DomainError(
        code="PROVIDER_UNAVAILABLE",
        message="already-classified",
        affected=("provider",),
        retryable=True,
    )
    adapter = (
        _ObjectAdapter(original)
        if adapter_kind == "object"
        else _callable_adapter_factory(original)
    )
    provider = MarketDataProvider(adapter, session_calendar=_basic_calendar())
    with pytest.raises(DomainError) as excinfo:
        provider.fetch_snapshot(_query())
    assert excinfo.value is original


@pytest.mark.parametrize("adapter_kind", ["object", "callable"])
@pytest.mark.parametrize("raised", [KeyboardInterrupt(), SystemExit(2)])
def test_provider_boundary_does_not_catch_base_exception(
    adapter_kind: str,
    raised: BaseException,
) -> None:
    adapter = (
        _ObjectAdapter(raised) if adapter_kind == "object" else _callable_adapter_factory(raised)
    )
    provider = MarketDataProvider(adapter, session_calendar=_basic_calendar())
    with pytest.raises(type(raised)):
        provider.fetch_snapshot(_query())


def _session_frame_with_holiday_phantom() -> pd.DataFrame:
    """Synthetic frame: Fri trading, holiday phantom, next trading (SYNTHETIC)."""
    index = pd.to_datetime(["2026-10-22", "2026-10-23", "2026-10-27"])
    return pd.DataFrame(
        {
            "Open": [100.0, 100.0, 101.0],
            "High": [101.0, 100.0, 102.0],
            "Low": [99.0, 100.0, 100.5],
            "Close": [100.5, 100.0, 101.5],
            "Volume": [1000, 0, 1100],
        },
        index=index,
    )


def _synthetic_tw_calendar() -> LookupTradingSessionCalendar:
    # SYNTHETIC calendar evidence for unit tests (not a full exchange feed).
    return LookupTradingSessionCalendar(
        non_trading_days={
            date(2026, 10, 23): "NATIONAL_HOLIDAY_SYNTHETIC",
            date(2026, 10, 8): "TYPHOON_CLOSURE_SYNTHETIC",
        },
        source_id="SYNTHETIC_UNIT_TEST_CALENDAR",
        assume_unlisted_weekdays_trading=True,
    )


def test_session_filter_keeps_trading_days_and_excludes_weekend_holiday_typhoon() -> None:
    from app.market.session import apply_session_filter

    index = pd.to_datetime(
        [
            "2026-10-07",  # Wed trading
            "2026-10-08",  # Thu typhoon synthetic
            "2026-10-10",  # Sat weekend
            "2026-10-11",  # Sun weekend
            "2026-10-13",  # Tue trading
        ]
    )
    frame = pd.DataFrame(
        {
            "Open": [10.0, 10.0, 10.0, 10.0, 11.0],
            "High": [11.0, 10.0, 10.0, 10.0, 12.0],
            "Low": [9.0, 10.0, 10.0, 10.0, 10.5],
            "Close": [10.5, 10.0, 10.0, 10.0, 11.5],
            "Volume": [100, 0, 0, 0, 120],
        },
        index=index,
    )
    bars = normalize_bars_dataframe(frame, ticker="2330.TW")
    filtered, report, flags = apply_session_filter(
        bars,
        ticker="2330.TW",
        calendar=_synthetic_tw_calendar(),
        require_complete=True,
    )
    assert [b.date for b in filtered] == [date(2026, 10, 7), date(2026, 10, 13)]
    assert [b.bar_idx for b in filtered] == [0, 1]
    assert report.raw_bar_count == 5
    assert report.effective_bar_count == 2
    assert {e.bar_date for e in report.excluded} == {
        date(2026, 10, 8),
        date(2026, 10, 10),
        date(2026, 10, 11),
    }
    assert "NON_TRADING_BAR_EXCLUDED" in flags


def test_session_filter_excludes_flat_holiday_bar_but_keeps_valid_flat_and_zero_volume() -> None:
    from app.market.session import apply_session_filter

    index = pd.to_datetime(["2026-10-22", "2026-10-23", "2026-10-27"])
    frame = pd.DataFrame(
        {
            "Open": [100.0, 100.0, 100.0],
            "High": [100.0, 100.0, 100.0],
            "Low": [100.0, 100.0, 100.0],
            "Close": [100.0, 100.0, 100.0],
            "Volume": [0, 0, 0],
        },
        index=index,
    )
    bars = normalize_bars_dataframe(frame, ticker="2330.TW")
    filtered, report, _flags = apply_session_filter(
        bars,
        ticker="2330.TW",
        calendar=_synthetic_tw_calendar(),
    )
    assert [b.date for b in filtered] == [date(2026, 10, 22), date(2026, 10, 27)]
    assert all(b.volume == 0 for b in filtered)
    assert all(b.open == b.high == b.low == b.close for b in filtered)
    assert report.excluded[0].bar_date == date(2026, 10, 23)
    assert report.excluded[0].reason == "NATIONAL_HOLIDAY_SYNTHETIC"


def test_session_filter_does_not_invent_missing_trading_bars() -> None:
    from app.market.session import apply_session_filter

    bars = normalize_bars_dataframe(_df_basic(), ticker="2330.TW")
    filtered, report, flags = apply_session_filter(
        bars,
        ticker="2330.TW",
        calendar=_synthetic_tw_calendar(),
    )
    assert len(filtered) == 2
    assert report.excluded == ()
    assert flags == ()
    assert [b.date for b in filtered] == [date(2024, 1, 2), date(2024, 1, 3)]


def test_session_filter_rejects_unknown_weekday_when_calendar_incomplete() -> None:
    from app.market.session import LookupTradingSessionCalendar, apply_session_filter

    calendar = LookupTradingSessionCalendar(
        non_trading_days={},
        source_id="INCOMPLETE_SYNTHETIC",
        assume_unlisted_weekdays_trading=False,
    )
    bars = normalize_bars_dataframe(_df_basic(), ticker="2330.TW")
    with pytest.raises(DomainError, match="cannot confirm") as excinfo:
        apply_session_filter(bars, ticker="2330.TW", calendar=calendar, require_complete=True)
    assert excinfo.value.code == "DATA_QUALITY_ERROR"


def _phantom_adapter(_query_obj: MarketQuery) -> FetchResult:
    return FetchResult(_session_frame_with_holiday_phantom(), False)


def test_analysis_ready_fetch_requires_session_calendar() -> None:
    """Analysis-ready public entry must not succeed without a trusted calendar."""
    provider = MarketDataProvider(_phantom_adapter)
    with pytest.raises(DomainError, match="analysis-ready") as excinfo:
        provider.fetch_snapshot(_query(), fetched_at=datetime(2026, 1, 1, tzinfo=UTC))
    assert excinfo.value.code == "INVALID_QUERY"
    assert "session_calendar" in excinfo.value.affected


def _phantom_covered_calendar() -> CoveredTradingDaysCalendar:
    return calendar_from_official_trading_days(
        [date(2026, 10, 22), date(2026, 10, 27)],
        source_id="SYNTHETIC_PHANTOM_COVERED",
        coverage_start=date(2026, 10, 22),
        coverage_end=date(2026, 10, 27),
    )


def test_provider_with_calendar_excludes_holiday_phantom_and_renumbers() -> None:
    provider = MarketDataProvider(
        _phantom_adapter,
        session_calendar=_phantom_covered_calendar(),
    )
    snapshot = provider.fetch_snapshot(_query(), fetched_at=datetime(2026, 1, 1, tzinfo=UTC))
    assert [b.date for b in snapshot.bars] == [date(2026, 10, 22), date(2026, 10, 27)]
    assert [b.bar_idx for b in snapshot.bars] == [0, 1]
    assert snapshot.actual_start == date(2026, 10, 22)
    assert snapshot.actual_end == date(2026, 10, 27)
    assert "NON_TRADING_BAR_EXCLUDED" in snapshot.quality_flags
    assert "GAP_UNKNOWN" in snapshot.quality_flags
    assert "SESSION_VALIDATED" in snapshot.quality_flags
    require_analysis_ready_snapshot(snapshot)
    report = provider.last_session_filter_report
    assert report is not None
    assert report.raw_bar_count == 3
    assert report.effective_bar_count == 2
    assert report.excluded[0].bar_date == date(2026, 10, 23)
    assert report.snapshot_id == snapshot.snapshot_id


def test_diagnostic_fetch_without_calendar_is_marked_unvalidated() -> None:
    provider = MarketDataProvider(_phantom_adapter)
    snapshot = provider.fetch_snapshot(
        _query(),
        fetched_at=datetime(2026, 1, 1, tzinfo=UTC),
        purpose="diagnostic",
    )
    assert date(2026, 10, 23) in {b.date for b in snapshot.bars}
    assert "DIAGNOSTIC_ONLY" in snapshot.quality_flags
    assert "SESSION_UNVALIDATED" in snapshot.quality_flags
    assert "SESSION_VALIDATED" not in snapshot.quality_flags
    with pytest.raises(DomainError, match="analysis-ready"):
        require_analysis_ready_snapshot(snapshot)


def test_unknown_session_day_outside_coverage_is_rejected_for_analysis() -> None:
    calendar = calendar_from_official_trading_days(
        [date(2026, 10, 22)],
        source_id="SYNTHETIC_NARROW_COVERAGE",
        coverage_start=date(2026, 10, 22),
        coverage_end=date(2026, 10, 22),
    )
    provider = MarketDataProvider(_phantom_adapter, session_calendar=calendar)
    with pytest.raises(DomainError, match="cannot confirm") as excinfo:
        provider.fetch_snapshot(_query(), fetched_at=datetime(2026, 1, 1, tzinfo=UTC))
    assert excinfo.value.code == "DATA_QUALITY_ERROR"


def test_provider_session_filter_changes_snapshot_identity() -> None:
    diagnostic = MarketDataProvider(_phantom_adapter).fetch_snapshot(
        _query(),
        fetched_at=datetime(2026, 1, 1, tzinfo=UTC),
        purpose="diagnostic",
    )
    with_cal = MarketDataProvider(
        _phantom_adapter,
        session_calendar=_phantom_covered_calendar(),
    ).fetch_snapshot(_query(), fetched_at=datetime(2026, 1, 1, tzinfo=UTC))
    assert diagnostic.snapshot_id != with_cal.snapshot_id
    again = MarketDataProvider(
        _phantom_adapter,
        session_calendar=_phantom_covered_calendar(),
    ).fetch_snapshot(_query(), fetched_at=datetime(2026, 2, 1, tzinfo=UTC))
    assert again.snapshot_id == with_cal.snapshot_id
