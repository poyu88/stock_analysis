# 母版導入與文件對齊（T01 實作紀錄）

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
