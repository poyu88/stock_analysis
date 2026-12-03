# stock_analysis

台股技術分析與未實現損益系統（**獨立專案**）。

本專案採用 [Python Engineering Governance Template](https://github.com/poyu88/python-engineering-template) 作為工程治理母版（Template Inheritance），並以專案業務文件 Overlay。**不是** `trading_report` 的延伸功能。

| 項目 | 值 |
|---|---|
| Project | `stock_analysis` |
| Package version | `0.1.0.dev0`（T01 bootstrap） |
| Governance | [`STANDARDS_VERSION.md`](STANDARDS_VERSION.md) → `1.2.0-template`（Owner Final Acceptance；待 Merge／Closeout） |
| Template Commit | `0d854731875fd058874e884b0bc94b7561ef0fcb`（tag `v1.2.0` peeled；≠ Tag Object） |
| Python | **3.11** |
| Package manager | **uv** |

## 環境

```powershell
uv sync --locked --dev
```

## 正式品質檢查（逐項成熟工具；不聚合）

```powershell
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked mypy
uv run --locked pytest
```

每項檢查須獨立記錄 Command、Exit Code、輸出摘要與工程四態（`PASS`｜`FAIL`｜`PENDING`｜`N/A`）。
**不提供**自訂 Quality Gate／Overall PASS 聚合器。

## 啟動契約

- `import app`：**不得**下載行情、啟動 Dash、讀寫正式資料。
- `python -m app`：僅輸出 bootstrap 狀態；不啟動業務 UI。
- 業務依賴（pandas／yfinance／plotly／dash 等）於後續授權任務再新增。

## 文件地圖

| 文件 | 職責 |
|---|---|
| [`AGENTS.md`](AGENTS.md) | Agent 入口與核心禁令 |
| [`docs/prd/PRD.md`](docs/prd/PRD.md) | 產品需求（DRAFT） |
| [`docs/spec/SPEC.md`](docs/spec/SPEC.md) | 技術契約（DRAFT） |
| [`docs/tasks/TASK_PLAN.md`](docs/tasks/TASK_PLAN.md) | 任務拆解 T01–T17 |
| [`docs/DEVELOPMENT_WORKFLOW.md`](docs/DEVELOPMENT_WORKFLOW.md) | 流程／權限／CR／UAT／Merge |
| [`docs/CODING_STANDARDS.md`](docs/CODING_STANDARDS.md) | 風格／Ruff／Mypy／Coverage |
| [`docs/AGENT_INTEGRITY.md`](docs/AGENT_INTEGRITY.md) | 驗收誠信／四態 |
| [`docs/VERIFICATION_PENDING.md`](docs/VERIFICATION_PENDING.md) | 本案待驗證事項 |
| [`docs/audit/TEMPLATE_ADOPTION.md`](docs/audit/TEMPLATE_ADOPTION.md) | 母版導入與差異 |
| [`README_ADOPTION.md`](README_ADOPTION.md) | Overlay 導入指引（不覆寫本 README） |

## 原型參考

唯讀副本：`input/reference/stock_python_test_20261125.py`（gitignore；SHA 見 [`docs/audit/SOURCE_AUDIT.md`](docs/audit/SOURCE_AUDIT.md)）。
不得執行 Colab magic，不得納入 `app` import／Coverage。

## 範圍備註

- 首版 P0：T01–T13 與適用之 T17；T14–T16 為 P1。
- D01–D07 業務政策未全部核准前，不得假定已生效。
- 母版歷史 PASS／CI／CR **不是**本專案驗收結果。
