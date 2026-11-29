# T08｜K 線與高低點繪圖

- 狀態：NOT_STARTED
- 對應需求：FR-02/03/04
- 前置依賴：T02
- 驗收矩陣：V02/V03/V04

## 輸入格式
MarketSnapshot、PivotSet、可選 Indicators。欄位定義以 `../spec/SPEC.md` 為準，缺欄或未核准的政策不得自行補造。

## 輸出格式
Plotly Figure；成功與錯誤採明確契約，保留可追溯版本及必要欄位。

## 實作範圍
製作 K 線、圖層、真實價格 hover、交易日軸、紅漲綠跌、點擊識別及 uirevision。

## 驗收條件
trace OHLC 和 snapshot 一致；不同序列可區分；點位價不使用偏移值當資料；空態、縮放與舊股票標籤正確。

## 依賴及禁止事項
先核對前置任務實際證據與授權；不讀網路、不在圖內計算點位；實際瀏覽器行為於 T13。

## 品質及交接
- 開工：讀 AGENTS.md、PRD、SPEC、Workflow、Coding Standards、TDD、Integrity、Pending 及相關任務；核對 repo、branch、HEAD、工作樹及 Owner 授權，不擴大範圍。
- TDD：依核准契約記錄 RED → GREEN → REFACTOR → REGRESSION；既有原型特徵化不是當次 RED。測試預期獨立於 SUT；合成資料清楚標記、不得冒充真實 UAT。
- 正式工具：依 [VALIDATION_PLAN](../test/VALIDATION_PLAN.md) 逐項執行 locked Ruff lint、format check、strict Mypy、pytest＋80% app branch coverage；記錄實際命令、exit code、摘要、證據與工程四態。
- 初始驗收：PENDING。缺條件登記 [VERIFICATION_PENDING](../VERIFICATION_PENDING.md)，寫明 Reason、Evidence、Next Action；已證實 FAIL 保留。更新 TDD_STATUS 及交接；自檢非 Independent CR。
- Commit／Push／PR／Merge／Tag 各自授權；禁止 Force Push、擅自啟動 DEFERRED、降低品質門檻、讀寫正式資料或建 Overall 聚合器。
