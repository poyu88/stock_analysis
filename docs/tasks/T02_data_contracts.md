# T02｜共用資料契約

- 狀態：CLOSED（PR #1 MERGED；master 已對齊 Merge Commit）
- 對應需求：NFR-02/03
- 模組：M01
- 前置依賴：T01（CLOSED @ `5a34bd0…`）
- 驗收矩陣：V01/V03/V08/V14（**僅契約子項**；非完整 FR／UAT）
- Feature Branch：`feature/t02-data-contracts`（起點 `5a34bd0…`）

## 輸入格式
PRD、SPEC 及決策登錄。欄位定義以 `../spec/SPEC.md` 為準，缺欄或未核准的政策不得自行補造。

## 輸出格式
models/errors/contract tests；成功與錯誤採明確契約，保留可追溯版本及必要欄位。

## 實作範圍
定義 MarketQuery、Bar、MarketSnapshot、Pivot、**AnalysisConfig**、**EditCommand**、Session、Trade、OpeningPosition、CostPolicy、PnlRow、WaveRow；固定 schema、enum、nullable、驗證及 JSON 序列化。

### Owner 範圍裁示（2026-11-29；已納入本輪）

1. **AnalysisConfig／EditCommand**：納入 T02 最小資料契約（Session／後續 M04 需要）；**不**實作編輯引擎、undo、補點、tombstone 套用、衝突處理、revision 引擎或持久化。
2. **WaveRow**：建立資料結構與空 schema；**不**實作波段演算法／散佈圖／T14–T16。
3. **CostPolicy／Trade／OpeningPosition／PnlRow**：建立契約；D01／D04 **未**核准；不實作成本／損益引擎；不套用 trading_report FIFO。
4. **ZigZag threshold**：內部統一小數比例（例：5% = `0.05`）；JSON 往返不得變成 `5` 或 `"5%"`。`change_pct`／`retrace_pct` **不**自動套用同一規則（見 PENDING）。

## 驗收條件
非法日期、OHLC、型別或數字拒絕；空表保留欄位；threshold 單位一致；序列化往返不遺失版本或欄位。

## 依賴及禁止事項
先核對前置任務實際證據與授權；不得抓價、啟動 UI 或自行核准成本政策。本輪不新增第三方業務依賴。

## 本機品質結果（摘要；細節見 TDD_STATUS）

### 初始實作（歷史）

| Check | Exit | Status |
|---|---:|---|
| pytest | 0 | PASS（54 passed；86.32%） |

證據：`…/20261129_t02_data_contracts/evidence/`

### Owner Review Remediation（現行）

| Check | Exit | Status |
|---|---:|---|
| `uv sync --locked --dev` | 0 | PASS |
| `uv run --locked ruff check .` | 0 | PASS |
| `uv run --locked ruff format --check .` | 0 | PASS |
| `uv run --locked mypy` | 0 | PASS |
| `uv run --locked pytest` | 0 | PASS（**61 passed**；branch cover **87.91%**） |
| ISO（無私有原型副本） | 0 | PASS（60 passed + 1 skipped；非 Git clean clone） |

證據根：`_private_backups/stock_analysis/20261129_t02_or_remediation/evidence/`
Findings 追蹤：`docs/test/OWNER_REVIEW_T02_FINDINGS.md`  
Independent CR：`docs/test/INDEPENDENT_CR.md`（T02）；Verdict＝PASS WITH NOTES；Owner Acceptance＝2026-11-29  
T02 獨立人工 UAT：**N/A**（契約模組；見 VP-023）；完整產品 UAT／VP-011：**PENDING**  
Notes（非阻擋）：CR-T02-N1（`_parse_decimal` except）、CR-T02-N2（bar_idx 連續性→T03／VP-022）

## 品質及交接
- 開工：讀 AGENTS.md、PRD、SPEC、Workflow、Coding Standards、TDD、Integrity、Pending 及相關任務；核對 repo、branch、HEAD、工作樹及 Owner 授權，不擴大範圍。
- TDD：依核准契約記錄 RED → GREEN → REFACTOR → REGRESSION；既有原型特徵化不是當次 RED。測試預期獨立於 SUT；合成資料清楚標記、不得冒充真實 UAT。
- 正式工具：依 [VALIDATION_PLAN](../test/VALIDATION_PLAN.md) 逐項執行 locked Ruff lint、format check、strict Mypy、pytest＋80% app branch coverage；記錄實際命令、exit code、摘要、證據與工程四態。
- 初始驗收：本機工具 **PASS**；遠端 CI／Independent CR／UAT **PENDING**。缺條件登記 [VERIFICATION_PENDING](../VERIFICATION_PENDING.md)。自檢非 Independent CR。
- Commit／Push／PR／Merge／Tag 各自授權；禁止 Force Push、擅自啟動 DEFERRED、降低品質門檻、讀寫正式資料或建 Overall 聚合器。

## Merge / Closeout 追加（2026-11-29）

- PR：[#1](https://github.com/poyu88/stock_analysis/pull/1)（MERGED）
- Merge Commit：`e502c78ead439b0f571e76bd4d51d77e2bd94bb6`
- T02 Merge Final Head：`9ff1549a39b7ed793c5b81ccb4c5630b97cb8c20`
- master 基準：`e502c78...`（local `HEAD` 與 `origin/master` 一致）
- master CI Run：`46263817040`（success，交接紀錄）
- CR Notes 狀態：
  - `CR-T02-N1`：OPEN／非阻擋（保留）
  - `CR-T02-N2`：OPEN／非阻擋，已在 T03 實作 VP-022 對應修補
