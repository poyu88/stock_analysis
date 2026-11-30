# T03｜行情下載及標準化

- 狀態：**CLOSED**（PR #2 MERGED；master CI SUCCESS）
- 對應需求：FR-01
- 前置依賴：T02
- 驗收矩陣：V01（局部：日期／OHLC／session；Volume／完整 V01 仍 PENDING）
- Reviewed／UAT Head：`c6b7c93073d9c6f85d3cc1ec5c45bfaca19eba76`
- 原 Independent CR Head：`8ec1a6607b1d6b25e7fc8bd8230d4c8ce93d1d8f`
- Merge SHA：`971d6593983d7d262585265a17fe97b61e4b6ebb`
- master CI：Run `46284097177` SUCCESS
- PR：https://github.com/poyu88/stock_analysis/pull/2

## 輸入格式
MarketQuery、provider 回應。欄位定義以 `../spec/SPEC.md` 為準，缺欄或未核准的政策不得自行補造。

## 輸出格式
MarketSnapshot 或 typed error；成功與錯誤採明確契約，保留可追溯版本及必要欄位。

## 實作範圍
封裝 yfinance；選取正確 ticker 欄位；正規化交易日與 OHLC；保存來源、快照資訊、品質旗標。

## 驗收條件
單層/MultiIndex 與有效資料一致；錯誤 ticker、空回應、逾時、非法 OHLC 可辨；重複日期不無聲吞掉；UAT 以真實快照對照。

## 本輪完成摘要（2026-11-29）

- 新增 `src/app/market/__init__.py`、`provider.py`、`yahoo.py`、`normalize.py`。
- `fetch_snapshot(query) -> MarketSnapshot`：錯誤時統一 raise `DomainError`。
- 落地 D07（P0）：
  - `period` 僅 `6mo/1y/2y/3y`
  - `interval` 僅 `1d`
  - `auto_adjust=False`
  - `adjustment_mode="raw"`
  - 市場範圍：`.TW/.TWO/^TWII`
- VP-018：
  - `SUCCESS_WITH_DATA`：非空有效 bars
  - `SUCCESS_NO_DATA`：僅在 adapter 提供 `no_data_confirmed=True`
  - 空回應原因不明時回 `PROVIDER_UNAVAILABLE`（不冒充成功）
- VP-022：
  - Normalizer：排序、重複日期拒絕、生成連續 `bar_idx`
  - Domain（MarketSnapshot）新增集合不變性驗證（遞增唯一日期、0 起連續索引、actual range 對齊）
- Snapshot ID：
  - canonical payload + UTF-8 + sorted JSON + SHA-256
  - 不納入 `fetched_at`，相同識別內容產生相同 ID

## Owner Review Remediation（2026-11-29）

- OR-T03-N1：Yahoo Adapter 新增第三方 timeout/network 例外映射（requests/curl-cffi + built-in），Provider 移除重複分類。
- OR-T03-N2：Volume 契約強化為「非負整數或合法缺失」，拒絕小數截斷、負值、bool、Infinity。
- OR-T03-N3：新增獨立 Golden Case（手工 canonical JSON + SHA-256），保留原一致性測試並更名。
- OR-T03-N4：保存修復前 RED（業務缺陷）與修復後 GREEN/REGRESSION 證據，並在 TDD_STATUS 以正確分類記錄。
- OR-T03-N5：Provider 補回 Adapter 呼叫邊界錯誤契約（DomainError passthrough、Timeout/Connection、`ADAPTER_ERROR`）。
- OR-T03-N6：新增 object/callable 對稱邊界回歸測試，並驗證不攔截 `KeyboardInterrupt`/`SystemExit`。

## D08／UAT-T03-F1 Session Remediation（2026-11-29）

- 新增 `src/app/market/session.py`：可注入 `TradingSessionCalendar`、`LookupTradingSessionCalendar`、`apply_session_filter`。
- `MarketDataProvider` 支援 `session_calendar`；排除已確認非交易日、重編號 `bar_idx`、`NON_TRADING_BAR_EXCLUDED`、`SessionFilterReport`。
- **不**硬編碼單一 `2026-10-23`；**不**僅以 Volume=0／OHLC 相同排除；**不**新增第三方依賴。
- 單元測試覆蓋週末／假日／颱風、合法零成交與扁平交易日保留、日曆不完整拒絕、Identity。
- 固定 UAT 重播：2330／3105 排除休市幽靈棒後與官方日期集合對齊；歷史 F1 FAIL 保留。
- 後續 T04～T17 契約已於 SPEC §13／PRD D08 增補，本輪不實作。

## D08 Analysis-ready Contract Completion（2026-11-29）

- `fetch_snapshot(purpose="analysis")` 預設要求可信 `session_calendar`。
- `purpose="diagnostic"` 允許未驗證 bars，標記 `DIAGNOSTIC_ONLY`／`SESSION_UNVALIDATED`。
- 新增 `CoveredTradingDaysCalendar`／`calendar_from_official_trading_days`／`require_analysis_ready_snapshot`。
- `SessionFilterReport.snapshot_id` 與 Snapshot 建立最小追溯關聯。
- Lookup 未列 weekday 預設為 UNKNOWN（不得默認為已確認交易日）。
- F1 歷史 FAIL 保留；正式解除仍待 Owner。

## Owner Final Acceptance（2026-11-30；合併前）

- Independent Re-Review：**PASS WITH NOTES** @ `c6b7c93…`（原 CR @ `8ec1a66…` 保留）。
- 正式 UAT：**12／12 analysis-ready PASS**；固定 F1 重播 PASS。
- F1／VP-026：Merge 阻擋**正式解除**；Historical FAIL 永久保留；Findings Resolution＝RESOLVED。
- OR-T03-N1～N6：RESOLVED；CR-T03-N1～N4／CR-D08-N1～N3：OPEN／非阻擋。
- 非阻擋 PENDING：VP-027 Volume、VP-028 長期日曆、VP-018 真實 NO_DATA、VP-015 D01／D04、VP-011 完整產品 UAT。
- 完整 V01：**不得**標 PASS（Volume 等子項未完）。
- PR #2：授權 Merge Commit（前置條件齊備後）；本輪不改業務程式、不開始 T04。

## Closeout（2026-11-30；追加，不覆寫上列合併前敘述）

- PR #2 **MERGED**；Merge Commit `971d6593983d7d262585265a17fe97b61e4b6ebb`。
- master Push CI Run `46284097177` **SUCCESS**（`headSha`＝Merge SHA）。
- 任務狀態：**CLOSED**。
- UAT-T03-F1 Findings Resolution＝**RESOLVED**；VP-026＝**PASS**；Historical FAIL 列永久保留。
- Remaining Pending（非阻擋）：VP-027 Volume、VP-028 長期日曆、VP-018 真實 NO_DATA、VP-015 D01／D04、VP-011 完整產品 UAT；完整 V01 PENDING。
- CR Notes 維持 OPEN／非阻擋：CR-T03-N1～N4、CR-D08-N1～N3。
- 不重開 T03；不另開 T03 PR；不順便修復非阻擋技術債。

## 依賴及禁止事項

先核對前置任務實際證據與授權；不自行填補缺 K 棒；不宣稱即時；實際網路測試需允許。

## T03 Preflight 必查（來自 T02 Independent CR Note CR-T02-N2）

在開始實作前確認（**本檔僅登記；不等於授權開工**）：

1. SPEC「bar_idx 0 起連續」對多根 bars 的實際契約依據。
2. 連續性／日期遞增責任屬 M01 資料契約或 M02 normalize。
3. 缺失交易日及資料缺口的處理與 quality_flags。
4. 必要測試及獨立預期結果（合成資料可標示）。

見 `docs/VERIFICATION_PENDING.md` VP-022。不得在 T02 結案時提前改 Snapshot 行為。

## 品質及交接
- 開工：讀 AGENTS.md、PRD、SPEC、Workflow、Coding Standards、TDD、Integrity、Pending 及相關任務；核對 repo、branch、HEAD、工作樹及 Owner 授權，不擴大範圍。
- TDD：依核准契約記錄 RED → GREEN → REFACTOR → REGRESSION；既有原型特徵化不是當次 RED。測試預期獨立於 SUT；合成資料清楚標記、不得冒充真實 UAT。
- 正式工具：依 [VALIDATION_PLAN](../test/VALIDATION_PLAN.md) 逐項執行 locked Ruff lint、format check、strict Mypy、pytest＋80% app branch coverage；記錄實際命令、exit code、摘要、證據與工程四態。
- 初始驗收：PENDING。缺條件登記 [VERIFICATION_PENDING](../VERIFICATION_PENDING.md)，寫明 Reason、Evidence、Next Action；已證實 FAIL 保留。更新 TDD_STATUS 及交接；自檢非 Independent CR。
- Commit／Push／PR／Merge／Tag 各自授權；禁止 Force Push、擅自啟動 DEFERRED、降低品質門檻、讀寫正式資料或建 Overall 聚合器。
