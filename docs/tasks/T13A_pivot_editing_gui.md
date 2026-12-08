# T13-A｜正式極點編輯 GUI

- 狀態：**IN_PROGRESS**（**T13-A-1 CLOSED**；**T13-A-2 CLOSED**；A-3 Formal UAT **PASS WITH NOTES**／**AWAITING OWNER FA**；≠ 母 T13-A／T06／VP PASS）
- 對應需求：FR-01–07 子集（查價、K 線、自動／有效點位、編輯、Undo、點位 CSV）＋ **D05-T13A Session Persistence**
- 前置依賴：T07（CLOSED）、T08（CLOSED）、T09（**CLOSED**；工廠＠SPEC §8.2）；A-1（CLOSED）
- 母任務：T13｜Dash 核心功能整合
- 驗收矩陣：見下方子階段；總覽 V01–V07、V14（UI／單一 app 子集）、V06p；≠ V08–V10
- 契約：SPEC §6.1–§6.4（引擎 CLOSED；**不重開**）、§8.1、§8.2、**§9.1（D09-T13A Frozen）**、**§9.2（D05-T13A／OD-A2 Frozen 2026-12-07）**
- Base（Freeze 文件輪）：`700b914573a59ff3209865b3179d8e78009d131f`
- Accepted A-1 Candidate：`b675bf2ae750ade5cfc97b9ac2cb20780cf98467`
- Accepted A-2 Candidate：`07eb43b49cd39eb2f7b4e2edbc75e1ce69d0adb8`（V06p／VP-005e **PASS**）
- A-2 Base master：`5422b7081d3a4e47c7599ba621ad4018def09e01`（CI `47858327786` SUCCESS）
- Preflight Advisory：PASS WITH NOTES（已吸收）
- Contract Partial Advisory：PASS WITH NOTES（已吸收；八項 OD 已 Freeze）
- A-2 OD-A2-01～06：**Frozen**（見 SPEC §9.2.4）

## 子階段（實作／驗收拆分；均屬 T13-A）

| 子階段 | 名稱 | 範圍 | 驗收重心 | 狀態 |
|---|---|---|---|---|
| **T13-A-1** | Core GUI | `create_app`、查價、K 線、§9.1 全快捷鍵／模式、Modal、編輯主路徑、Undo／RESET／RECONFIGURE（同 session）、點位表、**CSV 下載功能**、N4／N5、UAT-14；Dash 已 lock | V01–V06 瀏覽器子集；V02 完整瀏覽器；V14 UI 極點；下載功能可用（≠ 正式 V07-UI 結案） | **CLOSED**（FA **ACCEPT WITH NOTES**；UAT **PASS WITH NOTES**；N2／N3／N4／D1 CLEARED；STALE Note） |
| **T13-A-2** | Session Persistence | 單一本機 Checkpoint、原子寫入、format_version、完整 Undo≤30、P1–P4；OD-A2 | V06p／VP-005e；跨重啟／損毀／不相容／寫入失敗 | **CLOSED**（FA **ACCEPT WITH NOTES**；UAT **PASS WITH NOTES** 9/9；V06p／VP-005e **PASS**＠`07eb43b…`） |
| **T13-A-3** | 最終整合 | **正式 V07-UI**（圖／表／CSV **同 revision** 一致性）；Core＋Persistence 回歸；母 V05／VP-005 條件彙整 | 完整 V07 UI；母整合敘述；≠ 母 T13／T17 PASS | Formal UAT **PASS WITH NOTES**（ENG 6／6＋OL 4／4）；**AWAITING OWNER FA**（≠ Merge／Closeout／母 PASS） |

T13-A PASS 須 A-1＋A-2＋A-3 條件滿足（各子項證據可分列）。T13-A PASS ≠ 母 T13／T17 PASS。**不**延後 Persistence 至 T13-B。

### T13-A-1 正式範圍與驗收條件（摘要）

**範圍：**

1. 唯一 `create_app()`＋Application 配線；本機 `127.0.0.1`、非 debug。
2. 查價／ZZ／LE 顯示；門檻 **RECONFIGURE**（同 `session_id`、可 Undo）。
3. 持續工具模式＋捷鍵：`A`／`D`／`F`／`Ctrl+Z`（§9.1.2）；拖曳與編輯分離（R2）。
4. 點擊組 `EditCommand`→Commit；價自 snapshot；N4／N5；Lock／Unlock、Promotion、Fill Permission Modal、`preview_remove_alternatives`、Pair ADD 確認。
5. Undo／RESET；換股／換區間確認（新 Session）；網路錯誤保留 committed。
6. 點位表；**點位 CSV 下載功能**（`export_pivots_csv`＋瀏覽器觸發）。
7. GUI 狀態：`session_id`／`revision`／`undo_depth`／`can_undo`／`has_user_edits`；Operation Feedback。
8. 最小單頁、圖表優先（R5）；Dash 框架（R4；安裝／lock 於本子階段授權時執行）。

**驗收：**

- 真實瀏覽器極點主路徑（含 **UAT-14**、N4／N5）；CONFLICT／STALE／Modal 過期不改狀態。
- 縮放／uirevision（NFR-07）；焦點管理（輸入框不誤觸捷鍵）；拖曳／縮放不誤觸編輯。
- RESET／RECONFIGURE 可 Undo；RECONFIGURE 不開新 Session。
- CSV **下載功能**可觸發並產出工廠契約檔（正式同 revision 整合結案＠A-3）。
- 缺交易仍可查價與編點；不宣稱 FR-08／09、母 T06／VP-005／VP-011、母 T13／T17 PASS。

## 自 T08 正式移交（A-1 已履行；不阻 T08 CLOSED）

| ID | 狀態 | 要求 |
|---|---|---|
| ICR-T08-N4 | **FULFILLED＠T13-A-1**（N4／Formal UAT PASS） | §9.1.3 圖層身分驗證 |
| ICR-T08-N5 | **FULFILLED＠T13-A-1**（N5／Formal UAT PASS） | §9.1.3 同棒雙極選取 |
| UAT-14 | **PASS＠T13-A-1**（一般＋編輯模式 R2） | 真實瀏覽器點擊／縮放保留（NFR-07） |

## 自 T09 正式移交（OPEN／PENDING；不阻 T09 CLOSED）

| ID | 狀態 | 要求 |
|---|---|---|
| V07-UI | Formal UAT **PASS WITH NOTES**（ENG＋OL）；FA **READY** | 見 `UAT_T13A3_V07_UI.md`；母 VP-005／T13-A **不得**因本列自動 PASS；FA／Merge 另授 |
| ICR-T09-N3 | ACCEPTED／非阻擋 | 不要求本任務修復自動化 assertion |

## Owner Decisions 全表（Final Freeze）

| ID | 裁示 | SPEC |
|---|---|---|
| （先前） | 持續工具模式；`A` 三態；`Ctrl+Z`；ADD 不重問型別；N4／N5 原則；Pair ADD＝§6.3；Persistence∈T13-A；RECONFIGURE≠新 Session | §9.1／§9.2／§6.4 |
| **R1** | `D`：REMOVE ↔ NAVIGATE；持續模式；可由 ADD 直接切入 REMOVE | §9.1.2 |
| **R2** | `F`：PAN ↔ ZOOM；拖曳與編輯分離；切換不退出編輯模式；拖曳／縮放不誤觸編輯 | §9.1.1／§9.1.2 |
| **P1** | 所有成功實質變更 committed 均自動暫存（含新 Session）；禁舊版覆寫較新 Checkpoint | §9.2.3 |
| **P2** | 啟動自動恢復完整 Session／Snapshot／Revision／分析編輯狀態／Undo≤30；不重分析、不增 Undo；模式＝NAVIGATE | §9.2.3 |
| **P3** | 暫存失敗：不回滾 committed、不破壞最後有效檔；未儲存＋重新儲存；重試不增 Revision／Undo | §9.2.3 |
| **P4** | 損毀／不相容：不載入、不部分恢復；寫新檔前須保留異常原檔；保留失敗則警示未儲存 | §9.2.3 |
| **OD-A2-01～06** | `data/`＋env 覆寫；嵌入 bars；JSON；持續警示＋重新儲存鈕；無檔靜默；format_version=1 | §9.2.4 |
| **R4** | 核准 Dash 框架；安裝／lock 留待 A-1 實作授權；不連帶其他非必要依賴 | §9.1.4 |
| **R5** | 最小單頁；圖表優先、點位表輔助；非契約版面由實作決定 | §9.1.1 |

## 輸入／輸出格式

- 輸入：committed Session、MarketSnapshot、EditCommand／Modal 結果、click customdata；Checkpoint 檔。
- 輸出：單一 Dash app；K 線／點位表／CSV 下載／Feedback／狀態列；Checkpoint（§9.2）。

## 依賴及禁止事項

- **不重開** T06-A／B／C、T07、T08、T09；母 T06 維持 IN_PROGRESS 至母整合條件滿足。
- 不製 `_temp` 充正式；不等待 T10–T12；不開放公開 debug。
- **Dash 安裝／lock** 僅在 **A-1 Implementation 授權**後執行；Freeze ≠ 已安裝。
- 不自行 Commit／Push／PR／Merge；不啟動 T13-B／交易損益／P1。

## 品質及交接

- 開工前：讀 AGENTS.md、PRD、SPEC、Workflow、Coding Standards、TDD、Integrity、Pending；核對 repo／branch／HEAD／工作樹及 **Implementation 授權**。
- 本輪（Final Freeze docs）：僅文件；不改產品碼、不安裝 dash、不改 `uv.lock`。
- TDD／正式工具：見 [VALIDATION_PLAN](../test/VALIDATION_PLAN.md)；初始驗收 PENDING。
- T13-A PASS ≠ 母 T13／T17／母 T06／VP-005／VP-011 PASS。
