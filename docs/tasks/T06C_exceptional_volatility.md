# T06-C｜Exceptional Volatility & Same-Bar

- 狀態：**CLOSED**
- 對應需求：FR-05 子集／V05c
- 前置依賴：T06-B（CLOSED）
- 母任務：T06｜手動增刪及智慧補點（仍 IN_PROGRESS；完整母 V05 待 Undo／CSV）
- 驗收矩陣：V05c／VP-005c **PASS**（≠ 母 V05／VP-005）
- 契約：SPEC §6.3（D03-T06-C Frozen；EV／R2／C01–C08／C05／C06／Pair ADD）
- Base master（合併前 tip）：`72b5a5b5f621676e870b4183903b59af0e882532`
- Accepted Product Candidate：`e4255b120ff617b310c8087bcf787de69ce85026`
- Freeze tip：`b3dfbfe3835833d42126e09ff8d91d52e163c36b`
- Final Acceptance Documentation tip：`7979179ea8d534254b290269cd2bdb87e44c3f7b`
- Branch：`feature/t06c-exceptional-volatility`（保留；已 MERGED）
- PR：[#9](https://github.com/poyu88/stock_analysis/pull/9) **MERGED**
- Merge SHA：`ed8b414a3cfe371ecf3431d9bc46c69685180144` @ 2026-12-04T09:50:08Z
- Candidate CI：[47300366387](https://github.com/poyu88/stock_analysis/actions/runs/47300366387) SUCCESS（`headSha`＝Accepted Product Candidate）
- FA tip CI：[47310133098](https://github.com/poyu88/stock_analysis/actions/runs/47310133098) SUCCESS（`headSha`＝`7979179…`）
- master CI（Merge）：[47310230308](https://github.com/poyu88/stock_analysis/actions/runs/47310230308) SUCCESS（`headSha`＝Merge SHA）
- Independent CR：**PASS WITH NOTES**（Owner 接受；ICR-T06C-N2 **CLEARED**；N1／N3／N4／N5 OPEN／非阻擋）
- Formal Fixed Market UAT：**PASS**（16 PASS／0 FAIL／1 SKIP；2330.TW 1y）
- Owner GUI 正式驗收：留待正式 GUI 完成（本輪不製臨時互動工具；不阻擋結案）
- 私人證據：`20261204_t06c_independent_cr`；`20261204_t06c_formal_uat`

## 契約摘要（不得削弱）

1. EV＝人工**新建**同棒雙型資格閘門；非偵測；非全域 validate。
2. C01–C04／C08：`(H−L)/prev_close`；絕對 OR 相對；`N=20`，`k=2`，`abs_thr=0.08`；SPEC 常數；`≥`；不足 20 筆或中位 0 → 停用相對；無 prev_close → 不具資格；視窗排除目標日及未來。
3. R2：恢復原始 AUTO 鍵免 EV（對手法可 MANUAL）；**不要求**原始演算法已有同棒雙極。
4. C05：**禁止**同棒 AUTO_FILL；無中間棒 → CONFLICT；中間棒 Fill＝T06-B。
5. C06：結構序；無前點人工雙型拒絕；原生雙型尊重原序。
6. Explicit Same-Bar Pair ADD：明確確認之同棒 H＋L 原子新增；禁自動觸發。
7. C07：Authorized Evolution；保留非例外回歸。

## 輸入／輸出

- 輸入：analysis-ready `MarketSnapshot`、`Session`、`EditCommand`（含 `PAIR_ADD`）。
- 輸出：`EditResult`＋成功時不可變候選 `Session`（`revision+1`；history＝T07）。

## 驗收條件

合成 Golden、Independent CR（含 N2）、正式固定行情 UAT、Owner Final Acceptance、Merge／master CI 已完成。  
固定行情限制（R2 原生安靜雙型／絕對 EV≥8%）已接受；SYNTHETIC／SKIP 分級保留。母 V05 待 T07–T09。

## 依賴及禁止事項

不重開 T01–T05／T06-A／T06-B；不提前關閉母 V05／VP-005；不將私人行情／原型提交 PUBLIC repo；不自行啟動下一產品任務。

## 品質及交接

- 證據見私人 Backup；公開 repo 不含真實行情。
- ICR-T06C-N1／N3／N4／N5：OPEN／非阻擋（Owner 接受）；不得自行標 RESOLVED。
- Temp：Closeout 後依 Backup Policy §7 清理可重建環境。
- 下一產品任務：T07（Session／undo）等 **另授**；本輪 STOP。
