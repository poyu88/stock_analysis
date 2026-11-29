# T02｜共用資料契約

- 狀態：NOT_STARTED
- 對應需求：NFR-02/03
- 前置依賴：T01
- 驗收矩陣：V01/V03/V08/V14

## 輸入格式
PRD、SPEC 及決策登錄。欄位定義以 `../spec/SPEC.md` 為準，缺欄或未核准的政策不得自行補造。

## 輸出格式
models/errors/contract tests；成功與錯誤採明確契約，保留可追溯版本及必要欄位。

## 實作範圍
定義 Query、Bar、Snapshot、Pivot、Session、Trade、OpeningPosition、CostPolicy、PnlRow、WaveRow；固定 schema、enum、nullable、驗證及 JSON 序列化。

## 驗收條件
非法日期、OHLC、型別或數字拒絕；空表保留欄位；percent 單位一致；序列化往返不遺失版本或欄位。

## 依賴及禁止事項
先核對前置任務實際證據與授權；不得抓價、啟動 UI 或自行核准成本政策。

## 品質及交接
- 開工：讀 AGENTS.md、PRD、SPEC、Workflow、Coding Standards、TDD、Integrity、Pending 及相關任務；核對 repo、branch、HEAD、工作樹及 Owner 授權，不擴大範圍。
- TDD：依核准契約記錄 RED → GREEN → REFACTOR → REGRESSION；既有原型特徵化不是當次 RED。測試預期獨立於 SUT；合成資料清楚標記、不得冒充真實 UAT。
- 正式工具：依 [VALIDATION_PLAN](../test/VALIDATION_PLAN.md) 逐項執行 locked Ruff lint、format check、strict Mypy、pytest＋80% app branch coverage；記錄實際命令、exit code、摘要、證據與工程四態。
- 初始驗收：PENDING。缺條件登記 [VERIFICATION_PENDING](../VERIFICATION_PENDING.md)，寫明 Reason、Evidence、Next Action；已證實 FAIL 保留。更新 TDD_STATUS 及交接；自檢非 Independent CR。
- Commit／Push／PR／Merge／Tag 各自授權；禁止 Force Push、擅自啟動 DEFERRED、降低品質門檻、讀寫正式資料或建 Overall 聚合器。
