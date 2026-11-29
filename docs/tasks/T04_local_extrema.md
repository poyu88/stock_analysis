# T04｜固定視窗局部極值

- 狀態：NOT_STARTED
- 對應需求：FR-03
- 前置依賴：T02
- 驗收矩陣：V03

## 輸入格式
MarketSnapshot、正整數 window。欄位定義以 `../spec/SPEC.md` 為準，缺欄或未核准的政策不得自行補造。

## 輸出格式
具 window/status/confirmed_at 的 PivotSet；成功與錯誤採明確契約，保留可追溯版本及必要欄位。

## 實作範圍
保留原型 High>=/Low<= 規則，完整左右窗口、邊界與平台處理；不同 window 獨立；同日雙型可保留。

## 驗收條件
獨立案例確認高低點價格/日期/確認日、短序列、相等平台、末端狀態；D02 未核准不做正式規則驗收。

## 依賴及禁止事項
先核對前置任務實際證據與授權；不強制高低交替，不計算 ZigZag。

## 品質及交接
- 開工：讀 AGENTS.md、PRD、SPEC、Workflow、Coding Standards、TDD、Integrity、Pending 及相關任務；核對 repo、branch、HEAD、工作樹及 Owner 授權，不擴大範圍。
- TDD：依核准契約記錄 RED → GREEN → REFACTOR → REGRESSION；既有原型特徵化不是當次 RED。測試預期獨立於 SUT；合成資料清楚標記、不得冒充真實 UAT。
- 正式工具：依 [VALIDATION_PLAN](../test/VALIDATION_PLAN.md) 逐項執行 locked Ruff lint、format check、strict Mypy、pytest＋80% app branch coverage；記錄實際命令、exit code、摘要、證據與工程四態。
- 初始驗收：PENDING。缺條件登記 [VERIFICATION_PENDING](../VERIFICATION_PENDING.md)，寫明 Reason、Evidence、Next Action；已證實 FAIL 保留。更新 TDD_STATUS 及交接；自檢非 Independent CR。
- Commit／Push／PR／Merge／Tag 各自授權；禁止 Force Push、擅自啟動 DEFERRED、降低品質門檻、讀寫正式資料或建 Overall 聚合器。
