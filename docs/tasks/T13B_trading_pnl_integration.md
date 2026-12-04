# T13-B｜交易與損益整合

- 狀態：NOT_STARTED
- 對應需求：FR-08／FR-09
- 前置依賴：T13-A、T11、T12
- 母任務：T13｜Dash 核心功能整合
- 驗收矩陣：V08–V10；V14（交易／PnL UI 子集）；完整 P0 瀏覽器整合之必要段
- 契約：SPEC §7／§8／§9；D01／D04 未解除時正式 PnL UAT 維持 PENDING

## 輸入格式
T13-A 已建立之單一 app／Application；TradeBatch／OpeningPosition／PnlSeries（或不可計算原因）。欄位以 `../spec/SPEC.md` 為準。

## 輸出格式
同一 `create_app()` 內之交易匯入 UI、PnL 圖／提示；成功與錯誤契約明確；缺交易時不阻斷查價／編點。

## 實作範圍
- 於既有 app 擴充交易匯入與期初持倉確認、PnL view（重用 T11／T12）
- 點位編輯不得寫入或改變持倉／損益資料流
- 網路／匯入錯誤保留可辨識狀態；不開放公開 debug
- **不**重做極點編輯引擎或第二套 create_app

## 驗收條件
真實瀏覽器：匯入拒絕路徑明確；PnL 與點位分離；有交易時圖／值與引擎一致（D01／D04 未核准則正式對帳 PENDING）。T13-B 完成後母 T13 方可關閉；T17 完整 P0 依賴本子項。

## 依賴及禁止事項
先核對 T13-A／T11／T12 證據與授權；不重開 T06／T07／T13-A 範圍外重構；不製臨時 GUI；正式損益政策未核准不得標 PASS。

## 品質及交接
- 開工：讀 AGENTS.md、PRD、SPEC、Workflow、Coding Standards、TDD、Integrity、Pending 及相關任務；核對 repo、branch、HEAD、工作樹及 Owner 授權，不擴大範圍。
- TDD：依核准契約記錄 RED → GREEN → REFACTOR → REGRESSION；既有原型特徵化不是當次 RED。測試預期獨立於 SUT；合成資料清楚標記、不得冒充真實 UAT。
- 正式工具：依 [VALIDATION_PLAN](../test/VALIDATION_PLAN.md) 逐項執行 locked Ruff lint、format check、strict Mypy、pytest＋80% app branch coverage；記錄實際命令、exit code、摘要、證據與工程四態。
- 初始驗收：PENDING。缺條件登記 [VERIFICATION_PENDING](../VERIFICATION_PENDING.md)。
- Commit／Push／PR／Merge／Tag 各自授權；禁止 Force Push、擅自啟動 DEFERRED、降低品質門檻、讀寫正式資料或建 Overall 聚合器。
