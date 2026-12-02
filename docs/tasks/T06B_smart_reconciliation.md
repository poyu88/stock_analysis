# T06-B｜Smart Pivot Reconciliation

- 狀態：**CLOSED**
- 對應需求：FR-05 子集／V05b
- 前置依賴：T06-A（CLOSED）
- 母任務：T06｜手動增刪及智慧補點（仍 IN_PROGRESS；完整母 V05 待 T06-C）
- 驗收矩陣：V05b／VP-005b **PASS**（≠ 母 V05／VP-005）
- 契約：SPEC §6.2（D03-T06-B；含 Lock／Historical Intent／Demotion／Adjacent Manual Pair REMOVE）
- Base master（合併前）：`c0b7c997c3c626a1af04b920d79f64672ed5bfaf`
- Accepted Product Candidate：`11831aa338e22b42393f8666c19fbd1d1aa77cf2`
- Prior Candidate：`07092b0efb5f3e7fdbfba739ef4a4bca2cd57ca5`
- Final Acceptance Documentation Commit：`6f55b3826c32c75b7cdadf4ced4ce87ac7682f63`
- Branch：`feature/t06b-smart-reconciliation`（保留；已 MERGED）
- PR：[#7](https://github.com/poyu88/stock_analysis/pull/7) **MERGED**
- Merge SHA：`4cfe7af68b8671036371e31c7896da7356f1cac6` @ 2026-12-02T05:41:20Z
- Candidate CI：[46815603226](https://github.com/poyu88/stock_analysis/actions/runs/46815603226) SUCCESS（`headSha`＝Accepted Product Candidate）
- Feature tip CI（文件）：[46818809692](https://github.com/poyu88/stock_analysis/actions/runs/46818809692) SUCCESS（`headSha`＝`6f55b38…`）
- master CI（Merge）：[46818941305](https://github.com/poyu88/stock_analysis/actions/runs/46818941305) SUCCESS（`headSha`＝Merge SHA）
- Independent CR：**PASS WITH NOTES**（Owner 2026-12-02 接受；ICR-T06B-N1～N5 OPEN／非阻擋）
- Formal Fixed Market UAT：**PASS**（13／13；2330.TW 1y；242 bars）
- Owner GUI：R2／R3 11／11；R5 原始 **8 PASS／0 FAIL／2 PENDING**（不得改寫 10／10）；R5-04／R5-09 Engine 證據接受；R5-05 Attestation 保留
- 私人證據：`20261202_t06b_independent_cr_uat`（BK-20261202-T06B-CR-UAT）
- Freeze 開發區 pytest：**236 passed**；cover **86.52%**
- Independent CR Clean Clone：**235 passed＋1 skipped**（私有原型 SHA；skip≠完整性 PASS）；cover **86.52%**

## 輸入格式
analysis-ready `MarketSnapshot`、編輯用 `Session`、`EditCommand`（ADD／REMOVE／LOCK／UNLOCK／DEMOTE；可含 `pair_pivot_id`／`allow_fill_keys`）。欄位以 `../spec/SPEC.md` §6.2 為準。

## 輸出格式
`EditResult`＋成功時不可變候選 `Session`（`revision+1`；不寫 history——交 T07）。

## 實作範圍（已 Freeze／Merged）
- Smart Fill 方案 A；Base Re-derivation；AUTO_FILL 不進 Base
- Lock／Unlock（≠ Source）；Promotion／Demotion；Historical Intent 方案 B
- 單點 REMOVE 原位置補點拒絕；相鄰兩個 MANUAL 原子 Pair REMOVE
- Event Replay／Revision／Identity／Atomicity

## 驗收條件
合成 Golden、Independent CR、固定行情 UAT（2330.TW 1y；13／13）與 Owner Final Acceptance 已完成。母 V05 待 T06-C。其他 ticker／period 未覆蓋≠完整產品 UAT（VP-011）。

## 依賴及禁止事項
結案後不重開 T01～T05／T06-A；不提前實作 T06-C／T07+；不改產品契約；不補造 GUI Log；不將私人原型提交 PUBLIC repo。

## 品質及交接
- Independent CR／UAT 證據見私人 Backup；公開 repo 不含真實行情。
- ICR-T06B-N1～N5：OPEN／非阻擋（Owner 接受）；不得自行標 RESOLVED。
- Temp Clean Clone／GUI Temp 依 Backup Policy §7.3 於 CLOSED 後例行清理（方案 B）。
- 下一任務：T06-C（另授）；ENG-GOV-ISO-LIFECYCLE 另授治理輪。本輪不啟動。
