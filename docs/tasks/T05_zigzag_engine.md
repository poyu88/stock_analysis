# T05｜ZigZag 自動轉折引擎

- 狀態：NOT_STARTED
- 對應需求：FR-04
- 前置依賴：T02
- 驗收矩陣：V04

## 輸入格式
MarketSnapshot、threshold 小數。欄位定義以 `../spec/SPEC.md` 為準，缺欄或未核准的政策不得自行補造。

## 輸出格式
具 status 與確認日的 PivotSet；成功與錯誤採明確契約，保留可追溯版本及必要欄位。

## 實作範圍
重構單一 ZigZag；分離 high/low 索引；檢查門檻；記錄同 K 棒歧義；保留末端暫定。

## 驗收條件
門檻邊界、空/短資料、初始極值與日期一致、末點暫定；無未來資訊假冒當日確認；D02 核准後再正式驗收。

## 依賴及禁止事項
先核對前置任務實際證據與授權；不處理手動點或自動交易；不虛構日內順序。

## 品質及交接
- 開工：讀 AGENTS.md、PRD、SPEC、Workflow、Coding Standards、TDD、Integrity、Pending 及相關任務；核對 repo、branch、HEAD、工作樹及 Owner 授權，不擴大範圍。
- TDD：依核准契約記錄 RED → GREEN → REFACTOR → REGRESSION；既有原型特徵化不是當次 RED。測試預期獨立於 SUT；合成資料清楚標記、不得冒充真實 UAT。
- 正式工具：依 [VALIDATION_PLAN](../test/VALIDATION_PLAN.md) 逐項執行 locked Ruff lint、format check、strict Mypy、pytest＋80% app branch coverage；記錄實際命令、exit code、摘要、證據與工程四態。
- 初始驗收：PENDING。缺條件登記 [VERIFICATION_PENDING](../VERIFICATION_PENDING.md)，寫明 Reason、Evidence、Next Action；已證實 FAIL 保留。更新 TDD_STATUS 及交接；自檢非 Independent CR。
- Commit／Push／PR／Merge／Tag 各自授權；禁止 Force Push、擅自啟動 DEFERRED、降低品質門檻、讀寫正式資料或建 Overall 聚合器。
