# T13-A-2 Implementation Report — Session Persistence

| 欄位 | 內容 |
|---|---|
| 日期 | 2026-12-08 |
| Base master | `5422b7081d3a4e47c7599ba621ad4018def09e01` |
| 契約 | SPEC §9.2＋§9.2.4 OD-A2-01～06 **Frozen** |
| ICR Reviewed Candidate（歷史） | `1999d059c2fd43f76068af107098007f3ad1ee37` |
| ICR docs tip（歷史） | `0c50f2369f28ffbb8699352d562214027afd7ca4` |
| PR | [#14](https://github.com/poyu88/stock_analysis/pull/14) |
| ICR Candidate CI（歷史） | [`47866054749`](https://github.com/poyu88/stock_analysis/actions/runs/47866054749) **SUCCESS** |
| ICR tip CI（歷史） | [`47866661304`](https://github.com/poyu88/stock_analysis/actions/runs/47866661304) **SUCCESS** |
| Independent CR | **PASS WITH NOTES**（Owner 接受；私人 `20261208_t13a2_independent_cr/` **不覆寫**） |
| Correction Candidate | `7be2f962dedfe542f40091b18dba90c81a0bef01` |
| Correction Candidate CI | [`47951753767`](https://github.com/poyu88/stock_analysis/actions/runs/47951753767) **SUCCESS** |
| Correction docs tip | `ef152ee8d8fdadebfb3b8be38f49ba3ac06d68d7` |
| Correction tip CI | [`47952211058`](https://github.com/poyu88/stock_analysis/actions/runs/47952211058) **SUCCESS** |
| Formal UAT／FA／Merge | **未執行** |
| A-3／T13-B | **未展開** |

> **STOP — AWAITING OWNER A-2 CORRECTION REVIEW**

## 0. ICR Findings Disposition（Correction）

| ID | Owner 裁示 | 處置 |
|---|---|---|
| **N2** | Formal UAT 前必要修正 | **CLEARED＠Correction**：僅剔除**交易所時區當日**尾端不完整 OHLC；歷史尾端／中段 NaN 仍交 normalize 拒收 |
| **N4** | Formal UAT 前必要修正 | **CLEARED＠Correction**：committed Session 為權威；Undo／成功變更後同步 `zz_threshold`；失敗 RECONFIGURE 不污染；5%→6%→Undo→存→重啟一致 |
| **N3** | 文件修正 | **CLEARED＠Correction**：本報告／TDD_STATUS 現況摘要與歷史 CI／SHA 對齊（見下） |
| N1／N5／N6 | 接受為 Notes | **OPEN／非阻擋**；Formal UAT 責任保留 |

## 1. Yahoo 當日盤中限制（N2）

| 項 | 內容 |
|---|---|
| 根因（歷史） | 尾端 NaN 剔除**未**查交易日 → 歷史尾端不完整列可被靜默排除 |
| 修正條件 | `_drop_trailing_incomplete_ohlc_rows(..., exchange_tz, as_of)`：**僅**當列交易日＝交易所本地「今天」且屬尾端不完整 OHLC 才剔除 |
| 保留 | 完整當日棒；歷史尾端 NaN；中段 NaN → normalize `DATA_QUALITY_ERROR` |
| 空行情 | 不填造；空 frame 仍 `no_data_confirmed=False`，不冒充分析成功 |
| 測試 | `test_yahoo_adapter_drops_only_today_trailing_incomplete_ohlc_rows` |

## 2. Undo RECONFIGURE 參數同步（N4）

| 項 | 內容 |
|---|---|
| 根因 | Undo 後 Session `config.threshold` 回舊，但 `controller.zz_threshold` 留新值；持久化可能寫入不一致 helper |
| 修正 | `_sync_analysis_params_from_committed()`；成功 Undo／RECONFIGURE／persist 前以 committed 為權威 |
| 測試 | `test_n4_undo_reconfigure_syncs_threshold_through_persist_restore`；`test_n4_failed_reconfigure_does_not_pollute_controller_threshold` |

## 3. P1–P4／V06p 證據（延續＋Correction）

| 要求 | 證據 |
|---|---|
| P1–P4／30 Undo／隔離 | 既有 `test_t13a2_checkpoint.py` |
| N2／N4 | 上列新測 |
| V06p／VP-005e 正式 PASS | **不宣告**（須 Formal UAT） |

## 4. 本機品質（Correction 推送前）

見 `docs/test/TDD_STATUS.md`「T13-A-2 ICR Correction」節。

## 5. Independent Delta／Formal UAT readiness

| 項 | 狀態 |
|---|---|
| Independent CR（歷史） | **PASS WITH NOTES** @ `1999d059…`（證據保留） |
| Correction Candidate／CI | `7be2f962…`／[`47951753767`](https://github.com/poyu88/stock_analysis/actions/runs/47951753767) SUCCESS；供 Independent Delta Review |
| Formal UAT | **NOT_STARTED**（另授） |
| V06p／VP-005e | **PENDING** |
