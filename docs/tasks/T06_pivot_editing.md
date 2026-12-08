# T06｜手動增刪及智慧補點

- 狀態：**IN_PROGRESS**（增量拆分；T06-A／T06-B／T06-C **CLOSED**；T07 V06 **PASS**；T09 工廠 UAT **PASS**／**CLOSED**；完整母 V05／完整 V07 待 **T13-A-3** Formal UAT／同 revision（工程整合已送審；≠ 母 PASS）；母項**尚未** CLOSED）
- 對應需求：FR-05
- 前置依賴：T04,T05（CLOSED）
- 驗收矩陣：V05（母項 **PENDING**）；子項 V05a **PASS**；V05b **PASS**；V05c **PASS**；相鄰 V06 **PASS**
- 決策：D03 分項——`D03-T06-A`／`D03-T06-B`／`D03-T06-C` 已核准並落地（CLOSED）。**D03-T07 CLOSED**（SPEC §6.4；V06／VP-005d PASS；Merge `8de6fcb…`）。**T09 CLOSED**（SPEC §8.2；工廠 UAT PASS；Merge `bc33502…`）。母整合仍待完整 V07（瀏覽器／同 revision＠T13-A）。
- **不立 T06-D**（不預建 MOVE／REPLACE schema）。

## 子任務

| ID | 名稱 | 範圍 | 驗收 | 狀態 |
|---|---|---|---|---|
| T06-A | Core Pivot Editing | ADD／REMOVE／tombstone／revision；無補點；ZZ 主編／LE 唯讀 | V05a **PASS** | **CLOSED**（PR #6；見 `T06A_core_editing.md`） |
| T06-B | Smart Pivot Reconciliation | 智慧補點、AUTO_FILL 重派；D03-T06-B／SPEC §6.2 | V05b **PASS** | **CLOSED**（PR #7 MERGED；Merge `4cfe7af…`；見 `T06B_smart_reconciliation.md`） |
| T06-C | Exceptional Volatility & Same-Bar | EV／結構序／禁同棒 AUTO_FILL／Pair ADD；SPEC §6.3 | V05c **PASS** | **CLOSED**（PR #9 MERGED；Merge `ed8b414…`；見 `T06C_exceptional_volatility.md`） |

## 輸入格式
snapshot、有效點位、EditCommand/tombstone。欄位定義以 `../spec/SPEC.md` 為準，缺欄或未核准的政策不得自行補造。

## 輸出格式
EditResult、有效點位或 conflict；成功與錯誤採明確契約，保留可追溯版本及必要欄位。

## 實作範圍（母項總覽）
主輔架構下對 ZigZag 主序列新增取當日 High/Low；刪除指定鍵；同型相鄰可找合法中間極值（B）；禁止復活、保留人工點；LE 僅參考。

## 驗收條件
新增/刪除/重複操作/無效日期/同日替換/無合法補點均有明確結果；失敗不改原狀；刪點不復活。子項 PASS ≠ 母 V05 PASS。

## 依賴及禁止事項
先核對前置任務實際證據與授權；不修改 OHLC、交易資料；不改 T04／T05 演算法；不提前 T07–T17。T06-A 結案後下一輪為 Owner 授權之 T06-B Preflight。

## 品質及交接
- 開工：讀 AGENTS.md、PRD、SPEC、Workflow、Coding Standards、TDD、Integrity、Pending 及相關任務；核對 repo、branch、HEAD、工作樹及 Owner 授權，不擴大範圍。
- TDD：依核准契約記錄 RED → GREEN → REFACTOR → REGRESSION；既有原型特徵化不是當次 RED。測試預期獨立於 SUT；合成資料清楚標記、不得冒充真實 UAT。
- 正式工具：依 [VALIDATION_PLAN](../test/VALIDATION_PLAN.md) 逐項執行 locked Ruff lint、format check、strict Mypy、pytest＋80% app branch coverage；記錄實際命令、exit code、摘要、證據與工程四態。
- 母項驗收：PENDING（A／B／C／V06／T09 工廠子項 PASS；待完整 V07＠T13-A）。缺條件登記 [VERIFICATION_PENDING](../VERIFICATION_PENDING.md)。
- Commit／Push／PR／Merge／Tag 各自授權；禁止 Force Push、擅自啟動 DEFERRED、降低品質門檻、讀寫正式資料或建 Overall 聚合器。
