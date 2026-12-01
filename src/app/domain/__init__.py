"""Domain layer: shared data contracts (M01 / T02).

Importing this package must not download market data or start UI servers.
"""

from __future__ import annotations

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
    EditResult,
    EditResultStatus,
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

__all__ = [
    "BAR_SCHEMA_FIELDS",
    "PIVOT_SCHEMA_FIELDS",
    "PNL_ROW_SCHEMA_FIELDS",
    "WAVE_ROW_SCHEMA_FIELDS",
    "AnalysisConfig",
    "AnalysisMethod",
    "Bar",
    "CostMethod",
    "CostPolicy",
    "DomainError",
    "EditCommand",
    "EditOperation",
    "EditResult",
    "EditResultStatus",
    "MarketQuery",
    "MarketSnapshot",
    "OpeningPosition",
    "OverrideRange",
    "Pivot",
    "PivotSource",
    "PivotStatus",
    "PivotType",
    "PnlRow",
    "Session",
    "Trade",
    "TradeSide",
    "WaveRow",
    "domain_from_json",
    "domain_to_json",
    "empty_schema_fields",
]
