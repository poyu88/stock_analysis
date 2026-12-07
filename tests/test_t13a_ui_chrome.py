"""T13-A-1 UI chrome: Traditional Chinese labels and period display (no contract change)."""

from __future__ import annotations

from typing import Any

from app.ui.callbacks import _mode_panel, _mode_text, _pivot_table, _state_text
from app.ui.create_app import create_app
from app.ui.layout import build_layout


def _walk(node: Any) -> list[Any]:
    found = [node]
    children = getattr(node, "children", None)
    if children is None and isinstance(node, dict):
        children = node.get("children")
    if children is None:
        return found
    if not isinstance(children, (list, tuple)):
        children = [children]
    for child in children:
        found.extend(_walk(child))
    return found


def _by_id(nodes: list[Any], component_id: str) -> Any:
    for node in nodes:
        node_id = getattr(node, "id", None)
        if node_id is None and isinstance(node, dict):
            node_id = node.get("id")
        if node_id == component_id:
            return node
    raise AssertionError(f"component id not found: {component_id}")


def test_period_dropdown_labels_use_uppercase_units_values_unchanged() -> None:
    nodes = _walk(build_layout())
    dropdown = _by_id(nodes, "period-dropdown")
    options = dropdown.options
    assert [(o["label"], o["value"]) for o in options] == [
        ("6M", "6mo"),
        ("1Y", "1y"),
        ("2Y", "2y"),
        ("3Y", "3y"),
    ]
    assert dropdown.value == "1y"


def test_query_row_contains_ticker_period_zz_le_and_load() -> None:
    nodes = _walk(build_layout())
    query = next(
        n
        for n in nodes
        if getattr(n, "className", None) == "sa-query"
        or (isinstance(n, dict) and n.get("className") == "sa-query")
    )
    query_nodes = _walk(query)
    ids = [getattr(n, "id", None) if not isinstance(n, dict) else n.get("id") for n in query_nodes]
    for required in (
        "ticker-input",
        "period-dropdown",
        "threshold-input",
        "le-window-input",
        "load-btn",
    ):
        assert required in ids


def test_layout_buttons_and_headings_are_traditional_chinese() -> None:
    nodes = _walk(build_layout())
    texts = []
    for node in nodes:
        children = getattr(node, "children", None)
        if isinstance(children, str):
            texts.append(children)
        placeholder = getattr(node, "placeholder", None)
        if isinstance(placeholder, str):
            texts.append(placeholder)
    joined = " | ".join(texts)
    for expected in (
        "股票代號",
        "期間",
        "%ZZ",
        "LE",
        "載入",
        "復原",
        "重設",
        "重新分析",
        "匯出 CSV",
        "有效極點",
        "鎖定",
        "解鎖",
        "雙極新增",
        "確認",
        "取消",
    ):
        assert expected in joined, expected
    assert "Load" not in joined
    assert "Export CSV" not in joined
    assert "Effective pivots" not in joined


def test_status_and_mode_bars_use_traditional_chinese_labels() -> None:
    from app.application.controller import AnalysisController

    ctrl = AnalysisController()
    state = _state_text(ctrl)
    mode = _mode_text(ctrl)
    panel = str(_mode_panel(ctrl))
    assert "工作階段" in state
    assert "修訂" in state
    assert "編輯" in mode
    assert "一般模式" in panel
    assert "快捷鍵" not in panel
    table = _pivot_table(ctrl, selected_pivot_id="")
    assert "尚無極點" in str(table)


def test_pivot_panel_has_fixed_height_and_vertical_scroll() -> None:
    nodes = _walk(build_layout())
    panel = _by_id(nodes, "pivot-table-panel")
    style = getattr(panel, "style", None) or {}
    assert style.get("overflowY") == "auto"
    max_h = style.get("maxHeight") or style.get("height")
    assert max_h is not None
    assert str(max_h).endswith("vh") or str(max_h).endswith("px")
    inner_ids = [
        getattr(n, "id", None) if not isinstance(n, dict) else n.get("id") for n in _walk(panel)
    ]
    assert "pivot-table" in inner_ids


def test_create_app_layout_still_builds() -> None:
    app = create_app()
    assert app.layout is not None
