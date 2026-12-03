# Changelog

## Governance — 2026-12-03（Template v1.2.0 Adoption；Owner Final Acceptance）

### Merge／Closeout（追加）

- PR [#8](https://github.com/poyu88/stock_analysis/pull/8) **MERGED**；Merge Commit `58f05dc08bb44680fe26b42ff7a496f2d695a903`。  
- master CI Run [`47069874264`](https://github.com/poyu88/stock_analysis/actions/runs/47069874264) **SUCCESS**（`headSha`＝Merge）。  
- Final Acceptance tip：`e5ddb86f3d6d0a5221277e69a83a75ed4c1eb951`（CI `47069760998` SUCCESS）。  
- ENG-GOV-ISO-LIFECYCLE Phase 2：**CLOSED**。trading_report Adoption／EB-TR-001 維持 **DEFERRED**。  
- 本節為 Closeout 紀錄性同步；**不得**預填本 Closeout tip 自身 SHA。

### Owner Final Acceptance

- Owner 正式接受 Independent CR **PASS WITH NOTES**、私人 fixture 預期 skip，以及 DEV-ADOPT-N1～N3／ICR-ADOPT-N1～N4（均維持 **OPEN／非阻擋**；≠ RESOLVED）。  
- 正式接受 Template **v1.2.0** Adoption；Candidate `51ff8f257c7aa0308dfc33e0641e481aab9ff5a1`；Feature CI `47068422559` SUCCESS。

### 治理內容

- 採用上游 `python-engineering-template` Tag **`v1.2.0`**／peeled SHA `0d854731875fd058874e884b0bc94b7561ef0fcb`（Standards `1.2.0-template`）。  
- 差異採用：對齊 Backup Policy §7 授權分層／容量誠實、Workflow §2.10／§2.11 補強、AGENTS 指針；**不**重寫產品契約。  
- Local Amendment（2026-11-30 Policy B）收斂為單一權威；§7.3 八項條件等價未降低。  
- 產品狀態維持：T01～T06-B CLOSED；V05b／VP-005b PASS；母 V05／VP-005 PENDING；VP-029 CLOSED；T06-C 未開工。  
- ENG-GOV-ISO-LIFECYCLE Phase 2：Final Acceptance 已裁示；Closeout 前維持 **未 CLOSED**。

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
