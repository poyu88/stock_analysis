# 母版導入與文件對齊

## ENG-GOV-DELTA（Post-v1.2.0；進行中；與下方 Release Adoption 分列）

| 欄位 | 值 |
|---|---|
| Upstream Repository | `https://github.com/poyu88/python-engineering-template` |
| Upstream pin | `8d69dfaaa9cb22542f019293714e2997134ddea8` |
| Release Tag／peeled（不變） | `v1.2.0`／`0d854731875fd058874e884b0bc94b7561ef0fcb` |
| Standards Version（不變） | `1.2.0-template` |
| Mode | Post-release governance delta；ADOPT／ADAPT；非整檔覆蓋 |
| Overall status | **技術導入完成／整體尚未 CLOSED**（Closeout PR 待 ICR／Merge；不得預填 Merge 或提前 CLOSED） |
| tip／master CI（Closeout Base） | `72f893062f8f84c7e0a8bd1b7ce38bb179b34168`／`49483928326` SUCCESS |
| 永久封存／BACKUP_INDEX／復原 | Owner **ACCEPT**（PASS WITH NOTES）；Inventory **256**／unique SHA **206**／Manifest **274**／復原 **274／274**／Key ICR **6／6**；Manifest `B42D5E8B…` |
| OD-04 | Owner **ACCEPT（範圍限定）**：專案 Workspace 存取＋跨角色證據移交；其他未驗證隔離控制 **不**視為已通過 |
| Workspace Governance | **後續增量待辦**（不以未合併上游 PR 阻擋本固定 Upstream Closeout） |
| D01／D04／T10 | 產品後續；**不**構成本 Delta 結案阻擋 |

### PR-1 — CI checkout pin

| 欄位 | 值 |
|---|---|
| PR | [#17](https://github.com/poyu88/stock_analysis/pull/17) |
| Candidate | `203b244f04a600c59c6aaf2448ae14240f7c3971` |
| Merge | `35be9acda61a6204fa87b2c9fa6fc30cd66b0362` |
| PR CI／master CI | `49432690617`／`49449273732` |
| Independent CR | **PASS WITH NOTES** |
| 技術驗收 | **PASS** |
| 永久封存 | Owner **ACCEPT**（私人 Backup／INDEX；整體 Delta CLOSED 仍待本 Closeout PR Merge） |

### PR-2 — SECURITY_POLICY／四角色／Backup §7

| 欄位 | 值 |
|---|---|
| PR | [#18](https://github.com/poyu88/stock_analysis/pull/18) |
| Failed Candidate／原 ICR | `4d0303f…`／**FAIL**（F-01；報告保留） |
| R1 Candidate／Delta Review | `f388a28…`／**PASS WITH NOTES** |
| R1 CI／Merge／master CI | `49456413903`／`6ffb3db…`／`49458804290` SUCCESS |
| 技術驗收 | **PASS**；SECURITY_POLICY **已生效** |
| N-R1-01 | **RESOLVED**（PR-3 Merge 後） |
| 永久封存 | Owner **ACCEPT**（私人 Backup／INDEX；整體 Delta CLOSED 仍待本 Closeout PR Merge） |

### PR-3 — Backup §1～§3／Adoption 追溯／N-R1-01 同步

| 欄位 | 值 |
|---|---|
| PR | [#19](https://github.com/poyu88/stock_analysis/pull/19) |
| Candidate | `f724c9f9919384b629ffda09fdb236b83d222512` |
| PR CI／Merge／master CI | `49472298538`／`6b2dd1d1151c35e4bc405673722408ac1af42560`／`49475271137` SUCCESS |
| Independent CR | **PASS WITH NOTES**（SHA-256 `00327CDE…`） |
| 技術驗收 | **PASS** |
| Backup §1～§3 | **正式生效**；§4～§7 **無回歸**（基準＝PR-3 Base／PR-2 Merge tip `6ffb3db…`；≠ PR-2 Base `35be9ac…`） |
| N-R1-01 | **RESOLVED** |
| 永久封存 | Owner **ACCEPT**（私人 Backup／INDEX；整體 Delta CLOSED 仍待本 Closeout PR Merge） |

### PR-4 — D-01～D-21 矩陣／T10 契約草案

| 欄位 | 值 |
|---|---|
| PR | [#20](https://github.com/poyu88/stock_analysis/pull/20) |
| Failed／R1／Merge／master CI | 原 ICR **FAIL**（保留）→ R1 **PASS WITH NOTES**；Merge `72f8930…`；CI `49483928326` SUCCESS |
| 技術驗收 | **PASS**（文件／契約；**非** T10 產品實作） |
| 永久封存 | Owner **ACCEPT**（私人 Backup／INDEX；整體 Delta CLOSED 仍待本 Closeout PR Merge） |
| 狀態 | **技術導入完成**；整體 Delta **未 CLOSED** |

### 狀態四分類（強制）

| 狀態 | 含義 | 範例 |
|---|---|---|
| 政策已生效 | 文件已 Merge 入 master 且契約要求適用 | SECURITY_POLICY；Backup §1～§3／§7；N-R1-01 |
| 技術已驗證 | 本案 CI／工具／ICR 等已有證據 | PR-1 checkout pin；本機／遠端品質閘 |
| 產品尚待實作 | 契約草案或 VERIFY 項；**未**授權寫產品碼 | T10／D-16～D-18／D-20 |
| 整體 Closeout 未完成 | 本 Closeout PR 待 ICR／Owner Merge；Workspace Governance 後續增量 | Owner Archive／OD-04（範圍）ACCEPT ≠ 整體 CLOSED；不預填 Merge |

---

## ENG-GOV-DELTA — D-01～D-21 完整 Adoption Matrix（PR-4）

> 來源：Assessment `20261215_01_DELTA_ADOPTION_ASSESSMENT.md`；實作對照 PR-1～PR-3 Merge 證據。  
> 適用代碼：ADOPT／ADAPT／VERIFY／N/A／DEFER／RECORD。  
> **禁止**將未驗證項標 `PASS`；**禁止**機械覆蓋本案 VP／產品契約。

| Delta | Upstream 來源 | 要旨 | 適用 | PR 交付 | 驗證證據 | 剩餘缺口／後續 | 狀態分類 |
|---|---|---|---|---|---|---|---|
| D-01 | PR#7 `7f4a332`／`SECURITY_POLICY.md` | 共通資安入口 REQ/COND/DEF | ADOPT+ADAPT | PR-2 | 檔案在 master；ICR／Merge／CI | 附錄本案填實持續；掃描器 NOT_ADOPTED | 政策已生效 |
| D-02 | PR#7/#13 Security §3.3／Workflow | REQ-C2 開發憑證；COND-C5 剩餘 DEFERRED | ADOPT | PR-2 | Security／Workflow 對齊；Rule 同步 | COND-C5 廣域維持 DEFER | 政策已生效 |
| D-03 | PR#8 Workflow §1.1 | 四角色 | ADOPT | PR-2 | Workflow／AGENTS | — | 政策已生效 |
| D-04 | PR#8 §2.7.1／§2.12 | 證據移交；FA／Merge／Closeout／封存分界 | ADOPT+ADAPT | PR-2 | Workflow；保留固定行情列 | — | 政策已生效 |
| D-05 | PR#8/#12 Backup §7／§3 | Archive 清理；§7.6；任務命名 | ADAPT | PR-2（§7／R1）＋PR-3（§1～§3） | Backup 全文；R1 防回歸；§4～§7 無回歸比較基準＝**PR-3 Base／PR-2 Merge tip** `6ffb3db…`（→ PR-3 Merge `6b2dd1d…` 完全一致；**≠** PR-2 Base `35be9ac…`） | OD-04 範圍限定 ACCEPT；Workspace Governance 後續增量 | 政策已生效；封存／INDEX／復原 Owner ACCEPT；整體 Closeout 待本 PR Merge |
| D-06 | PR#8 AGENTS | 角色表／Security／Backup 指針 | ADAPT | PR-2／PR-3 | AGENTS | — | 政策已生效 |
| D-07 | PR#10/#14 pytest.yml | checkout@fbc6f399… # v5.1.0 | ADOPT | PR-1 | Merge `35be9ac`；CI SUCCESS | 禁重開 CI YAML | 技術已驗證 |
| D-08 | PR#7 CR／UAT templates | 資安對照列 | ADOPT | PR-2 | 範本已含資安段 | 既有產品 UAT 不強制回填 | 政策已生效 |
| D-09 | PR#6 AGENT_INTEGRITY | 中文／用語 | ADAPT（最小） | PR-2 | 僅交叉引用；四態未改 | 可選進一步用語對齊＝非阻擋 | 政策已生效 |
| D-10 | PR#5/#9/#11/#15/#16 | Adoption／CHANGELOG 追溯 | RECORD+ADAPT | PR-3／PR-4 | STANDARDS／TEMPLATE_ADOPTION／CHANGELOG | Closeout 最終 Delta SHA 不預填 | 政策／追溯進行中 |
| D-11 | PR#16 母版 VP-003 Hooks | 編號衝突保護 | ADAPT／DEFER | PR-2（註記） | Security／VP 明示本案 VP-012≠母版 VP-003 | VP-012 維持 PENDING；禁覆蓋 VP 表 | 產品／VP 保護 |
| D-12 | PR#16 ENG-008 等 | Backlog 局部 | ADAPT／DEFER | 未整檔同步 | 評估：非阻擋；禁整檔覆蓋 | 可選局部映射 VP-012 | DEFER |
| D-13 | PR#12 Backup §3 | Temp 命名 | ADOPT（前瞻） | PR-3 | Backup §3.1～3.6 | 歷史不改名；OD-04 前不強制寫 Temp Root | 政策已生效 |
| D-14 | 母版 338／13/13 封存 | 不得移植 | N/A | — | 明確未移植 | — | N/A |
| D-15 | PR#7 REQ-P8a | 政策 vs 技術 | VERIFY／分階 | PR-2 政策 | Security P8a 條文 | **技術部署未授權**（OD-05） | 政策已生效；產品尚待／DEFER 技術 |
| D-16 | 產品 COND-S6 | CSV 公式注入 | VERIFY | PR-4 契約登錄 | 分析：T09 結構化欄；未見證 `=` 逸出測試 | T09 複核或 T10 匯出契約時驗證；疑慮≠漏洞≠PASS | 產品尚待實作／VERIFY |
| D-17 | 產品 COND-S8/S9 | Dash loopback／Host | VERIFY | PR-4 登錄 | `__main__` host=127.0.0.1 | 部署／LAN 前升級驗證 | VERIFY；部署前 |
| D-18 | 產品 REQ-S1 | checkpoint 路徑 | VERIFY | PR-4 登錄 | resolve()；env 可覆寫 | 允許根契約另授 | VERIFY |
| D-19 | COND-S5 SQL | 無 SQL 表面 | N/A | — | ripgrep 空（Assessment） | 若引入 SQL 須重開 | N/A |
| D-20 | REQ-I1／T10 | 匯入追溯契約 | ADAPT（契約） | **PR-4 草案** | SPEC／DECISIONS／VALIDATION 草案 | **T10 實作另授**；D01／D04 待裁 | 產品尚待實作 |
| D-21 | VP-012／013；ENG DEFERRED；COND-C5 | 保護項 | DEFER | — | VP 表未改狀態 | 禁改 PASS／擅自啟動 | DEFER |

### Upstream 15 檔覆蓋清單（Release `0d854731…` → `8d69dfa…`）

| # | 檔案 | 本案處置 | 對應 Delta／PR |
|---|---|---|---|
| 1 | `.cursor/rules/dev-workflow-rule.mdc` | ADOPT（憑證句） | D-02／PR-2 |
| 2 | `.github/workflows/pytest.yml` | ADOPT（checkout pin） | D-07／PR-1 |
| 3 | `AGENTS.md` | ADAPT | D-06／PR-2～3 |
| 4 | `CHANGELOG.md` | ADAPT 追加 | D-10／PR-3～4 |
| 5 | `README.md` | ADAPT 導航（禁整檔覆蓋） | D-10／PR-3～4 |
| 6 | `STANDARDS_VERSION.md` | ADAPT Delta 段 | D-10／PR-3～4 |
| 7 | `docs/AGENT_INTEGRITY.md` | 最小 ADAPT | D-09／PR-2 |
| 8 | `docs/BACKUP_AND_ARTIFACT_POLICY.md` | ADAPT §1～§3＋§7 R1 | D-05／D-13／PR-2～3 |
| 9 | `docs/DEVELOPMENT_WORKFLOW.md` | ADAPT 角色／移交／N-R1-01 | D-02～4／PR-2～3 |
| 10 | `docs/ENGINEERING_BACKLOG.md` | 未整檔覆蓋 | D-12 DEFER |
| 11 | `docs/KNOWN_LIMITATIONS.md` | 未整檔覆蓋；Hooks→VP-012 保護 | D-11 |
| 12 | `docs/SECURITY_POLICY.md` | ADOPT+ADAPT 新檔 | D-01／PR-2 |
| 13 | `docs/VERIFICATION_PENDING.md` | **禁止覆蓋**產品 VP | D-11／D-21 |
| 14 | `docs/test/templates/CR_TEMPLATE.md` | ADOPT | D-08／PR-2 |
| 15 | `docs/test/templates/UAT_TEMPLATE.md` | ADOPT | D-08／PR-2 |

### Upstream 26 commits 覆蓋（`0d854731…`..`8d69dfa…`）

| SHA（短） | 摘要 | 覆蓋 |
|---|---|---|
| df9acfa／f72ec5e | v1.2.0 Tag／Release 紀錄 | D-10 RECORD |
| a26f7e9／f7f501f／f372b2e | 中文規範／手冊／永久備份刪除限制 | D-09／Backup 禁令對齊 |
| 7f4a332／4e54013 | SECURITY_POLICY | D-01／PR-2 |
| 7d8a281／56ba267 | 角色／封存清理 | D-03～5／PR-2 |
| 38852d3／995413c | PR#8 Closeout | D-10 |
| 52e335f／d890eba | Actions SHA pin（當時） | D-07 前身 |
| 3224fa8／2c21753 | CI pin Closeout | D-10 |
| 200283e／0bb512b | Temp 命名 | D-13／PR-3 |
| 37c5598／8df9866 | 開發憑證釐清 | D-02／PR-2 |
| ade139c／e845085／db31470 | checkout v5.1.0 | D-07／PR-1 |
| 00e881b／85fcb9e | NOTE-ICR-02 | D-10 |
| 0a75c75／8d69dfa | 整合／VP-003 進度 | D-11 保護映射 |

---

## 2026-12-03 — Template v1.2.0 Adoption（ENG-GOV-ISO-LIFECYCLE Phase 2）

| 欄位 | 值 |
|---|---|
| Template Repository | `https://github.com/poyu88/python-engineering-template` |
| Adopted Tag | `v1.2.0` |
| Adopted Commit SHA（peeled） | `0d854731875fd058874e884b0bc94b7561ef0fcb` |
| Tag Object SHA | `65439ceea65f7e04d3af849b4836564874465bd2`（≠ Adopted Commit） |
| Standards Version | `1.2.0-template` |
| Baseline（本專案） | `7a4259b07dbb9af193fba456aafbeed6d299dec7` |
| Branch | `docs/eng-gov-iso-lifecycle-1.2.0-adoption` |
| Mode | 差異採用（非整檔覆蓋）；產品碼／測試／依賴 **未改** |
| Candidate SHA | `51ff8f257c7aa0308dfc33e0641e481aab9ff5a1` |
| Final Acceptance tip | `e5ddb86f3d6d0a5221277e69a83a75ed4c1eb951` |
| Merge SHA | `58f05dc08bb44680fe26b42ff7a496f2d695a903` |
| Independent CR | **PASS WITH NOTES**（Owner 接受；Notes OPEN／非阻擋） |
| Owner Final Acceptance | **2026-12-03 正式接受** |
| Status | **CLOSED**（Merge／master CI／Closeout 完成；Closeout tip 自身 SHA 不預填） |

### 採用差異分類（摘要）

| 類 | 項目 | 處置 |
|---|---|---|
| A 已等價 | §7.3 八項；產品契約／T06 歷史／VP-029；`STANDARDS_ALIGNMENT` | NO CHANGE REQUIRED |
| B 上游新增且適用 | §7.1 授權分層表、§7.4 容量誠實、§2.11 Closeout／文件-only tip、檢查表 Temp Cleanup、AGENTS §2.10／§2.11 指針 | 最小同步 |
| C 產品專屬 | 固定行情 UAT 列、Stage C／VP-029 敘述、PRD／SPEC／Validation | 完整保留 |
| D Local Amendment | 2026-11-30 Policy B on `1.1.0-template` | 收斂為 1.2.0 單一權威；歷史註記保留 |
| E 衝突 | — | 無；未 STOP |

---

## T01 實作紀錄（歷史；1.1.0-template）

- Template Repository：`https://github.com/poyu88/python-engineering-template`
- Template Commit SHA：`9bb9cb2a8bb4689533c4b1a3cbf517f2af1fb704`
- Standards Version：`1.1.0-template`
- Template Tag：`v1.1.0` → 同 SHA（已核對）
- Consuming project：`stock_analysis`（獨立 Git；本輪 NOT_COMMITTED；無 remote）
- Overlay ZIP SHA-256：`1da502064e830af5560756b3caaa7df8a007d0babba643fb5ac21df1fbffe5e2`（32 files）
- 導入方式：`git archive` @ pin SHA → 新目錄 → `git init -b master`（無母版 remote）→ v0.2 overlay → 專案化最小 diff
- 驗證方法：對繼承檔做 SHA-256 比對（見 `_private_backups/.../EV-T01-INHERIT-HASH*.txt`）；品質工具逐項 exit code；**母版歷史 PASS 非本案成果**

## Inherited（內容與母版 pin SHA 一致）

| Path | Modification Reason | Verification |
|---|---|---|
| `AGENTS.md` | 直接繼承 | SHA MATCH |
| `docs/DEVELOPMENT_WORKFLOW.md` | 直接繼承 | SHA MATCH |
| `docs/CODING_STANDARDS.md` | 直接繼承 | SHA MATCH |
| `docs/AGENT_INTEGRITY.md` | 直接繼承 | SHA MATCH |
| `docs/BACKUP_AND_ARTIFACT_POLICY.md` | 直接繼承 | SHA MATCH |
| `docs/ENGINEERING_BACKLOG.md` | 直接繼承（通用 ENG；本案候選見 PROJECT_NOTES） | SHA MATCH |
| `docs/KNOWN_LIMITATIONS.md` | 直接繼承 | SHA MATCH |
| `docs/test/TDD.md` | 直接繼承 | SHA MATCH |
| `docs/test/templates/CR_TEMPLATE.md` 等 | 直接繼承 | SHA MATCH |
| `docs/test/evidence_manifest.template.json` | 直接繼承 | SHA MATCH |
| `.cursor/rules/*`、`.cursor/hooks.json`、`.cursor/BUGBOT.md` | 直接繼承 | SHA MATCH |
| `hooks/*` | 直接繼承 | SHA MATCH |
| `.github/workflows/pytest.yml`、PR Template | 直接繼承 | SHA MATCH |
| `.python-version` | 直接繼承（3.11） | SHA MATCH |
| `pyproject.toml` 品質工具段 | 保留 Ruff／Mypy strict／pytest branch 80% | 設定比對；未降門檻 |
| `tests/test_sensitive_hooks.py`、`tests/test_private_fixture_loader.py`、`tests/support/*` | 保留工程控制測試 | pytest PASS |

## Modified（專案化；最小必要）

| Path | Reason | Impact | Verification |
|---|---|---|---|
| `pyproject.toml` `[project]` | name／version／description → stock-analysis | 專案身份；工具門檻不變 | uv lock／sync；品質檢查 |
| `uv.lock` | 專案更名後 `uv lock` 正常流程 | 工具版本與母版 lock 關鍵套件一致（ruff／mypy／pytest…） | 版本 diff 空 |
| `README.md` | 專案說明與啟動契約 | 不覆寫治理權威檔 | 人工審查 |
| `CHANGELOG.md` | 本案 bootstrap＋保留母版 provenance 區段 | 區分來源歸屬 | 人工審查 |
| `STANDARDS_VERSION.md` | **追加** Project Adoption 段；不改母版契約欄位 | Tag 時序註記；VP 指向本案檔 | 人工審查 |
| `.gitignore` | 追加 `input/reference/**` 例外規則 | 原型不誤提交 | 路徑檢查 |
| `src/app/__init__.py` | 替換 demo import 為最小 provenance API | 修復 import FAIL | 重驗 PASS |
| `docs/prd/PRD.md` 等業務文件 | v0.2 overlay 覆蓋母版佔位 | 本案 DRAFT 規格 | overlay 檔數 32 |

## Added

| Path | Reason |
|---|---|
| `README_ADOPTION.md` | Overlay 導入指引 |
| `docs/spec/MODULE_DECOMPOSITION.md`、`DECISIONS_AND_HANDOFF.md` | 業務架構／決策 |
| `docs/tasks/*`（T01–T17、TASK_PLAN、AGENT_PROMPTS） | 任務拆解 |
| `docs/test/VALIDATION_PLAN.md`、`TDD_STATUS.md`、`INDEPENDENT_CR.md`、`UAT_STOCK_ANALYSIS.md` | 本案驗收紀錄（重建） |
| `docs/VERIFICATION_PENDING.md` | 本案 VP（非母版 VP） |
| `docs/audit/SOURCE_AUDIT.md`、`PROJECT_NOTES.md`、本檔更新 | 稽核 |
| `src/app/__main__.py` | 無副作用 bootstrap entry |
| `tests/test_package_bootstrap.py` | T01 bootstrap 測試（CR-01 後：CI 路徑結構 vs 私有 SHA 分離） |
| `input/reference/*` | 原型唯讀副本（py gitignored） |

## Removed

| Path | Reason | Risk control |
|---|---|---|
| `src/app/hello.py`、`demo_validate.py` | 非本產品需求 | 非弱化：另建 bootstrap 測試；保留 hooks 測試 |
| `tests/test_hello.py`、`test_demo_validate.py` | 隨 demo 移除 | Coverage 門檻維持 80%；實測 app branch ~92% |

## Historical evidence attribution

- `docs/audit/TEMPLATE_ACCEPTANCE.md`、`MIGRATION_MATRIX.md`、`STANDARDS_ALIGNMENT.md`：母版歷史摘要，**不得**當本案 PASS。
- 母版 CI／Independent CR：僅證明 template SHA；本案遠端 CI／CR＝PENDING。
