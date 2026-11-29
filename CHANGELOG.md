# Changelog

## 0.1.0.dev0 — 2026-11-29（T01 Closeout／Initial Commit）

- 自工程母版 `python-engineering-template@9bb9cb2a8bb4689533c4b1a3cbf517f2af1fb704`（`1.1.0-template`／tag `v1.1.0`）建立獨立專案 `stock_analysis`。
- 導入 `stock_analysis_governance_v0.2` 業務文件 Overlay（PRD／SPEC／Tasks／Validation／Pending／Audit）。
- 移除母版示範模組 `hello`／`demo_validate` 及對應測試；保留 hooks／private fixture 工程控制測試。
- 建立最小可安裝 `src/app` 套件與 bootstrap 測試；`import app` 無行情／Dash 副作用。
- 專案化 README、`pyproject.toml` metadata；品質工具設定繼承母版（不降門檻）。
- T01 Independent CR：**PASS WITH NOTES**（VP-010＝PASS）；CR-01／CR-02／CR-03 已結案；CR-04 OPEN（非阻擋）。
- **遠端 CI／Push／UAT／業務功能仍 PENDING**；母版歷史驗收不得視為本案產品 PASS。

---

## Inherited Template Provenance（非本專案成果）

以下為母版來源 changelog 摘要保留，僅供追溯。狀態屬於 template repository，**不是** `stock_analysis` 驗收。

### 1.1.0-template — 2026-11-27／28（template merge；tag `v1.1.0` → `9bb9cb2`）

- 四態驗收、`VERIFICATION_PENDING`、風險導向隔離；Evidence Manifest `overall` DEPRECATED。
- Template PR／CI 歷史見母版 `docs/VERIFICATION_PENDING.md`（母版 VP，非本案 VP）。

### 1.0.0-template — 2026-11-27

- Backup policy、Phase 3 Independent CR 歷史（含 FAIL 保留）見母版文件。
