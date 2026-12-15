# 母版導入與文件對齊

## ENG-GOV-DELTA（Post-v1.2.0；進行中；與下方 Release Adoption 分列）

| 欄位 | 值 |
|---|---|
| Upstream Repository | `https://github.com/poyu88/python-engineering-template` |
| Upstream pin | `8d69dfaaa9cb22542f019293714e2997134ddea8` |
| Release Tag／peeled（不變） | `v1.2.0`／`0d854731875fd058874e884b0bc94b7561ef0fcb` |
| Standards Version（不變） | `1.2.0-template` |
| Mode | Post-release governance delta；ADOPT／ADAPT；非整檔覆蓋 |
| Overall status | **IN PROGRESS**（不得宣稱完整 Delta Adoption CLOSED） |
| OD-04／永久封存 | **PENDING** |

### PR-1 — CI checkout pin

| 欄位 | 值 |
|---|---|
| PR | [#17](https://github.com/poyu88/stock_analysis/pull/17) |
| Candidate | `203b244f04a600c59c6aaf2448ae14240f7c3971` |
| Merge | `35be9acda61a6204fa87b2c9fa6fc30cd66b0362` |
| PR CI／master CI | `49432690617`／`49449273732` |
| Independent CR | **PASS WITH NOTES** |
| 技術驗收 | **PASS** |
| 永久封存／正式 Closeout | **PENDING** |

### PR-2 — SECURITY_POLICY／四角色／Backup §7

| 欄位 | 值 |
|---|---|
| PR | [#18](https://github.com/poyu88/stock_analysis/pull/18) |
| Failed Candidate／原 ICR | `4d0303f…`／**FAIL**（F-01；報告保留） |
| R1 Candidate／Delta Review | `f388a28…`／**PASS WITH NOTES** |
| R1 CI／Merge／master CI | `49456413903`／`6ffb3db…`／`49458804290` SUCCESS |
| 技術驗收 | **PASS**；SECURITY_POLICY **已生效** |
| N-R1-01 | Owner 裁決已生效；文件同步見 PR-3（待 ICR 確認 RESOLVED） |
| 永久封存／正式 Closeout | **PENDING** |

### PR-3 — Backup §1～§3／Adoption 追溯／N-R1-01 同步

| 欄位 | 值 |
|---|---|
| 範圍 | Backup Policy 長期 Temp／命名 §3；Workflow N-R1-01；STANDARDS／TEMPLATE_ADOPTION／CHANGELOG／README 導航 |
| 防回歸 | **保留** PR-2 R1：清理對象／執行者分列、§7.3 八項、§7.5、移交≠清理授權、Backup／Project／uv Cache／他專案禁令 |
| Candidate／CI／Merge／Acceptance | **不預填**本 Commit 自身結果 |
| 狀態 | **IN PROGRESS** |
| PR-4 範圍（本輪不做） | 完整 D-01～D-21 適用性矩陣、T10 契約增補 |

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
