# T03｜行情下載及標準化

- 狀態：NOT_STARTED
- 對應需求：FR-01
- 前置依賴：T02
- 驗收矩陣：V01

## 輸入格式
MarketQuery、provider 回應。欄位定義以 `../spec/SPEC.md` 為準，缺欄或未核准的政策不得自行補造。

## 輸出格式
MarketSnapshot 或 typed error；成功與錯誤採明確契約，保留可追溯版本及必要欄位。

## 實作範圍
封裝 yfinance；選取正確 ticker 欄位；正規化交易日與 OHLC；保存來源、快照資訊、品質旗標。

## 驗收條件
單層/MultiIndex 與有效資料一致；錯誤 ticker、空回應、逾時、非法 OHLC 可辨；重複日期不無聲吞掉；UAT 以真實快照對照。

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
