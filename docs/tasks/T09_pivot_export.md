# T09｜高低點獨立 CSV 匯出

- 狀態：NOT_STARTED
- 對應需求：FR-07
- 前置依賴：T02
- 驗收矩陣：V07

## 輸入格式
committed Session 與有效 PivotSet。欄位定義以 `../spec/SPEC.md` 為準，缺欄或未核准的政策不得自行補造。

## 輸出格式
CSV bytes、檔名、revision；成功與錯誤採明確契約，保留可追溯版本及必要欄位。

## 實作範圍
依 SPEC §8 固定欄序、UTF-8 BOM、排序、空表；檔名 active ticker；篩選範圍明確。

## 驗收條件
CSV roundtrip 保留日期/類型/精度/來源/狀態；一筆亦能匯出；被刪點不在有效集合；資料版本一致。

## 依賴及禁止事項
先核對前置任務實際證據與授權；不以波段 CSV 取代點位 CSV，不重新下載行情。瀏覽器下載與畫面同 revision 之整合驗收屬 T13-A（V07 UI 子集）；本任務以匯出工廠／單元與整合為主。

## 品質及交接
- 開工：讀 AGENTS.md、PRD、SPEC、Workflow、Coding Standards、TDD、Integrity、Pending 及相關任務；核對 repo、branch、HEAD、工作樹及 Owner 授權，不擴大範圍。
- TDD：依核准契約記錄 RED → GREEN → REFACTOR → REGRESSION；既有原型特徵化不是當次 RED。測試預期獨立於 SUT；合成資料清楚標記、不得冒充真實 UAT。
- 正式工具：依 [VALIDATION_PLAN](../test/VALIDATION_PLAN.md) 逐項執行 locked Ruff lint、format check、strict Mypy、pytest＋80% app branch coverage；記錄實際命令、exit code、摘要、證據與工程四態。
- 初始驗收：PENDING。缺條件登記 [VERIFICATION_PENDING](../VERIFICATION_PENDING.md)，寫明 Reason、Evidence、Next Action；已證實 FAIL 保留。更新 TDD_STATUS 及交接；自檢非 Independent CR。
- Commit／Push／PR／Merge／Tag 各自授權；禁止 Force Push、擅自啟動 DEFERRED、降低品質門檻、讀寫正式資料或建 Overall 聚合器。
