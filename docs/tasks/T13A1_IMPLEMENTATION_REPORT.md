# T13-A-1 Implementation Report

日期：2026-12-07（含 ICR Findings Correction＋D1 Minimal Correction）  
狀態：**AWAITING OWNER D1 CORRECTION REVIEW**（D1 修正後新 Candidate／CI；待限定 Delta）  
本報告 ≠ Formal UAT／A-1 PASS／母 T06／VP PASS／Merge／A-2。

---

## 1. Git 狀態（現況摘要）

| 項目 | 值 |
|---|---|
| Repository | https://github.com/poyu88/stock_analysis |
| Branch | `feature/t13a1-core-gui` |
| Base | `700b914573a59ff3209865b3179d8e78009d131f` |
| Standards | 1.2.0-template |
| Reviewed ICR Candidate（歷史） | `77b9dcc07f86f23810b72f0b135f6cb266e90886` |
| N3／N4／N2 Correction Candidate（歷史） | `52618d0295aa64db44d74ad33cda373418e2946f` |
| PR | https://github.com/poyu88/stock_analysis/pull/13 |
| ICR／Delta（歷史） | PASS WITH NOTES；N2／N3／N4 CLEARED；D1 OPEN |
| D1 Correction Candidate | `b675bf2ae750ade5cfc97b9ac2cb20780cf98467` |
| D1 Correction CI | https://github.com/poyu88/stock_analysis/actions/runs/47834452006 **SUCCESS**（headSha=D1 Candidate） |
| 私人證據 | `20261207_t13a1_independent_cr/`；`…_independent_delta/`；`…_d1_correction/`；`…_formal_uat/`（劇本保留） |

> 歷史段落：Implementation Completion 時曾短暫並存「未提交／CI PENDING」與後續 Candidate 敘述（ICR-T13A1-N2）。**以本節現況摘要為準**；下方歷史驗證敘述標明 historical。

---

## 2. 契約一致性（相對 Frozen §9.1／Owner Delta）

| 契約點 | 實作核對 |
|---|---|
| N4 ADD 可由 OHLC／LE／AUTO／Effective 辨棒 | Application `BAR_CANDIDATE`；價自 Snapshot |
| `S`＝`LOCK_TOGGLE`；`A`／`D`／`F`／`Ctrl+Z`／`Esc` | modes＋hotkeys＋controller |
| R2：拖曳不誤觸；PAN／ZOOM 下正常單擊仍可編輯 | `graph_drag_guard.js`＋callback `drag-guard-store` |
| N5 同棒歧義＋確認後續行（含 `LOCK_TOGGLE`） | Modal＋`select_ambiguous_pivot`→LOCK／UNLOCK（ICR-N4） |
| Fill Permission：中央 Modal；blocked keys；原子 ADD＋fill | controller／commands／UI overlay |
| Modal 確認綁定衝突當下 session／revision；過期→`STALE_REVISION` | payload identity＋confirm 閘道（ICR-N3） |
| Modal 開啟期間阻擋 Undo／Reset／雙極新增等背景操作 | `_block_if_modal_open`（ICR-N3＋**D1**） |
| 使用者可見繁中；工程碼不直出 | `user_messages.py`＋callbacks |
| Y AutoScale／可視 OHLC 高低（視圖） | `visible_ohlc_extremes`＋`relayoutData`；不增 Revision／Undo |
| 不重開 T06-A／B／C、T07、T08、T09；不進 A-2 | 遵守 |

---

## 3. ICR Findings Disposition

| Finding | Severity | Disposition | 說明 |
|---|---|---|---|
| ICR-T13A1-N1 | Info | **ACCEPTED／skipped 修正** | Clean Clone 私有原型 skip≠PASS；正式對照以 Clean Clone／CI 為準 |
| ICR-T13A1-N2 | Important（Note） | **FIXED（文件）** | 現況摘要與 Candidate／CI／ICR 對齊（歷史） |
| ICR-T13A1-N3 | Important | **CLEARED（維持）** | Modal identity／Undo／Reset／STALE／原子確認 |
| ICR-T13A1-N4 | Important | **CLEARED（維持）** | `LOCK_TOGGLE`×N5 續行 |
| ICR-T13A1-D1 | Important（Modal 隔離） | **FIXED（本輪）** | `request_pair_add` 沿用 `_block_if_modal_open`；不得覆寫待確認 payload；確認／取消／關閉後雙極恢復；`test_d1_*` |
| ICR-T13A1-N5 | Info | **ACCEPTED** | 維持 |
| ICR-T13A1-N6 | Info | **ACCEPTED** | Formal UAT／UAT-14 責任 |
| ICR-T13A1-N7 | Info | **ACCEPTED** | 維持 |

---

## 4. 本機成熟工具（D1 輪；工程層）

| 工具 | 本機結果 |
|---|---|
| `uv run --locked ruff check .` | exit **0** |
| `uv run --locked ruff format --check .` | exit **0**（129 files） |
| `uv run --locked mypy` | exit **0** |
| `uv run --locked pytest -q` | **371 passed**；branch cover **80.34%** |

本機工具 PASS ≠ Formal UAT ≠ Independent Delta Review 完成。

---

## 5. 瀏覽器／單元驗證（摘要）

### 5.0 D1（本輪）

- RED→GREEN：`test_d1_modal_open_blocks_pair_add_without_overwrite` 等 3 案（先覆寫失敗→guard 後通過）
- 探針：Fill Modal 保留；`MODAL_BLOCKS_MUTATION` 繁中；取消後 `request_pair_add` 恢復
- 瀏覽器：載入 2330.TW；無 Modal 時雙極新增仍開確認 Modal 並可取消
- 私人：`20261207_t13a1_d1_correction/evidence/EV-D1-PROBES.txt`

### 5.1 ICR-N3／N4（歷史；維持 CLEARED）

- 單元：`tests/test_t13a_icr_n3_n4.py`（綁定／Undo／Reset 閘道／STALE／原子確認／LOCK_TOGGLE 續行／取消／Undo＋**D1**）
- 既有 Modal：`tests/test_t13a_modal_and_messages.py` 回歸

### 5.2 Implementation Completion 開發瀏覽器（historical）

方法：`dash_clientside.set_props`／Plotly relayout／PointerEvent 注入（**≠** Formal UAT）。  
證據目錄：`tmp/ui_review/`（私人／不入庫）。涵蓋 Fill Permission 確認／取消／Esc／STALE、R2、Y 軸視圖等（詳見當時 TDD_STATUS）。

---

## 6. 未解決／未執行事項

| 項目 | 狀態 |
|---|---|
| Owner Correction Review | **PENDING** |
| Independent Delta Review | **PENDING**（待新 Candidate＋CI） |
| Formal UAT（含 UAT-14 真實手勢） | **PENDING**（N6 正式責任） |
| Final Acceptance／Merge／Closeout | **未授權／未執行** |
| A-1 產品 PASS | **未宣告** |
| T13-A-2／A-3 | **NOT_STARTED** |
| 母 T06／VP-005／VP-011 | **PENDING**（不宣告 PASS） |

---

## 7. 正式驗收責任

| 角色 | 責任 |
|---|---|
| Implementation Agent | 實作、本機工具、單元／開發驗證；Findings disposition |
| Owner | Correction Review；是否授權 Delta ICR／Formal UAT／Merge |
| Independent CR | 初審 PASS WITH NOTES＠`77b9dcc…`；**Delta Review 另授** |
| Formal UAT | UAT-14／真實手勢；不得以開發注入冒充（N6） |

### 7.1 A-1 權威驗收項歸屬（不提前 PASS）

| 驗收項 | 本輪狀態 | 正式結案歸屬 |
|---|---|---|
| N4 圖層身分 | 已實作＋單元／開發證據 | Formal UAT／Delta ICR |
| N5 同棒雙極＋`LOCK_TOGGLE` 續行 | ICR-N4 已修；單元覆蓋 | Formal UAT／Delta ICR |
| UAT-14 | 開發部分覆蓋；正式手勢 **PENDING** | Formal UAT＠A-1 |
| Fill Permission／Modal STALE 閘道 | ICR-N3 已修 | Formal UAT／Delta ICR |
| R2／Y AutoScale／繁中 | 已實作＋既有證據 | Formal UAT |
| 母 T06／VP-005／VP-011 | **PENDING** | 母整合 |

---

## 8. STOP

**STOP — AWAITING OWNER CORRECTION REVIEW**

- 不自行 Formal UAT／FA／Merge／Closeout  
- 不宣告 A-1／母 T06／VP PASS  
- 不進入 A-2  
