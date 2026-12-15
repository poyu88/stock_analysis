# Standards Version

| 欄位 | 值 |
|---|---|
| Template name | Python Engineering Governance Template |
| Version（文件規範） | `1.2.0-template`（文件內版本字串；**不**因日後打 Tag 而改此欄） |
| Positioning | **v1.2 Engineering Standards Template** — 四態驗收／待驗證登記／風險導向隔離／Temp Lifecycle 方案 B／文件與 SHA 追溯 |
| Still PENDING（母版歷史） | VP-002-D（Manifest 外部相容）；VP-003（Hooks Cursor runtime） |
| Historical | 原 Phase 3 Independent CR = **FAIL**（保留，不覆寫）；本案產品驗收見本案 `VERIFICATION_PENDING` |
| Source repository（初始提取） | `https://github.com/poyu88/trading_report` |
| Source commit SHA（初始提取） | `0c0a65d2adc0362ccccf54cf7050750b702d3607` |
| Python baseline | **3.11** |
| Prior template pin | `1.1.0-template`（tag `v1.1.0` → `9bb9cb2a8bb4689533c4b1a3cbf517f2af1fb704`） |

見 [`CHANGELOG.md`](CHANGELOG.md)、[`docs/VERIFICATION_PENDING.md`](docs/VERIFICATION_PENDING.md)、[`docs/ENGINEERING_BACKLOG.md`](docs/ENGINEERING_BACKLOG.md)、[`docs/KNOWN_LIMITATIONS.md`](docs/KNOWN_LIMITATIONS.md)、[`docs/audit/TEMPLATE_ADOPTION.md`](docs/audit/TEMPLATE_ADOPTION.md)。

---

## Project Adoption — stock_analysis（本專案追溯；非修改母版契約）

| 欄位 | 值 |
|---|---|
| Consuming project | `stock_analysis`（獨立 Repository／獨立 Git 歷史） |
| Template repository | `https://github.com/poyu88/python-engineering-template` |
| Adopted Tag | `v1.2.0` |
| Adopted Commit SHA（peeled） | `0d854731875fd058874e884b0bc94b7561ef0fcb` |
| Tag Object SHA（參考；≠ Adopted Commit） | `65439ceea65f7e04d3af849b4836564874465bd2` |
| Standards Version | `1.2.0-template`（固定；不因母版 master HEAD 變動自動升級） |
| Release Target CI | Run [`47050574954`](https://github.com/poyu88/python-engineering-template/actions/runs/47050574954) SUCCESS（`headSha`＝peeled） |
| Prior Adopted Commit／Tag | `9bb9cb2a8bb4689533c4b1a3cbf517f2af1fb704`／`v1.1.0` |
| Project Verification Pending | 本案待驗證見本案 [`docs/VERIFICATION_PENDING.md`](docs/VERIFICATION_PENDING.md)；**不得**繼承母版歷史 PASS |
| Diff／inheritance record | [`docs/audit/TEMPLATE_ADOPTION.md`](docs/audit/TEMPLATE_ADOPTION.md) |
| Local Amendment 收斂（2026-12-03） | 2026-11-30 **Isolation Lifecycle Policy B**（§7／§2.10）原為 pin `1.1.0-template` 上之相容增補；上游 Template **v1.2.0** 已納入等價正文。本輪 Adoption **收斂**為單一權威：Backup Policy §7＋Workflow §2.10／§2.11（產品專屬列完整保留）。歷史 amendment 敘述保留於下方，**不再**平行第二權威。 |
| Historical Local Amendment note（2026-11-30；已收斂） | 曾於 `1.1.0-template` pin 上記錄 Policy B 相容增補；Policy B effective Merge `d022522…`／CI `46357409479`。VP-029 Stage C 歷史清理 **CLOSED**（≠ 本輪 Adoption）。 |
| Candidate SHA（Adoption） | `51ff8f257c7aa0308dfc33e0641e481aab9ff5a1`（PR [#8](https://github.com/poyu88/stock_analysis/pull/8)；Feature CI `47068422559` SUCCESS） |
| Final Acceptance tip | `e5ddb86f3d6d0a5221277e69a83a75ed4c1eb951`（CI `47069760998` SUCCESS） |
| Independent CR | **PASS WITH NOTES**（Owner 2026-12-03 接受；私人 fixture 預期 skip；Notes 維持 OPEN／非阻擋 ≠ RESOLVED） |
| Owner Final Acceptance | **2026-12-03 正式接受** Template v1.2.0 Adoption |
| Merge status | **MERGED**；Merge Commit `58f05dc08bb44680fe26b42ff7a496f2d695a903`；master CI Run `47069874264` SUCCESS（`headSha`＝Merge） |
| Closeout tip | 本文件為 Merge／CI 後紀錄性 Closeout tip（**不得**於此 Commit 預填自身 SHA） |
| ENG-GOV-ISO-LIFECYCLE | 上游 Phase 1 **CLOSED**；本專案 Phase 2 Adoption：**CLOSED**（Closeout 完成；Notes 仍 OPEN／非阻擋） |
| Policy B／§7.3 | 八項安全條件維持等價、**未降低**；產品契約／固定行情／私人原型／T06 驗收歷史完整保留 |

---

## ENG-GOV-DELTA（Post-v1.2.0；與上方 Release Adoption 分列）

> **A. 原 v1.2.0 Release Adoption：CLOSED**（上方 Project Adoption 段完整保留，不改寫）。  
> **B. ENG-GOV-DELTA：** 固定 Upstream `python-engineering-template@8d69dfaaa9cb22542f019293714e2997134ddea8` 之 Post-v1.2.0 治理增量；**尚未**整體 CLOSED。  
> Adopted Tag `v1.2.0`／peeled `0d854731…`／Standards `1.2.0-template` **不變**。完整 D-01～D-21 矩陣與 T10 契約草案見 **PR-4**（本輪）。

| 欄位 | 值 |
|---|---|
| Upstream pin（Delta） | `8d69dfaaa9cb22542f019293714e2997134ddea8`（master＠授權基準） |
| Release Tag／peeled（不變） | `v1.2.0`／`0d854731875fd058874e884b0bc94b7561ef0fcb` |
| Standards Version（不變） | `1.2.0-template` |
| Overall Delta status | **技術導入完成／整體尚未 CLOSED**（Closeout PR 待 ICR／Merge；不得預填 Merge 或提前 CLOSED） |
| tip／master CI（Closeout Base） | `72f893062f8f84c7e0a8bd1b7ce38bb179b34168`／[`49483928326`](https://github.com/poyu88/stock_analysis/actions/runs/49483928326) SUCCESS |
| 永久封存／BACKUP_INDEX／復原 | Owner **ACCEPT**（PASS WITH NOTES）；Inventory **256**／unique SHA **206**／Manifest **274**／復原 **274／274**／Key ICR **6／6**；Manifest `B42D5E8B…` |
| OD-04 | Owner **ACCEPT（範圍限定）**：專案 Workspace 存取＋跨角色證據移交；其他未驗證隔離控制 **不**視為已通過 |
| Workspace Governance | **後續增量待辦**（不以未合併上游 PR 阻擋本固定 Upstream Closeout） |
| D01／D04／T10 | 產品後續；**不**構成本 Delta 結案阻擋 |

### PR-1（CI checkout pin）— 技術驗收 PASS；永久封存已完成

| 欄位 | 值 |
|---|---|
| PR | [#17](https://github.com/poyu88/stock_analysis/pull/17) |
| Candidate | `203b244f04a600c59c6aaf2448ae14240f7c3971` |
| Merge | `35be9acda61a6204fa87b2c9fa6fc30cd66b0362` |
| PR CI | [`49432690617`](https://github.com/poyu88/stock_analysis/actions/runs/49432690617) |
| master CI | [`49449273732`](https://github.com/poyu88/stock_analysis/actions/runs/49449273732) |
| Independent CR | **PASS WITH NOTES** |
| 技術驗收 | **PASS** |
| 永久封存 | Owner **ACCEPT**（私人 Backup／INDEX；整體 Delta CLOSED 仍待本 Closeout PR Merge） |

### PR-2（SECURITY_POLICY／角色／Backup §7）— 技術驗收 PASS；永久封存已完成

| 欄位 | 值 |
|---|---|
| PR | [#18](https://github.com/poyu88/stock_analysis/pull/18) |
| 初始 Failed Candidate | `4d0303ff4d084de8d0ce3563b3c7addd294db54e` |
| 原 Independent CR | **FAIL**（阻擋 F-01；報告 SHA-256 `8A2E2EBA…` **完整保留**） |
| R1 Accepted Candidate | `f388a28d549d9608a770f510e1ef427ea91e0c6d` |
| R1 CI | [`49456413903`](https://github.com/poyu88/stock_analysis/actions/runs/49456413903) |
| R1 Independent Delta Review | **PASS WITH NOTES**（報告 SHA-256 `4ED1581E…`） |
| Merge | `6ffb3db2c52c754d5748bbcccfdf70cf48d826a0` |
| master CI | [`49458804290`](https://github.com/poyu88/stock_analysis/actions/runs/49458804290) **SUCCESS** |
| 技術驗收 | **PASS**；`SECURITY_POLICY.md` **已生效** |
| N-R1-01 | **RESOLVED**（ICR＋PR-3 Merge 後文件同步完成） |
| 永久封存 | Owner **ACCEPT**（私人 Backup／INDEX；整體 Delta CLOSED 仍待本 Closeout PR Merge） |

### PR-3（Backup §1～§3／Adoption 追溯／N-R1-01 同步）— 技術驗收 PASS；永久封存已完成

| 欄位 | 值 |
|---|---|
| PR | [#19](https://github.com/poyu88/stock_analysis/pull/19) |
| Candidate | `f724c9f9919384b629ffda09fdb236b83d222512` |
| PR CI | [`49472298538`](https://github.com/poyu88/stock_analysis/actions/runs/49472298538) SUCCESS |
| Independent CR | **PASS WITH NOTES**（報告 SHA-256 `00327CDE…`；N-01 非阻擋） |
| Merge | `6b2dd1d1151c35e4bc405673722408ac1af42560` |
| master CI | [`49475271137`](https://github.com/poyu88/stock_analysis/actions/runs/49475271137) SUCCESS |
| 技術驗收 | **PASS** |
| Backup §1～§3 | **正式生效**；§4～§7 **無回歸**（比較基準＝**PR-3 Base／PR-2 Merge tip** `6ffb3db2c52c754d5748bbcccfdf70cf48d826a0` → PR-3 Merge `6b2dd1d…`；**≠** PR-2 Base `35be9ac…`） |
| N-R1-01 | **RESOLVED**（文件同步完成） |
| 永久封存 | Owner **ACCEPT**（私人 Backup／INDEX；整體 Delta CLOSED 仍待本 Closeout PR Merge） |

### PR-4（D-01～D-21 矩陣／T10 契約草案）— 技術驗收 PASS；永久封存已完成

| 欄位 | 值 |
|---|---|
| PR | [#20](https://github.com/poyu88/stock_analysis/pull/20) |
| Failed Candidate／原 ICR | `28fabf4…`／**FAIL**（報告 SHA-256 `B21C6E3C…` **完整保留**） |
| R1 Accepted Candidate／Delta Review | `378043a…`／**PASS WITH NOTES**（`6EB0548C…`） |
| Merge／master CI | `72f893062f8f84c7e0a8bd1b7ce38bb179b34168`／[`49483928326`](https://github.com/poyu88/stock_analysis/actions/runs/49483928326) SUCCESS |
| 技術驗收 | **PASS**（文件／契約；**非** T10 產品實作） |
| 永久封存 | Owner **ACCEPT**（私人 Backup／INDEX；整體 Delta CLOSED 仍待本 Closeout PR Merge） |
| 狀態 | **技術導入完成**；整體 Delta **未 CLOSED** |
