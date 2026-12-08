# T13-A-2 Implementation Report — Session Persistence

| 欄位 | 內容 |
|---|---|
| 日期 | 2026-12-08 |
| Base master | `5422b7081d3a4e47c7599ba621ad4018def09e01` |
| 契約 | SPEC §9.2＋§9.2.4 OD-A2-01～06 **Frozen** |
| ICR Reviewed Candidate（歷史） | `1999d059c2fd43f76068af107098007f3ad1ee37` |
| Correction Candidate（歷史） | `7be2f962dedfe542f40091b18dba90c81a0bef01` |
| Correction Candidate CI（歷史） | [`47951753767`](https://github.com/poyu88/stock_analysis/actions/runs/47951753767) **SUCCESS** |
| Independent Delta | **PASS WITH NOTES**（N2／N4／N3 **CLEARED**；私人 `20261208_t13a2_independent_delta/` **不覆寫**） |
| PR | [#14](https://github.com/poyu88/stock_analysis/pull/14) |
| D1 Candidate | `63b3457a2f2220278b37eeb171308246f54775c6` |
| D1 CI | [`47956835348`](https://github.com/poyu88/stock_analysis/actions/runs/47956835348) **SUCCESS** |
| UAT Feedback Correction Candidate | `07eb43b49cd39eb2f7b4e2edbc75e1ce69d0adb8` |
| UAT Feedback Correction CI | [`47995620793`](https://github.com/poyu88/stock_analysis/actions/runs/47995620793) **SUCCESS** |
| Accepted Candidate | `07eb43b49cd39eb2f7b4e2edbc75e1ce69d0adb8` |
| Formal UAT | **PASS WITH NOTES**（9/9 PASS） |
| Final Acceptance | **ACCEPT WITH NOTES** |
| V06p／VP-005e | **PASS** |
| T13-A-2 | **CLOSED** |
| A-3／T13-B／母 VP-005 | A-3 其後送審（見 `T13A3_IMPLEMENTATION_REPORT.md`）；T13-B／母 VP-005 **PENDING** |

> **STOP — T13-A-2 CLOSEOUT / AWAITING OWNER REVIEW**（Merge／Closeout SHA 回填見 TDD_STATUS）

## 0. Findings Disposition（D1 輪）

| ID | Owner 裁示 | 處置 |
|---|---|---|
| N2／N4／N3 | 維持 | **CLEARED＠Delta** |
| **D1** | Formal UAT 前最小必要修正 | **CLEARED＠D1 Correction**：Undo RECONFIGURE 後 GUI %ZZ 回寫 committed；restore 注入 ticker／period／%ZZ／LE；僅必要轉換同步 |
| N1／N5／N6／D2 | 接受為 Notes | **OPEN／非阻擋**；D2 **不**另作自指 SHA tip Commit |

## 1. D1 GUI 查詢欄同步

| 項 | 內容 |
|---|---|
| 根因 | `threshold-input` 等固定初值；callbacks 無 Output 回寫；restore 後 layout 未注入 committed |
| 修正 | `build_layout(...)` 可注入；`create_app` 以 `committed_query_input_values` 設初值；`query_outputs_for_trigger`／`query_outputs_after_undo` 僅在 load／成功 RECONFIGURE／門檻變更之 Undo 回寫 |
| 不作為 | 一般 render／縮放／模式切換／匯出等不覆寫未提交輸入；同步不增 Revision／Undo、不另 Commit |
| 測試 | `tests/test_t13a2_d1_gui_sync.py` |
| 瀏覽器 | 隔離 `:8056`：restore 6%／2Y／LE7；Undo→5%；草稿 8% 於匯出後仍保留 |

## 2. 歷史 Correction／N2／N4（維持）

見先前節與 `docs/test/TDD_STATUS.md` 歷史列；Yahoo 當日盤中限制與 controller `_sync_analysis_params_from_committed` **不變**。

## 3. P1–P4／V06p

| 要求 | 狀態 |
|---|---|
| P1–P4／既有 Checkpoint 測試 | 維持 |
| V06p／VP-005e 正式 PASS | **PASS**＠FA／Closeout（Accepted `07eb43b…`） |

## 4. 本機品質（D1 推送前）

見 `docs/test/TDD_STATUS.md`「T13-A-2 D1 Minimal Correction」節（**396 passed**；cover **80.28%**）。

## 5. 限定 Independent Delta／Formal UAT readiness

| 項 | 狀態 |
|---|---|
| Independent Delta（N2／N4／N3） | **PASS WITH NOTES** @ `7be2f962…` |
| D1 Correction | `63b3457…`／[`47956835348`](https://github.com/poyu88/stock_analysis/actions/runs/47956835348) SUCCESS；供**限定** Independent Delta Review |
| Formal UAT | **PASS WITH NOTES**（私人 `UAT_REPORT_T13A2.md`） |
| UAT Feedback Correction／Delta | **CLEARED**＠`07eb43b…` |
| FA／Closeout | **ACCEPT WITH NOTES**；T13-A-2 **CLOSED** |
| V06p／VP-005e | **PASS** |
