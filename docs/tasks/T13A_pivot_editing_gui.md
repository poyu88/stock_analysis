# T13-A｜正式極點編輯 GUI

- 狀態：NOT_STARTED
- 對應需求：FR-01–07 子集（查價、K 線、自動／有效點位、編輯、Undo、點位 CSV）
- 前置依賴：T07（CLOSED）、T08（CLOSED）、T09（**CLOSED**；工廠＠SPEC §8.2；瀏覽器下載另授本任務）
- 母任務：T13｜Dash 核心功能整合
- 驗收矩陣：V01–V07；V14（UI／單一 app 子集）；≠ V08–V10；含完整 V02 瀏覽器子集；V07 瀏覽器下載子集
- 契約：SPEC §6.1–§6.4（引擎已 CLOSED）、§8.1（圖層／customdata）、§8.2（點位 CSV 工廠 CLOSED；本任務負責下載／同 revision）、§9（單一 create_app）

## 自 T08 正式移交（OPEN／PENDING；不阻 T08 CLOSED）

| ID | 狀態 | 要求 |
|---|---|---|
| ICR-T08-N4 | OPEN／非阻擋→T13-A | 編輯目標須依圖層身分（`zz_effective` vs `zz_auto`／`le_reference`）＋有效點位驗證；**不得**只依 `series_id` 或任何 `target=pivot` customdata 直接提交 |
| ICR-T08-N5 | OPEN／非阻擋→T13-A | 同棒雙極點擊歧義交真實瀏覽器解析；**禁止**以圖形偏移寫入價格資料解決 |
| UAT-14 | PENDING＠T13-A | 真實瀏覽器點擊／縮放保留（NFR-07）；為完整 V02／V14 UI 子集必要項 |

## 自 T09 正式移交（OPEN／PENDING；不阻 T09 CLOSED）

| ID | 狀態 | 要求 |
|---|---|---|
| V07-UI | PENDING＠T13-A | 瀏覽器觸發點位 CSV 下載；圖／表／CSV **同 revision**（工廠契約已 CLOSED＠T09） |
| ICR-T09-N3 | ACCEPTED／非阻擋 | UAT 已補非空 threshold 證據；**不**要求本任務修復自動化 assertion；可選後續補測 |

## 輸入格式
committed Session、MarketSnapshot、EditCommand／確認對話結果、圖表 click customdata。欄位以 `../spec/SPEC.md` 為準。

## 輸出格式
本機可啟動之單一 Dash app；K 線／點位表／CSV 下載／Operation Feedback；GUI 最小狀態（`session_id`／`revision`／`undo_depth`／`can_undo`／`has_user_edits`）。

## 實作範圍
- 建立唯一 `create_app()` 與 Application 配線（查詢、ZZ／LE 顯示、門檻 RECONFIGURE）
- 點擊／H/L/D/Z → 組命令 → `apply_edit`／Commit；價自 snapshot，不自 customdata
- Lock／Unlock、Promotion（同鍵 ADD）、Smart Fill（引擎）、Fill Permission Modal、`preview_remove_alternatives`（Demotion／Pair REMOVE）、Pair ADD 確認
- Undo／RESET；換股／換區間確認；網路錯誤保留原 committed
- 點位表與 T09 CSV；圖／表／匯出同 revision
- **不含**交易 CSV 匯入、PnL 計算／圖（交 T13-B）

## 驗收條件
真實瀏覽器完成極點編輯主路徑（含 UAT-14）；CONFLICT／STALE 不改狀態；縮放／uirevision 符合 NFR-07；缺交易仍可查價與編點；不宣稱完整 FR-08／09 PASS。

## 依賴及禁止事項
先核對 T07／T08／T09 證據與授權；不重開 T06／T07／T08／T09；不製 `_temp` 臨時 GUI 充正式；不等待 T10–T12；不開放公開 debug；Dash 依賴須另授 lock。

## 品質及交接
- 開工：讀 AGENTS.md、PRD、SPEC、Workflow、Coding Standards、TDD、Integrity、Pending 及相關任務；核對 repo、branch、HEAD、工作樹及 Owner 授權，不擴大範圍。
- TDD：依核准契約記錄 RED → GREEN → REFACTOR → REGRESSION；既有原型特徵化不是當次 RED。測試預期獨立於 SUT；合成資料清楚標記、不得冒充真實 UAT。
- 正式工具：依 [VALIDATION_PLAN](../test/VALIDATION_PLAN.md) 逐項執行 locked Ruff lint、format check、strict Mypy、pytest＋80% app branch coverage；記錄實際命令、exit code、摘要、證據與工程四態。
- 初始驗收：PENDING。缺條件登記 [VERIFICATION_PENDING](../VERIFICATION_PENDING.md)。T13-A PASS ≠ 母 T13／T17 PASS。
- Commit／Push／PR／Merge／Tag 各自授權；禁止 Force Push、擅自啟動 DEFERRED、降低品質門檻、讀寫正式資料或建 Overall 聚合器。
