# T07｜Session、重算與復原

- 狀態：NOT_STARTED
- 對應需求：FR-06
- 前置依賴：T03,T06
- 驗收矩陣：V06/V14

## 輸入格式
snapshot、config、event log、revision。欄位定義以 `../spec/SPEC.md` 為準，缺欄或未核准的政策不得自行補造。

## 輸出格式
committed Session、undo history、差異報告；成功與錯誤採明確契約，保留可追溯版本及必要欄位。

## 實作範圍
集中狀態提交；參數調整保留或經確認重設手動事件；最多30步；防 stale click；換股票/區間提示。

## 驗收條件
undo 還原設定與點位；無效事件不增歷史；載入失敗與取消保持舊 active query；過期事件拒絕。

## 依賴及禁止事項
先核對前置任務實際證據與授權；P0 不做資料庫持久化；D03/D05 需確認。

## 品質及交接
- 開工：讀 AGENTS.md、PRD、SPEC、Workflow、Coding Standards、TDD、Integrity、Pending 及相關任務；核對 repo、branch、HEAD、工作樹及 Owner 授權，不擴大範圍。
- TDD：依核准契約記錄 RED → GREEN → REFACTOR → REGRESSION；既有原型特徵化不是當次 RED。測試預期獨立於 SUT；合成資料清楚標記、不得冒充真實 UAT。
- 正式工具：依 [VALIDATION_PLAN](../test/VALIDATION_PLAN.md) 逐項執行 locked Ruff lint、format check、strict Mypy、pytest＋80% app branch coverage；記錄實際命令、exit code、摘要、證據與工程四態。
- 初始驗收：PENDING。缺條件登記 [VERIFICATION_PENDING](../VERIFICATION_PENDING.md)，寫明 Reason、Evidence、Next Action；已證實 FAIL 保留。更新 TDD_STATUS 及交接；自檢非 Independent CR。
- Commit／Push／PR／Merge／Tag 各自授權；禁止 Force Push、擅自啟動 DEFERRED、降低品質門檻、讀寫正式資料或建 Overall 聚合器。
