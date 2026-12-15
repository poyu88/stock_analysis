# README_ADOPTION — 歷史導入紀錄（v0.2.0-draft Overlay）

> **狀態：歷史紀錄（Historical）。**  
> 本檔保留 2026-11-29 之 `stock_analysis_governance_v0.2` Overlay 導入指引原文摘要，**不覆寫**現行產品 README，亦**不是**現行工程治理權威。  
> 現行入口請改讀：[`README.md`](README.md)、[`AGENTS.md`](AGENTS.md)、[`STANDARDS_VERSION.md`](STANDARDS_VERSION.md)、[`docs/audit/TEMPLATE_ADOPTION.md`](docs/audit/TEMPLATE_ADOPTION.md)、[`docs/DEVELOPMENT_WORKFLOW.md`](docs/DEVELOPMENT_WORKFLOW.md)、[`docs/BACKUP_AND_ARTIFACT_POLICY.md`](docs/BACKUP_AND_ARTIFACT_POLICY.md)、[`docs/SECURITY_POLICY.md`](docs/SECURITY_POLICY.md)。

---

## 歷史標頭（保留）

股票分析文件包 **v0.2.0-draft**｜母版對齊版  
2026-11-29；參考 `1.1.0-template`、`9bb9cb2a8bb4689533c4b1a3cbf517f2af1fb704`。當時為文件 overlay，沒有 Python 實作或母版完整 clone。

## 當時文件入口（路徑仍有效；權威以現行檔為準）

- [PRD](docs/prd/PRD.md)、[SPEC](docs/spec/SPEC.md)、[模組拆解](docs/spec/MODULE_DECOMPOSITION.md)、[決策交接](docs/spec/DECISIONS_AND_HANDOFF.md)
- [任務計畫](docs/tasks/TASK_PLAN.md)、17 個 TXX、[Agent prompts](docs/tasks/AGENT_PROMPTS.md)
- [驗收計畫](docs/test/VALIDATION_PLAN.md)、[TDD_STATUS](docs/test/TDD_STATUS.md)、[Independent CR](docs/test/INDEPENDENT_CR.md)、[UAT](docs/test/UAT_STOCK_ANALYSIS.md)、[Pending](docs/VERIFICATION_PENDING.md)
- [母版導入對照](docs/audit/TEMPLATE_ADOPTION.md)、[原始碼稽核](docs/audit/SOURCE_AUDIT.md)、[專案補充候選](docs/audit/PROJECT_NOTES.md)

## 當時使用方式（歷史；執行前改以現行 Workflow／Owner 授權為準）

先由 Owner 選擇目標 repository 與母版 commit；核對 AGENTS、STANDARDS_VERSION 及現有文件。僅在授權後按相同路徑合併 overlay；不可直接解壓覆寫既有歷史證據。`README_ADOPTION.md` 作導入指引，不覆寫通用 README。原 01/03/05 等路徑由新 PRD/SPEC/VALIDATION_PLAN 取代，舊版保留於外部文件包，不雙重維護。母版政策與工具保留，不將交易專案契約或歷史 PASS 帶入。

> **現況更正（ENG-GOV-DELTA／PR-3）：** 上段「所有 TXX NOT_STARTED；工程驗收 PENDING」已過時。產品基準見 [`README.md`](README.md) G2.5；治理見 v1.2.0 Adoption **CLOSED** 與 ENG-GOV-DELTA **IN PROGRESS**。T10 等未完成任務仍須另案授權。

## 當時主要差異（歷史摘要）

正式四態、移除 Overall 聚合、Python 3.11/uv locked、src/app、Ruff/strict Mypy/pytest branch 80%、真實 TDD 與獨立 CR/UAT、風險隔離及備份政策。五項核心需求與原型 P1 追蹤保留；成本法仍未核准。
