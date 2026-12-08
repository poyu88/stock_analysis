"""Traditional Chinese user-facing messages for T13-A GUI (engine text stays in logs)."""

from __future__ import annotations

from datetime import date
from typing import Any

from app.domain.models import MarketSnapshot, PivotType


def pivot_type_zh(pivot_type: str | PivotType) -> str:
    """Return Traditional Chinese label for HIGH/LOW."""
    value = pivot_type.value if isinstance(pivot_type, PivotType) else str(pivot_type)
    if value == "HIGH":
        return "高點"
    if value == "LOW":
        return "低點"
    return value


def format_blocked_fill_points_zh(
    snapshot: MarketSnapshot | None,
    keys: tuple[str, ...] | list[str],
) -> str:
    """Describe blocked fill extrema for Owner confirmation (no raw keys)."""
    bars = {bar.date.isoformat(): bar for bar in snapshot.bars} if snapshot is not None else {}
    parts: list[str] = []
    for key in keys:
        pieces = str(key).split("|")
        day_s = pieces[-2] if len(pieces) >= 2 else "?"
        typ = pieces[-1] if pieces else "?"
        bar = bars.get(day_s)
        type_zh = pivot_type_zh(typ)
        if bar is None:
            parts.append(f"{day_s} {type_zh}")
            continue
        price = bar.high if typ == "HIGH" else bar.low
        parts.append(f"{day_s} {type_zh}（價格 {price:g}）")
    return "、".join(parts)


def fill_permission_body_zh(
    *,
    snapshot: MarketSnapshot | None,
    add_date: date,
    add_type: PivotType,
    allow_fill_keys: tuple[str, ...] | list[str],
) -> str:
    """Build Fill Permission modal body in Traditional Chinese."""
    points = format_blocked_fill_points_zh(snapshot, allow_fill_keys)
    add_label = f"{add_date.isoformat()} {pivot_type_zh(add_type)}"
    return (
        f"要新增 {add_label}，需同時補回先前刪除過的必要轉折：{points}。"
        "按「確認」將一次完成新增與補點；按「取消」則維持現狀、不做任何變更。"
    )


def selected_pivot_label_zh(
    *,
    day: str,
    pivot_type: str,
    price: float,
    locked: bool,
) -> str:
    """Human-readable selected pivot summary (no pivot_id)."""
    lock = "已鎖定" if locked else "未鎖定"
    return f"{day} {pivot_type_zh(pivot_type)} {price:g}（{lock}）"


def feedback_text_zh(
    *,
    status: str,
    code: str,
    message: str,
    context: dict[str, Any] | None = None,
) -> str | None:
    """Map stable codes to concise Traditional Chinese; None = caller fallback."""
    del context  # reserved for richer templates
    catalog: dict[str, str] = {
        "OK": "就緒。",
        "CSV_EXPORT": "CSV 已匯出。",
        "MODAL_CANCELLED": "已取消，狀態未變更。",
        "LAYER_NOT_EDITABLE": "此圖層無法用於目前操作，請改點 K 線、LE 參考、ZZ AUTO 或有效極點。",
        "SESSION_MISMATCH": "工作階段已變更，請重新載入後再操作。",
        "STALE_REVISION": "畫面資料已過期，請重新操作。",
        "MODAL_BLOCKS_MUTATION": "請先完成或取消確認視窗後再操作。",
        "REMOVE_REQUIRES_PIVOT": "刪除模式請點擊 ZZ 有效極點。",
        "LOCK_REQUIRES_PIVOT": "鎖定切換請點擊 ZZ 有效極點。",
        "TOMBSTONE_BLOCKS_FILL": (
            "需要補回先前刪除的轉折才能完成此新增。請在確認視窗檢視補點內容後選擇確認或取消。"
        ),
        "REMOVE_REQUIRES_SAME_PIVOT": (
            "無法刪除此轉折：它仍是區間真正極值，刪除後仍需在同一位置補回，因此未變更。"
        ),
        "PIVOT_LOCKED": "此轉折已鎖定，請先解鎖後再操作。",
        "ALTERNATION_CONFLICT": "此位置無法形成合法高低交替，變更未套用。",
        "PRICE_DIRECTION_CONFLICT": "相鄰轉折價格方向不合規，變更未套用。",
        "INVALID_ALLOW_FILL_KEYS": "補點許可與目前需求不符，變更未套用。請重新操作。",
        "DUPLICATE_COMMAND": "重複操作，狀態未變更。",
        "PIVOT_NOT_FOUND": "找不到對應轉折，請重新選定後再試。",
        "NETWORK_ERROR": "網路異常，請稍後重試。",
        "TIMEOUT": "連線逾時，請稍後重試。",
        "CHECKPOINT_REJECTED": "暫存損毀或不相容，已保留原檔；請重新載入股票開始新分析。",
        "CHECKPOINT_PRESERVE_FAILED": "無法保留異常暫存檔，未寫入新檔。",
        "CHECKPOINT_RESTORED": "已自暫存恢復工作階段。",
    }
    if code in catalog:
        return catalog[code]
    if status == "SUCCESS":
        return "操作成功。"
    if status == "NO_OP":
        return "無變更。"
    if status == "CONFLICT":
        return "條件不符，變更未套用。請調整後再試。"
    if status == "ERROR":
        return "操作未完成，請重試。"
    # Prefer existing Chinese engine copy when present.
    if any(ch in message for ch in ("已", "請", "無法", "成功", "取消", "就緒", "鎖定")):
        cleaned = message
        for token in ("blocked=", "TOMBSTONE_BLOCKS_FILL", "AUTO_FILL", "pivot_id"):
            cleaned = cleaned.replace(token, "")
        return cleaned.strip() or None
    return None
