# T13-A-1 Implementation Report

日期：2026-12-07（含 ICR Findings Correction）  
狀態：**AWAITING OWNER CORRECTION REVIEW**（ICR Notes 修正後新 Candidate／CI）  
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
| ICR Docs tip（歷史） | `b1970a15846959f8b84e52422f3e47e143c45e79` |
| PR | https://github.com/poyu88/stock_analysis/pull/13 |
| ICR Verdict | **PASS WITH NOTES**（私人 `20261207_t13a1_independent_cr/CR_REPORT_T13A1.md`） |
| Correction Candidate | `52618d0295aa64db44d74ad33cda373418e2946f` |
| Correction CI | https://github.com/poyu88/stock_analysis/actions/runs/47831211495 **SUCCESS**（headSha=Correction Candidate） |
| 私人證據 | `_private_backups/stock_analysis/20261207_t13a1_independent_cr/`；本機 `tmp/ui_review/`（**不**入庫） |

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
| Modal 開啟期間阻擋 Undo／Reset 等 committed mutation | `_block_if_modal_open`（ICR-N3） |
| 使用者可見繁中；工程碼不直出 | `user_messages.py`＋callbacks |
| Y AutoScale／可視 OHLC 高低（視圖） | `visible_ohlc_extremes`＋`relayoutData`；不增 Revision／Undo |
| 不重開 T06-A／B／C、T07、T08、T09；不進 A-2 | 遵守 |

---

## 3. ICR Findings Disposition

| Finding | Severity | Disposition | 說明 |
|---|---|---|---|
| ICR-T13A1-N1 | Info | **ACCEPTED／skipped 修正** | Clean Clone 358＋1 skipped vs 開發機 359：私有原型 skip≠PASS；正式對照以 Clean Clone／CI 為準；**不**為數字改測 |
| ICR-T13A1-N2 | Important（Note） | **FIXED（文件）** | 本檔現況摘要已與 Candidate／CI／ICR 狀態對齊；矛盾「未提交／CI PENDING」敘述改為歷史 |
| ICR-T13A1-N3 | Important | **FIXED（碼＋測）** | Modal payload 綁定 session／revision；確認不符→`STALE_REVISION`；Modal 開啟阻擋 Undo／Reset／換股等 mutation；`tests/test_t13a_icr_n3_n4.py` |
| ICR-T13A1-N4 | Important | **FIXED（碼＋測）** | `LOCK_TOGGLE`×N5：歧義確認後依鎖定狀態呼叫既有 LOCK／UNLOCK；含取消／STALE／Undo 單元驗證 |
| ICR-T13A1-N5 | Info | **ACCEPTED／skipped 修正** | 「就緒。」＝`OK` 既有繁中映射；非契約強制 FAIL；若改成功摘要→另授 Formal UAT／文案任務 |
| ICR-T13A1-N6 | Info | **ACCEPTED／skipped 修正** | 主 callback 低覆蓋＋開發注入證據≠Formal UAT；**正式 UAT／UAT-14 責任** |
| ICR-T13A1-N7 | Info | **ACCEPTED／skipped 修正** | Fill Modal 測試網路依賴：可選合成 fixture（非阻擋）；不於本輪擴充 |

---

## 4. 本機成熟工具（Correction 輪；工程層）

（Correction Commit 前於專案根執行；結果記入 `docs/test/TDD_STATUS.md`。）

| 工具 | 預期 |
|---|---|
| `uv run --locked ruff check .` | exit 0 |
| `uv run --locked ruff format --check .` | exit 0 |
| `uv run --locked mypy` | exit 0 |
| `uv run --locked pytest -q` | exit 0；含 `test_t13a_icr_n3_n4.py` |

本機工具 PASS ≠ Formal UAT ≠ Independent Delta Review 完成。

---

## 5. 瀏覽器／單元驗證（摘要）

### 5.1 ICR-N3／N4（本輪）

- 單元：`tests/test_t13a_icr_n3_n4.py`（綁定／Undo／Reset 閘道／STALE／原子確認／LOCK_TOGGLE 續行／取消／Undo）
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
