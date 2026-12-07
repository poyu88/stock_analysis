"""Graph click resolution for N4/N5 (SPEC §9.1.3)."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from typing import Any, Literal

from app.domain.models import Pivot, PivotType

TraceKind = Literal["ohlc", "zz_effective", "zz_auto", "le_reference", "unknown"]

# Exact schemas written by kline factory (list-shaped clickData defense only).
_BAR_CUSTOMDATA_KEYS: tuple[str, ...] = (
    "target",
    "session_id",
    "revision",
    "snapshot_id",
    "date",
    "bar_idx",
)
_PIVOT_CUSTOMDATA_KEYS: tuple[str, ...] = (
    "target",
    "session_id",
    "revision",
    "snapshot_id",
    "date",
    "bar_idx",
    "series_id",
    "pivot_id",
    "pivot_type",
    "source",
    "status",
    "lock_label",
)


@dataclass(frozen=True)
class ClickResolution:
    """Normalized click intent after layer / ambiguity checks."""

    status: Literal["ok", "reject", "ambiguous"]
    code: str
    message: str
    date: date | None = None
    bar_idx: int | None = None
    pivot_id: str | None = None
    pivot_type: PivotType | None = None
    candidates: tuple[Pivot, ...] = ()
    layer: TraceKind = "unknown"


def _parse_date(value: object) -> date | None:
    if isinstance(value, date) and not isinstance(value, type(None)):
        return value
    if isinstance(value, str) and value:
        return date.fromisoformat(value[:10])
    return None


def _as_mapping(payload: object) -> dict[str, Any]:
    """Normalize click customdata; accept dict or exact-length list schemas only."""
    if isinstance(payload, dict):
        return payload
    if isinstance(payload, (list, tuple)):
        if len(payload) == len(_PIVOT_CUSTOMDATA_KEYS):
            return dict(zip(_PIVOT_CUSTOMDATA_KEYS, payload, strict=True))
        if len(payload) == len(_BAR_CUSTOMDATA_KEYS):
            return dict(zip(_BAR_CUSTOMDATA_KEYS, payload, strict=True))
    return {}


def classify_trace(curve_number: int, figure: dict[str, Any] | None) -> TraceKind:
    """Map Plotly curveNumber to named layer kind.

    Prefers ``meta.layer`` (machine id) so Owner-facing legend labels may be
    Traditional Chinese without breaking N4 identity.
    """
    if figure is None:
        return "unknown"
    data = figure.get("data")
    if not isinstance(data, list) or curve_number < 0 or curve_number >= len(data):
        return "unknown"
    trace = data[curve_number]
    if not isinstance(trace, dict):
        return "unknown"
    meta = trace.get("meta")
    layer = ""
    if isinstance(meta, dict):
        layer = str(meta.get("layer") or "")
    if not layer:
        layer = str(trace.get("name") or "")
    if layer in {"ohlc", "K線"}:
        return "ohlc"
    if layer in {"zz_effective", "ZZ 有效（可編輯）"}:
        return "zz_effective"
    if layer in {"zz_auto", "ZZ AUTO（唯讀）"}:
        return "zz_auto"
    if layer in {"le_reference", "LE 參考（唯讀）"}:
        return "le_reference"
    return "unknown"


def resolve_graph_click(
    *,
    customdata: object,
    curve_number: int,
    figure: dict[str, Any] | None,
    effective_pivots: tuple[Pivot, ...],
    expected_session_id: str,
    expected_revision: int,
) -> ClickResolution:
    """Resolve a Dash Graph clickData point under N4/N5 rules.

    Overlay hits (LE/ZZ AUTO) resolve to ``BAR_CANDIDATE`` (date/bar only) so
    ADD can use Snapshot OHLC on the ZZ series. Effective pivot identity is
    returned only for ``zz_effective`` hits.
    """
    payload = _as_mapping(customdata)
    session_id = payload.get("session_id")
    revision = payload.get("revision")
    if session_id != expected_session_id:
        return ClickResolution(
            status="reject",
            code="SESSION_MISMATCH",
            message="click session_id does not match committed session",
        )
    if revision != expected_revision:
        return ClickResolution(
            status="reject",
            code="STALE_REVISION",
            message="click revision does not match committed revision",
        )

    layer = classify_trace(curve_number, figure)
    day = _parse_date(payload.get("date"))
    bar_idx_raw = payload.get("bar_idx")
    bar_idx = int(bar_idx_raw) if isinstance(bar_idx_raw, int) else None
    target = str(payload.get("target") or "")

    if layer in {"zz_auto", "le_reference"}:
        if day is None or bar_idx is None:
            return ClickResolution(
                status="reject",
                code="INVALID_CLICK",
                message="overlay click missing date/bar_idx",
                layer=layer,
            )
        return ClickResolution(
            status="ok",
            code="BAR_CANDIDATE",
            message="overlay hit resolved to trading bar candidate",
            date=day,
            bar_idx=bar_idx,
            layer=layer,
        )

    if layer == "ohlc" or target == "bar":
        if day is None or bar_idx is None:
            return ClickResolution(
                status="reject",
                code="INVALID_CLICK",
                message="bar click missing date/bar_idx",
                layer=layer if layer != "unknown" else "ohlc",
            )
        return ClickResolution(
            status="ok",
            code="BAR",
            message="bar selected",
            date=day,
            bar_idx=bar_idx,
            layer="ohlc",
        )

    if layer == "zz_effective" or target == "pivot":
        pivot_id = payload.get("pivot_id")
        pivot_type_raw = payload.get("pivot_type")
        pivot_type: PivotType | None = None
        if isinstance(pivot_type_raw, str) and pivot_type_raw in {"HIGH", "LOW"}:
            pivot_type = PivotType(pivot_type_raw)
        if isinstance(pivot_id, str) and pivot_id:
            match = next((p for p in effective_pivots if p.pivot_id == pivot_id), None)
            if match is not None:
                return ClickResolution(
                    status="ok",
                    code="PIVOT",
                    message="effective pivot selected",
                    date=match.date,
                    bar_idx=match.bar_idx,
                    pivot_id=match.pivot_id,
                    pivot_type=match.type,
                    layer="zz_effective",
                )
        if day is not None:
            same_bar = tuple(p for p in effective_pivots if p.date == day)
            if len(same_bar) == 1:
                only = same_bar[0]
                return ClickResolution(
                    status="ok",
                    code="PIVOT",
                    message="unique same-bar effective pivot",
                    date=only.date,
                    bar_idx=only.bar_idx,
                    pivot_id=only.pivot_id,
                    pivot_type=only.type,
                    layer="zz_effective",
                )
            if len(same_bar) > 1:
                if pivot_type is not None:
                    typed = tuple(p for p in same_bar if p.type is pivot_type)
                    if len(typed) == 1:
                        only = typed[0]
                        return ClickResolution(
                            status="ok",
                            code="PIVOT",
                            message="disambiguated same-bar pivot by type",
                            date=only.date,
                            bar_idx=only.bar_idx,
                            pivot_id=only.pivot_id,
                            pivot_type=only.type,
                            layer="zz_effective",
                        )
                return ClickResolution(
                    status="ambiguous",
                    code="SAME_BAR_AMBIGUOUS",
                    message="same-bar dual pivots require explicit choice (N5)",
                    date=day,
                    bar_idx=bar_idx,
                    candidates=same_bar,
                    layer="zz_effective",
                )
            # Effective layer miss but date known → ADD may still use bar.
            if bar_idx is not None:
                return ClickResolution(
                    status="ok",
                    code="BAR_CANDIDATE",
                    message="effective layer date without pivot match",
                    date=day,
                    bar_idx=bar_idx,
                    layer="zz_effective",
                )
        return ClickResolution(
            status="reject",
            code="PIVOT_NOT_FOUND",
            message="effective pivot could not be resolved",
            layer="zz_effective",
        )

    return ClickResolution(
        status="reject",
        code="LAYER_NOT_EDITABLE",
        message="click layer is not editable (N4)",
        layer=layer,
    )
