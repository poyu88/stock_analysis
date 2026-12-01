# T06-A｜Core Pivot Editing

- 狀態：**CANDIDATE_FROZEN**（Final Notes 修復已 Commit／待更新 PR #6 CI；Owner Review PASS WITH NOTES；**不標** CLOSED／READY_FOR_MERGE／正式 V05a PASS）
- 對應需求：FR-05 子集
- 前置依賴：T04、T05（均 CLOSED）
- 母任務：T06｜手動增刪及智慧補點
- 驗收矩陣：V05a（子項；**≠** V05／VP-005 整項 PASS）
- 契約：SPEC §6.1（D03-T06-A）；決策分項 D03-T06-A（R1 方案 B／R5-A／R6）
- Base master：`b283566300f3ddb3811f715331dc7351cf08fc0f`
- Branch：`feature/t06a-core-editing`
- Implementation SHA：`24a6b6f5b1687d0e8482101ffa023fad50d460d3`
- Prior Candidate（PR #6 歷史 tip）：`2f37e31da0196b855415b6ae8d4af62bfd2aba37`（CI Run `46548246623` SUCCESS）
- 新 Candidate HEAD：本輪修復 Commit 後之分支 tip／PR #6 `headSha`（勿在本 Commit 自填）
- Owner Review：PASS WITH NOTES（2026-12-01）；Notes 見 `../test/DEV_CR_T06A.md`

## 輸入格式
analysis-ready `MarketSnapshot`、編輯用 `Session`（含 immutable `auto_pivots`）、`EditCommand`（僅 ADD／REMOVE）。欄位以 `../spec/SPEC.md` 為準。

## 輸出格式
`EditResult`（`SUCCESS`｜`NO_OP`｜`CONFLICT`｜`ERROR`）＋成功時不可變候選 `Session`（`revision+1`；不寫 history——交 T07）。

## 實作範圍
- `src/app/editing/commands.py`：`apply_edit`
- `src/app/editing/reconcile.py`：derive／validate effective（**無**智慧補點）
- ADD 真實 H/L；AUTO→MANUAL；MANUAL 同型 NO_OP；需補點／同棒異型／價向非法 → CONFLICT
- REMOVE 依 R5-A；成功 tombstone；失敗全滾
- ZigZag 主序列可編；Local Extrema series → ERROR
- 獨立合成 Golden exact-sequence

## 非範圍（本輪禁止）
智慧補點／AUTO_FILL、巨幅震盪／同棒雙型實作、UNDO／RESET／RECONFIGURE、UI、T06-B／C、T07+、改 T04／T05、新依賴、Commit／Push／PR／Merge、Independent CR、固定行情 UAT、宣告 V05a／V05 PASS、Closeout。

## 驗收條件（本機）
合成 Golden：真實價、空集、首尾、無效日、非 ready、AUTO→MANUAL、no-op、合法／非法 REMOVE、tombstone、重 ADD、需補點拒絕、同日異型拒絕、價向／零振幅、LE 唯讀、跨股／快照／序列、revision、command_id、不支援 op、AUTO 欄位保留、狀態原子性；T04／T05 回歸不變。V05a 正式產品驗收＝Independent CR＋固定行情 UAT（另授）後才可宣稱。

## 品質及交接
- 開工：讀 AGENTS.md、PRD、SPEC、Workflow、Coding Standards、TDD、Integrity、Pending 及相關任務；核對 repo、branch、HEAD、工作樹及 Owner 授權。
- TDD：RED → GREEN → REFACTOR → REGRESSION；預期獨立於 SUT。
- 正式工具：locked Ruff／format／mypy／pytest＋80% branch coverage；記錄於 TDD_STATUS。
- 本機合成 Golden／pytest／Dev CR／既有 CI ≠ 正式 V05a／VP-005a PASS；正式驗收維持 **PENDING**。
- 母 VP-005／V05 維持 PENDING。
- PR #6 已建立；本輪更新既有 PR；**未**授權 Merge／Independent CR／固定行情 UAT／宣告 V05a PASS。
- 禁止 Force Push、降低門檻、讀寫正式資料。
- SUCCESS＝候選 Session（`apply_edit`）；正式提交／history／undo＝T07（SPEC §6.1 第 2 點；OR-N5）。
