# TDD Status｜股票分析專案

本檔只記真實執行結果。

---

## T02 現況摘要（2026-11-29；含 Owner Review Remediation）

| 項目 | 值 |
|---|---|
| Branch | `feature/t02-data-contracts`（起點 `5a34bd0…`） |
| Commit | **`NOT_COMMITTED`**（Owner 尚未授權 Commit） |
| 測試檔 | `tests/test_domain_models.py`（合成資料；非真實行情／UAT） |
| 全庫 pytest（Remediation 後） | **61 passed**；branch cover **87.91%** |
| ISO（無私有原型副本） | **60 passed + 1 skipped**（skip＝原型 SHA；≠完整性 PASS） |
| 第三方業務依賴 | 無新增 |
| Findings | OR-T02-N1～N4 → **RESOLVED**；CR-T02-N1／N2 → OPEN／非阻擋 |
| Independent CR | **PASS WITH NOTES**；Owner Acceptance 2026-11-29；Reviewed Head `edac0d4…` |
| VP-020a／b | **PASS**（工程四態；Verdict 本身為 CR 三態） |
| T02 獨立 UAT | **N/A**（VP-023）；完整產品 UAT／VP-011 **PENDING** |

### T02 初始實作工具回歸（歷史保留）

| 檢查 | Command | Exit Code | Status | Evidence |
|---|---|---|---|---|
| Sync | `uv sync --locked --dev` | 0 | PASS | `…/20261129_t02_data_contracts/evidence/EV-T02-UV-SYNC.txt` |
| Lint | `uv run --locked ruff check .` | 0 | PASS | `EV-T02-RUFF-CHECK.txt` |
| Format | `uv run --locked ruff format --check .` | 0 | PASS | `EV-T02-RUFF-FORMAT.txt` |
| Mypy | `uv run --locked mypy` | 0 | PASS | `EV-T02-MYPY.txt` |
| pytest＋branch cov | `uv run --locked pytest` | 0（**54 passed**；86.32%） | PASS | `EV-T02-PYTEST.txt` |

### T02 初始 TDD 筆記（真實；分類更正）

| 步驟 | 說明 | 狀態／分類 |
|---|---|---|
| 初始化失敗 | `app.domain` 不存在 → collect `ModuleNotFoundError` | **import／模組尚未建立**（保留真實輸出；**不**宣稱完整行為 RED） |
| GREEN | 新增 domain 套件；既有契約測試通過 | PASS |
| REFACTOR | StrEnum、JSON、Date 別名等 | PASS |
| REGRESSION | 當時全庫 54 passed | PASS |

### T02 Owner Review Remediation TDD（OR-T02-N1／N2／N4；真實行為 RED）

| 步驟 | 說明 | Evidence | 狀態 |
|---|---|---|---|
| RED | 缺 `bar_idx` → `KeyError`；`bool("false")` 寬鬆通過；非法 Enum → `ValueError` | `…/20261129_t02_or_remediation/evidence/EV-OR-T02-RED-BEFORE.txt` | FAIL（預期） |
| GREEN | `_require_field`／`_require_bool`／`_require_enum` 最小修復 | 程式 diff | PASS |
| REGRESSION | DEV 61 passed；ISO 60p+1s；ruff／format／mypy 0 | `EV-OR-T02-*` | PASS |

---

## T01 現況摘要（2026-11-29 最終修復後；歷史保留）

### 目前有效測試清單（`pytest --collect-only`）

**`tests/test_package_bootstrap.py`（7）**

1. `test_import_app_exposes_version_and_template_provenance`
2. `test_import_app_does_not_bind_network_or_dash_modules`
3. `test_main_module_import_does_not_start_server`
4. `test_runtime_python_is_3_11`
5. `test_prototype_reference_path_is_outside_app_package`（CI 結構；不要求私有檔）
6. `test_prototype_reference_sha256_when_private_copy_present`（私有完整性；缺檔 skip≠PASS）
7. `test_uv_reports_python_3_11`

**`tests/test_private_fixture_loader.py`（2）** — 母版契約；`load_private_text` 真呼叫

8. `test_missing_private_fixture_is_unavailable_not_pass`
9. `test_existing_private_fixture_loads`

**`tests/test_sensitive_hooks.py`（17）** — 工程控制（含 parametrize）

全庫合計：**26** collected（CR-03 後移除無效 bootstrap 內聯 raise 測試）。

### 名稱／數量對照（CR-02）

| 時期 | Bootstrap 相關敘述 | 全庫約數 | 備註 |
|---|---|---|---|
| T01 初建歷史 | 「6 tests in `test_package_bootstrap.py`」；全庫 25 | 25 | **歷史保留**；當時含 `test_prototype_reference_is_outside_app_package`（內含 `is_file`）等 6 項 |
| CR-01 修復後 | path／SHA／unavailable 拆分；bootstrap 8；全庫 27 | 27 | **歷史保留**；含無效 `test_missing_prototype_uses_private_fixture_unavailable_contract`（內聯 raise） |
| 本輪現況 | bootstrap **7**；全庫 **26** | 26 | 移除無效 unavailable 測試；契約改沿用 `test_private_fixture_loader.py` |

舊名 → 新名：

| 舊（歷史） | 現況 |
|---|---|
| `test_prototype_reference_is_outside_app_package`（含 `is_file`） | **更名為** `test_prototype_reference_path_is_outside_app_package`（僅路徑結構；不要求檔案存在）。缺陷重現證據仍保留舊名稱與舊行為描述（CR-02-N1） |
| （無） | `test_prototype_reference_sha256_when_private_copy_present`（CR-01 新增） |
| `test_missing_prototype_uses_private_fixture_unavailable_contract` | **已移除**（CR-03）；改依 `test_missing_private_fixture_is_unavailable_not_pass` |

### DEV vs ISO（預期）

| 環境 | 預期 |
|---|---|
| DEV（有原型） | 26 passed；SHA 測試執行並比對 `767574…` |
| ISO（無原型） | 25 passed + 1 skipped（SHA 私有項；skip≠來源完整性 PASS） |

---

## 工具回歸（T01 完成時）— 歷史保留

| 檢查 | Command | Exit Code | Status | Evidence |
|---|---|---|---|---|
| Sync | `uv sync --locked --dev` | 0 | PASS | `_private_backups/stock_analysis/20261129_t01_bootstrap/evidence/EV-T01-UV-SYNC.txt` |
| Lint | `uv run --locked ruff check .` | 0 | PASS | `EV-T01-RUFF-CHECK-RECHECK.txt` |
| Format | `uv run --locked ruff format --check .` | 0（首次 1 後已修） | PASS | `EV-T01-RUFF-FORMAT.txt`（FAIL 歷史）＋`EV-T01-RUFF-FORMAT-RECHECK.txt` |
| Mypy | `uv run --locked mypy` | 0 | PASS | `EV-T01-MYPY-RECHECK.txt` |
| pytest＋branch cov | `uv run --locked pytest` | 0（**25 passed**；app branch cover 92.31%） | PASS | `EV-T01-PYTEST-REGRESSION.txt` |

## T01 缺陷重現與修復（非虛構 RED）— 歷史保留

| 步驟 | 說明 | 證據 | 狀態 |
|---|---|---|---|
| Defect reproduce | `import app` → `ModuleNotFoundError: app.demo_validate` | `EV-T01-IMPORT-FAIL-before.txt` exit 1 | FAIL（歷史保留） |
| Fix | 重寫最小 `src/app`；新增 bootstrap tests | 工作樹 | — |
| Re-verify | import PASS | `EV-T01-IMPORT-PASS-after.txt` | PASS |
| Characterization／bootstrap tests | provenance、無 dash/yfinance、Python 3.11、原型在套件外 | pytest **6 tests** in `test_package_bootstrap.py`（**當時數量**） | PASS |
| Regression | 含 hooks／private fixture 共 **25 tests**（**當時數量**） | `EV-T01-PYTEST-REGRESSION.txt` | PASS |

## CR-01 Remediation（2026-11-29）— 歷史保留

| 步驟 | Environment | Command | Exit | Status | Evidence |
|---|---|---|---|---|---|
| Defect reproduce | ISO_NO_PROTOTYPE | `pytest …::test_prototype_reference_is_outside_app_package` | 1 | FAIL（歷史保留） | `EV-CR01-BEFORE-ISO-PYTEST.txt` |
| Fix | DEV | 拆分 CI 路徑／私有 SHA／unavailable | — | — | `tests/test_package_bootstrap.py` |
| DEV regression | DEV | 全套工具 | 0 | PASS | `EV-CR01-DEV-*-RECHECK.txt`（**27 passed**；當時） |
| ISO regression | ISO | 全套工具 | 0 | PASS | `EV-CR01-ISO*-RECHECK.txt`；7 passed + 1 skipped（當時 bootstrap） |

## CR-02／CR-03 最終修復回歸（2026-11-29 追加）

| Env | Sync | Ruff | Format | Mypy | Pytest | Evidence |
|---|---|---|---|---|---|---|
| DEV | 0 | 0 | 0 | 0 | 0（**26 passed**；cover 92.31%） | `…/20261129_t01_final_remediation/evidence/EV-FINAL-DEV-*` |
| ISO_NO_PROTOTYPE | 0 | 0 | 0 | 0 | 0（**25 passed, 1 skipped**） | `EV-FINAL-ISO-*` |

Worktree 識別：見私人證據 `…/20261129_t01_final_remediation/evidence/WORKTREE_MANIFEST.md`（避免將 content SHA 寫回 tracked 文件造成循環雜湊）。

## 遠端 GitHub Actions（Initial Commit；2026-11-29）

| 項目 | 值 |
|---|---|
| Workflow | Python CI（`.github/workflows/pytest.yml`） |
| Run ID | `46246159328` |
| URL | https://github.com/poyu88/stock_analysis/actions/runs/46246159328 |
| Event／Branch | `push`／`master` |
| Head SHA | `7653bb103dfc6fbd2bce00c263783c5743fc281e` |
| Native status／conclusion | completed／**success** |
| Jobs | `ruff`（lint＋format）／`mypy`／`pytest`（含 branch coverage）皆 **success** |
| Engineering VP-001b | **PASS**（僅此 SHA；非母版／本機結果替代） |
| Note | 本段為遠端證據登錄；結案文件更新若產生本機 diff，**尚未**授權 Commit／Push |

## 尚未執行（維持 PENDING）

產品功能 TDD（行情／極值／ZigZag／編輯／PnL／Dash）尚未開始；不得填寫虛構測試數字。
