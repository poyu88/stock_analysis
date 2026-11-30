# Standards Version

| 欄位 | 值 |
|---|---|
| Template name | Python Engineering Governance Template |
| Version（文件規範） | `1.1.0-template`（文件內版本字串；**不**因日後打 Tag 而改此欄） |
| Positioning | **v1.1 Engineering Standards Template** — 四態驗收／待驗證登記／風險導向隔離 |
| Merge status | **已合併**至 `master`：PR [#1](https://github.com/poyu88/python-engineering-template/pull/1)；Merge Commit `a86ba5d369b00fcb800a824e0975572864ee7e65` |
| Historical CI evidence | PR CI run `46028699714`（`headSha`=`d71f302d…`）SUCCESS；master push CI run `46030784881`（`headSha`=`a86ba5d…`）SUCCESS。詳見 `docs/VERIFICATION_PENDING.md` Stage C.6。**僅**證明該等 SHA；不得套用至尚未建立的結案／Tag Commit |
| Independent CR | Stage B／B.2 = **PASS WITH NOTES**（F-CR-01～06 複審 PASS；VP-004 **PASS**） |
| Tag／Release（當前） | **尚未**建立；既有 tag 僅 `v1.0.0`。Owner 預定未來 Tag 名為 **`v1.1.0`**（延續 `v1.0.0` 命名），指向「結案 PR 合併且該 SHA 之 master CI 通過」後的正式 Commit；**本輪不建 Tag** |
| Still PENDING | VP-002-D（Manifest 外部相容）；VP-003（Hooks Cursor runtime） |
| Historical | 原 Phase 3 Independent CR = **FAIL**（保留，不覆寫） |
| Source repository | `https://github.com/poyu88/trading_report` |
| Source commit SHA | `0c0a65d2adc0362ccccf54cf7050750b702d3607` |
| Python baseline | **3.11** |
| Prior release | `1.0.0-template`（tag `v1.0.0`） |

見 [`CHANGELOG.md`](CHANGELOG.md)、[`docs/VERIFICATION_PENDING.md`](docs/VERIFICATION_PENDING.md)、[`docs/ENGINEERING_BACKLOG.md`](docs/ENGINEERING_BACKLOG.md)、[`docs/KNOWN_LIMITATIONS.md`](docs/KNOWN_LIMITATIONS.md)。

---

## Project Adoption — stock_analysis（本專案追溯；非修改母版契約）

| 欄位 | 值 |
|---|---|
| Consuming project | `stock_analysis`（獨立 Repository／獨立 Git 歷史） |
| Template repository | `https://github.com/poyu88/python-engineering-template` |
| Adopted Commit SHA | `9bb9cb2a8bb4689533c4b1a3cbf517f2af1fb704` |
| Adopted Tag alias | `v1.1.0`（已核對指向上述 SHA；上表「尚未建立 Tag」為母版文件凍結時敘述） |
| Standards Version | `1.1.0-template`（固定；不自動升級） |
| Project Verification Pending | 本檔上表歷史 CI／CR 屬**母版**；本案待驗證見本案 [`docs/VERIFICATION_PENDING.md`](docs/VERIFICATION_PENDING.md) |
| Diff／inheritance record | [`docs/audit/TEMPLATE_ADOPTION.md`](docs/audit/TEMPLATE_ADOPTION.md) |
| Project governance amendment（2026-11-30） | **Isolation Lifecycle Policy B**：可重建 Temp 例行清理預授權＋風險導向隔離矩陣（見 `BACKUP_AND_ARTIFACT_POLICY` §7、`DEVELOPMENT_WORKFLOW` §2.10）。**不**修改上表母版 Version 字串；屬 consumering 專案在已採用 1.1.0-template 風險導向隔離框架內之**相容增補**。若 Owner 要求獨立專案規範版號／Tag，另裁示；上游 Template 移植列 Backlog（`ENG-GOV-ISO-LIFECYCLE` **PROPOSED**），本輪不改 Template。 |
| Policy B effective（master） | PR #4 MERGED；Merge SHA `d02252298c19246ff73fd5d6c3da4e5253f7c18a`（2026-11-30T05:06:38Z）；master CI Run `46357409479` SUCCESS；Reviewed／Candidate `7e82e877989cd413c7409e2c07ee6b857235fee5`。**≠** Stage C 歷史 Temp 清理授權（VP-029／§7.5）。 |
