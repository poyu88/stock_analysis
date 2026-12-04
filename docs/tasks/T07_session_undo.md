# T07｜Session、Commit 與 Undo

- 狀態：**CLOSED**（Owner FA＋Merge／Closeout 2026-12-04）
- 對應需求：FR-06
- 前置依賴：T03、T06-A／B／C（均 CLOSED；母 T06 仍 IN_PROGRESS）
- 驗收矩陣：V06／VP-005d **PASS**；母 V05／VP-005 **PENDING**（待 V07）
- Accepted Product Candidate：`3a9a875ae05028e6f6babdecfa4431b8180d7aa5`
- FA docs tip：`8fa336ea77db97a950105bc4d884cd72e1619ec4`
- Merge SHA：`8de6fcb269c712bd64921898569dea21cf6aa666`（PR #10）
- master CI（Merge）：Run `47330528536` SUCCESS
- Independent CR：PASS WITH NOTES（N1–N3 CLEARED；N4–N6 OPEN／非阻擋）
- Formal UAT：PASS 16／0／0（私人 `20261204_t07_formal_uat`）
- 契約：SPEC §6.4（D03-T07 Frozen 2026-12-04；契約本文未於 Closeout 改寫）
- Base master：`27e2e2dcd17048062ed390a3294e9f19db555a6d`（CI `47311051585` SUCCESS）
- Freeze Commit：`f76b785cc7975f5b22067383b090efbb78f0fa49`
- Branch：`feature/t07-session-undo`（保留；已 MERGED）
- 決策：D03 分項 D03-T07 已落地並 CLOSED；D05 與本任務相交部分（本機／記憶體／≤30／無 DB）已納入 §6.4；部署／跨工作階段／效能仍屬 D05 其餘項

## 契約摘要（不得削弱）

1. **Commit**：僅 `SUCCESS` 且實質變更才提交；一次提交＝一步 Undo（含 Pair／Smart Fill／派生態）。
2. **Undo Stack**：外置、≤30、丟最舊；快照 `history=()`，**禁止**巢狀堆疊。
3. **UNDO**：整包恢復分析內容；`revision` **單調 +1**；不重用舊 revision；Undo 不推回 stack（無 Redo）。
4. **RESET**：同行情同參數 → 純 AUTO＋預設；可 Undo；**不清空**既有 stack。
5. **RECONFIGURE**：確認後一律重算；清除人工／tombstone／lock／fill／AUTO_FILL；成功占一步；取消或分析失敗不改 committed。
6. **換股／換區間／重載**：新 `session_id`＋空編輯＋空 stack；跨 Session 命令拒絕。
7. **GUI 最小狀態**：`session_id`／`revision`／`undo_depth`／`can_undo`／`has_user_edits`。
8. P0 本機記憶體；不建 DB；不做通用歷史框架。

## 輸入格式

analysis-ready `MarketSnapshot`、committed `Session`、`EditCommand`（含 `UNDO`／`RESET`／`RECONFIGURE`）、RECONFIGURE 之新 `AnalysisConfig`。欄位以 `../spec/SPEC.md` §6.4 為準。

## 輸出格式

`EditResult`；成功提交後之新 committed `Session`＋更新後 Undo Stack；失敗／取消保持舊 committed。

## 實作範圍（已落地）

- 正式 commit 薄層＋外置 Undo Stack（`src/app/editing/workspace.py`）
- `UNDO`／`RESET`／`RECONFIGURE`／新 Session 工廠
- 最小 `session_id` schema 演化
- V06 合成 Golden＋固定行情 UAT

## 驗收條件

V06／VP-005d：**PASS**（Owner Final Acceptance＋Merge／Closeout 2026-12-04）。母 V05／VP-005 仍待 V07／圖表同 revision。

## 依賴及禁止事項

- 不重開 T06-A／B／C；不改 T04／T05；不提前 T08／T09／T13 實作（另授）。
- 不宣告母 V05／VP-005 或 VP-011 PASS。

## 品質及交接

- 證據：私人 `20261204_t07_formal_uat/`（UAT／FA／MERGE_CLOSEOUT／CLEANUP_LOG）；`20261204_t07_independent_cr/`。
- Notes ICR-T07-N4～N6：OPEN／非阻擋（Owner 接受）。
- Closeout tip：見本輪 master tip（私人 MERGE_CLOSEOUT；不預填自指 SHA）。
