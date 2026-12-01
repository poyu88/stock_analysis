# T06-A｜Core Pivot Editing

- 狀態：**CLOSED**
- 對應需求：FR-05 子集
- 前置依賴：T04、T05（均 CLOSED）
- 母任務：T06｜手動增刪及智慧補點（仍 IN_PROGRESS）
- 驗收矩陣：V05a／VP-005a **PASS**（≠ 母 V05／VP-005）
- 契約：SPEC §6.1（D03-T06-A）；決策分項 D03-T06-A（R1 方案 B／R5-A／R6）
- Base master（合併前）：`b283566300f3ddb3811f715331dc7351cf08fc0f`
- Implementation SHA：`24a6b6f5b1687d0e8482101ffa023fad50d460d3`
- Reviewed／Candidate／CI Head：`d9c5cba45584b12694b0ab38079da49307411dcb`
- PR：[#6](https://github.com/poyu88/stock_analysis/pull/6) MERGED
- Merge SHA：`7ebb60631066edcca73a37c859ffc1d7bd4a0dd2` @ 2026-12-01T01:41:16Z
- master CI（Merge）：[46555319538](https://github.com/poyu88/stock_analysis/actions/runs/46555319538) SUCCESS（`headSha`＝Merge SHA）
- Reviewed CI（Feature）：[46549917328](https://github.com/poyu88/stock_analysis/actions/runs/46549917328) SUCCESS（`headSha`＝Candidate）
- Independent CR：PASS WITH NOTES；固定行情 UAT：PASS；合成補足 SYN-01～03：PASS
- 私人證據：`20261201_t06a_independent_cr_uat`（BK-20261201-T06A-CR-UAT；Manifest 28／28 MATCH）
- 開發環境 pytest：194 passed；Clean Clone：193 passed＋1 skipped（私有原型 SHA；skip≠完整性 PASS）；cover **88.78%**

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

## 驗收條件
合成 Golden、Independent CR、固定行情 UAT（2330.TW 1y；13／13）與 SYN-01～03 已完成。其他 ticker／period 未覆蓋≠完整產品 UAT（VP-011）。母 V05 待 T06-B／C。

## 依賴及禁止事項
結案後不重開 T01～T05；不提前實作 T06-B／C／D 或 T07+。不改 T04／T05 演算法。

## 品質及交接
- Independent CR／UAT 證據見私人 Backup；公開 repo 不含真實行情。
- CR-T06A-N1～N4：OPEN／非阻擋（Owner 接受）；OR-N4 Accepted Non-blocking。
- SUCCESS＝候選 Session；正式提交／history／undo＝T07（SPEC §6.1 第 2 點）。
- Temp Clean Clone 依 Backup Policy §7.3 於 CLOSED 後例行清理（方案 B）。
- 下一任務：T06-B Smart Pivot Reconciliation（另授 Preflight；本輪不啟動）。
