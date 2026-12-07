# T13-A-2 Implementation Report — Session Persistence

| 欄位 | 內容 |
|---|---|
| 日期 | 2026-12-08 |
| Base master | `5422b7081d3a4e47c7599ba621ad4018def09e01` |
| 契約 | SPEC §9.2＋§9.2.4 OD-A2-01～06 **Frozen** |
| Product Candidate SHA | `1999d059c2fd43f76068af107098007f3ad1ee37` |
| Docs tip（PR head） | `f9b170c82666ca3fd2de047df30d543e2360a309` |
| PR | [#14](https://github.com/poyu88/stock_analysis/pull/14) |
| Candidate CI | [`47866054749`](https://github.com/poyu88/stock_analysis/actions/runs/47866054749) **SUCCESS**（headSha＝Product Candidate） |
| Reviewed CI（tip） | [`47866122644`](https://github.com/poyu88/stock_analysis/actions/runs/47866122644) **SUCCESS**（ruff／mypy／pytest；headSha＝tip） |
| Formal UAT | **未執行**（未授權） |
| Independent CR／FA／Merge | **未執行**（未授權） |
| A-3／T13-B | **未展開** |

> **STOP — AWAITING OWNER A-2 CI REVIEW**

## 1. Yahoo 盤中 NaN OHLC 修正核對（本輪先審）

| 項 | 內容 |
|---|---|
| 根因 | yfinance 盤中可能回傳**當日列** OHLC 含 NaN（Close 等）；`normalize_bars_dataframe` 對任一 NaN 會 `DATA_QUALITY_ERROR`，導致**整段** `load_market` 失敗 |
| 實際條件 | **僅**剔除 frame **尾端連續**「Open/High/Low/Close 任一為缺失」之列（`_drop_trailing_incomplete_ohlc_rows`） |
| 保留 | 合法有限 OHLC 之當日完整棒**不**剔除；**中段**歷史 NaN **不**剔除，仍交 normalize 拒收 |
| 追溯 | IO 邊界衛生；**不**改 T03 normalize 拒收契約；**不**填造 K 棒；空 frame 仍走既有 provider 空態（`no_data_confirmed=False`，不冒充分析成功） |
| 測試 | `test_yahoo_adapter_drops_only_trailing_incomplete_ohlc_rows`（尾端剔除／完整當日保留／中段 NaN→normalize `DATA_QUALITY_ERROR`／MultiIndex） |
| 契約判定 | **符合**既有 T03（不完整不填造；normalize 仍嚴）；屬最小必要回歸修正，**非**重開 T03 |

> 初版曾對「任一列」dropna，審查時收斂為**僅尾端**，避免靜默丟棄歷史異常列。

## 2. P1–P4／V06p 證據對照

| 要求 | 證據 |
|---|---|
| P1 成功實質 committed 才寫；禁舊 rev 覆寫 | `test_p1_*`／`test_stale_revision_does_not_overwrite_newer` |
| P2 啟動恢復＋NAVIGATE＋不增 Undo | `test_p2_restore_on_boot_navigate_no_extra_undo`／`test_create_app_restores_from_isolated_path` |
| P3 寫失敗不回滾／可重存不增 rev | `test_p3_write_failure_keeps_memory_and_retry` |
| P4 拒載＋保留原檔／寫前 preserve corrupt | `test_p4_corrupt_*`／`test_p4_preserve_corrupt_before_new_write` |
| 完整 Undo≤30 | `test_round_trip_full_30_undo_stack`（30 筆＋`history=()`） |
| 測試隔離 | `conftest._isolate_session_checkpoint`＋各測 `tmp_path`；禁 Owner 正式路徑 |

## 3. 變更範圍

- `src/app/application/checkpoint.py`（新）
- `src/app/application/controller.py`、`ui/create_app.py`、`layout.py`、`callbacks.py`
- `src/app/market/yahoo.py`（尾端不完整 OHLC 剔除）
- `tests/test_t13a2_checkpoint.py`、`tests/conftest.py`、`tests/test_market_provider.py`
- SPEC §9.2.3／§9.2.4、任務／TDD／VP 狀態文件

## 4. 本機品質（推送前）

見 `docs/test/TDD_STATUS.md`「T13-A-2 Implementation／CI」；ruff／format／mypy／pytest 各記 exit code。

## 5. Independent CR readiness

| 項 | 狀態 |
|---|---|
| 契約 Freeze（OD-A2） | 已登錄 SPEC |
| 本機 REGRESSION | 推送前 PASS（見 TDD_STATUS） |
| 遠端 CI | **PENDING**（本輪建立 PR 後待綠） |
| Independent CR | **NOT_STARTED**（未授權；待 CI 後另授） |
| Formal UAT／FA／Merge | **NOT_STARTED** |

請 Owner 於 CI 綠燈後另授 Independent CR。不進入 A-3。
