# T13｜Dash 核心功能整合（母項）

- 狀態：**NOT_STARTED**（分階段；見 T13-A／T13-B）
- 對應需求：FR-01–09
- 前置依賴：T13-A、T13-B（子項均完成後母項可關閉）
- 驗收矩陣：V01–V10／V14（子項分責；見下）
- 架構約束：**單一** `create_app()`；Application 集中 Commit；**禁止**第二套 UI／第二編輯引擎

## 子任務

| ID | 名稱 | 範圍 | 直接依賴 | 驗收重心 | 狀態 |
|---|---|---|---|---|---|
| T13-A | 正式極點編輯 GUI | 查價、K 線、工具模式／捷鍵、門檻、點位表／CSV 下載、編輯 Modal、Undo／RESET、**Session Persistence**；分 A-1／A-2／A-3 | T07,T08,T09 | V01–V07／V14（UI 子集）＋V06p／§9.2 | **CONTRACT_FROZEN**（見 `T13A_pivot_editing_gui.md`；≠ Implementation） |
| T13-B | 交易與損益整合 | 同一 app 擴充交易匯入與 PnL view | T13-A,T11,T12 | V08–V10／V14（其餘） | NOT_STARTED（見 `T13B_trading_pnl_integration.md`） |

## 輸入格式
各模組及 committed Session。欄位定義以 `../spec/SPEC.md` 為準，缺欄或未核准的政策不得自行補造。

## 輸出格式
可本機啟動 Dash、圖/表/CSV 及提示；成功與錯誤採明確契約，保留可追溯版本及必要欄位。

## 實作範圍（母項總覽）
單一 create_app；T13-A 建立極點編輯主路徑；T13-B 接上交易匯入和 PnL view；網路錯誤保留原資料。

## 驗收條件
真實瀏覽器執行核心流程；重算與 undo 同步，焦點不誤觸，CSV 版本一致；點位不影響損益；缺交易仍可查價／編點（T13-A 即可驗證）。子項 PASS ≠ 母 T13／T17 PASS。

## 依賴及禁止事項
先核對前置任務實際證據與授權；正式 PnL 若未核准保持 PENDING；不開放公開 debug；不重開 T06／T07；不製臨時 GUI。

## 品質及交接
- 開工：讀 AGENTS.md、PRD、SPEC、Workflow、Coding Standards、TDD、Integrity、Pending 及相關任務；核對 repo、branch、HEAD、工作樹及 Owner 授權，不擴大範圍。
- TDD：依核准契約記錄 RED → GREEN → REFACTOR → REGRESSION；既有原型特徵化不是當次 RED。測試預期獨立於 SUT；合成資料清楚標記、不得冒充真實 UAT。
- 正式工具：依 [VALIDATION_PLAN](../test/VALIDATION_PLAN.md) 逐項執行 locked Ruff lint、format check、strict Mypy、pytest＋80% app branch coverage；記錄實際命令、exit code、摘要、證據與工程四態。
- 初始驗收：PENDING。缺條件登記 [VERIFICATION_PENDING](../VERIFICATION_PENDING.md)，寫明 Reason、Evidence、Next Action；已證實 FAIL 保留。更新 TDD_STATUS 及交接；自檢非 Independent CR。
- Commit／Push／PR／Merge／Tag 各自授權；禁止 Force Push、擅自啟動 DEFERRED、降低品質門檻、讀寫正式資料或建 Overall 聚合器。
