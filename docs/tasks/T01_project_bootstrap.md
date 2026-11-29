# T01｜專案骨架及原型隔離

- 狀態：CLOSED（T01 Closeout；Independent CR＝PASS WITH NOTES；VP-010＝PASS；Initial Commit＋Remote CI＝PASS）
- 對應需求：NFR-01/05
- 前置依賴：—
- 驗收矩陣：V14（僅 T01 初始化子項 PASS；完整 V14 仍 PENDING）
- 實作日：2026-11-29；Commit `7653bb1…`；Remote CI Run `46246159328`；VP-001b＝PASS

## 輸入格式
原始 Py、既有 repo 與治理文件。欄位定義以 `../spec/SPEC.md` 為準，缺欄或未核准的政策不得自行補造。

## 輸出格式
pyproject、src 入口、依賴鎖定、受控唯讀原型及測試目錄；成功與錯誤採明確契約，保留可追溯版本及必要欄位。

## 實作範圍
確認 repo/branch/HEAD 與授權；保留來源 hash；將 notebook magic、重複啟動與程式副作用隔離；建立單一入口及測試指令。

## 驗收條件
import 不下載行情、不啟動 app；編譯新模組；依賴實際安裝成功；未執行或缺環境登記 PENDING，已有效驗證不符則 FAIL；原始 hash 不變。

## 依賴及禁止事項
先核對前置任務實際證據與授權；不得修改原始 Py、正式 DB、既有治理；不得自行部署。

## 品質及交接
- 開工：讀 AGENTS.md、PRD、SPEC、Workflow、Coding Standards、TDD、Integrity、Pending 及相關任務；核對 repo、branch、HEAD、工作樹及 Owner 授權，不擴大範圍。
- TDD：依核准契約記錄 RED → GREEN → REFACTOR → REGRESSION；既有原型特徵化不是當次 RED。測試預期獨立於 SUT；合成資料清楚標記、不得冒充真實 UAT。
- 正式工具：依 [VALIDATION_PLAN](../test/VALIDATION_PLAN.md) 逐項執行 locked Ruff lint、format check、strict Mypy、pytest＋80% app branch coverage；記錄實際命令、exit code、摘要、證據與工程四態。
- 初始驗收：PENDING。缺條件登記 [VERIFICATION_PENDING](../VERIFICATION_PENDING.md)，寫明 Reason、Evidence、Next Action；已證實 FAIL 保留。更新 TDD_STATUS 及交接；自檢非 Independent CR。
- Commit／Push／PR／Merge／Tag 各自授權；禁止 Force Push、擅自啟動 DEFERRED、降低品質門檻、讀寫正式資料或建 Overall 聚合器。

### 母版導入專項
先唯讀核對指定 commit、規範版本、實際 pyproject/lock/CI 與來源 SHA；以 `src/app` 為套件，不重建母版工具。新專案重建 TDD/CR/UAT/Pending 紀錄，母版歷史移至來源引用，不當作本案成果；僅經 Owner 授權調整業務依賴及 lock，先同步再逐項檢查。
