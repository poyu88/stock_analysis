# T17｜整合回歸、UAT 與交接

- 狀態：NOT_STARTED
- 對應需求：全需求
- 前置依賴：T13-B（完整 P0 UI 整合）；P1若納入則 T14–T16
- 驗收矩陣：V01–V14

## 輸入格式
前置實作、VALIDATION_PLAN 驗收矩陣、真實行情/交易、核准決策。欄位定義以 `../spec/SPEC.md` 為準，缺欄或未核准的政策不得自行補造。

## 輸出格式
測試報告、證據清單、缺口與交接；成功與錯誤採明確契約，保留可追溯版本及必要欄位。

## 實作範圍
依 V01–V14 分項執行；留存版本、命令、可信資料與獨立預期；P0/P1 分開；缺規則或真實資料記 PENDING。

## 驗收條件
每項可追溯，所有必要 P0 PASS 才能提出發布審查；未執行不得 PASS；原始來源無變更。

## 依賴及禁止事項
先核對前置任務實際證據與授權；不合併 PR、不調整既有門檻、不操作正式 DB。

## 品質及交接
- 開工：讀 AGENTS.md、PRD、SPEC、Workflow、Coding Standards、TDD、Integrity、Pending 及相關任務；核對 repo、branch、HEAD、工作樹及 Owner 授權，不擴大範圍。
- TDD：依核准契約記錄 RED → GREEN → REFACTOR → REGRESSION；既有原型特徵化不是當次 RED。測試預期獨立於 SUT；合成資料清楚標記、不得冒充真實 UAT。
- 正式工具：依 [VALIDATION_PLAN](../test/VALIDATION_PLAN.md) 逐項執行 locked Ruff lint、format check、strict Mypy、pytest＋80% app branch coverage；記錄實際命令、exit code、摘要、證據與工程四態。
- 初始驗收：PENDING。缺條件登記 [VERIFICATION_PENDING](../VERIFICATION_PENDING.md)，寫明 Reason、Evidence、Next Action；已證實 FAIL 保留。更新 TDD_STATUS 及交接；自檢非 Independent CR。
- Commit／Push／PR／Merge／Tag 各自授權；禁止 Force Push、擅自啟動 DEFERRED、降低品質門檻、讀寫正式資料或建 Overall 聚合器。

### 交付審查
按 V01–V14 個別記錄，另記 lint、format、mypy、pytest、CI、獨立 CR 及 UAT，核對同一候選 SHA。無 Owner Merge 授權不執行；P1 未授權仍如實列範圍。
