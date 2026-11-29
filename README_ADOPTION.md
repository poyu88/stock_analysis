# 股票分析文件包 v0.2.0-draft｜母版對齊版
2026-11-29；參考 `1.1.0-template`、`9bb9cb2a8bb4689533c4b1a3cbf517f2af1fb704`。這是文件 overlay，沒有 Python 實作或母版完整 clone。

## 文件入口
- [PRD](docs/prd/PRD.md)、[SPEC](docs/spec/SPEC.md)、[模組拆解](docs/spec/MODULE_DECOMPOSITION.md)、[決策交接](docs/spec/DECISIONS_AND_HANDOFF.md)
- [任務計畫](docs/tasks/TASK_PLAN.md)、17 個 TXX、[Agent prompts](docs/tasks/AGENT_PROMPTS.md)
- [驗收計畫](docs/test/VALIDATION_PLAN.md)、[TDD_STATUS](docs/test/TDD_STATUS.md)、[Independent CR](docs/test/INDEPENDENT_CR.md)、[UAT](docs/test/UAT_STOCK_ANALYSIS.md)、[Pending](docs/VERIFICATION_PENDING.md)
- [母版導入對照](docs/audit/TEMPLATE_ADOPTION.md)、[原始碼稽核](docs/audit/SOURCE_AUDIT.md)、[專案補充候選](docs/audit/PROJECT_NOTES.md)

## 使用方式
先由 Owner 選擇目標 repository 與母版 commit；核對 AGENTS、STANDARDS_VERSION 及現有文件。僅在授權後按相同路徑合併 overlay；不可直接解壓覆寫既有歷史證據。`README_ADOPTION.md` 作導入指引，不覆寫通用 README。原 01/03/05 等路徑由新 PRD/SPEC/VALIDATION_PLAN 取代，舊版保留於外部文件包，不雙重維護。母版政策與工具保留，不將交易專案契約或歷史 PASS 帶入。所有 TXX NOT_STARTED；工程驗收 PENDING。先用 AGENT_PROMPTS A 做唯讀審查，取得授權再 T01。

## 主要差異
正式四態、移除 Overall 聚合、Python 3.11/uv locked、src/app、Ruff/strict Mypy/pytest branch 80%、真實 TDD 與獨立 CR/UAT、風險隔離及備份政策。五項核心需求與原型 P1 追蹤保留；成本法仍未核准。
