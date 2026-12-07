# T13-A-1 Implementation Report

日期：2026-12-07  
狀態：**IMPLEMENTATION_LOCAL — AWAITING OWNER IMPLEMENTATION REVIEW**  
本報告 ≠ Formal UAT／Independent CR／A-1 PASS／母 T06／VP PASS。

---

## 1. Git 狀態

| 項目 | 值 |
|---|---|
| Repository | https://github.com/poyu88/stock_analysis |
| Branch | `feature/t13a1-core-gui` |
| HEAD（已提交） | `e1b30c215bd1a3f4ad4dbf51684296f0b4887eaa` |
| Base | `700b914573a59ff3209865b3179d8e78009d131f` |
| Standards | 1.2.0-template |
| Candidate SHA | `77b9dcc07f86f23810b72f0b135f6cb266e90886` |
| PR | https://github.com/poyu88/stock_analysis/pull/13 |
| CI | https://github.com/poyu88/stock_analysis/actions/runs/47828327459 **SUCCESS**（headSha=Candidate） |
| Commit／Push／PR／CI | **已執行**（Owner 授權）；≠ Merge／ICR／Formal UAT |

未提交重點（保護中，禁止 reset／checkout 丟棄）：

- `src/app/application/*`、`src/app/ui/*`、`src/app/visualization/kline.py`、`src/app/editing/commands.py`
- 新增：`user_messages.py`、`graph_drag_guard.js`、多組 `tests/test_t13a_*.py`
- 文件：`docs/test/TDD_STATUS.md`、`docs/spec/DECISIONS_AND_HANDOFF.md`、本報告
- 證據暫存：`tmp/ui_review/`（未納入 Git）

---

## 2. 契約一致性（相對 Frozen §9.1／Owner Delta）

| 契約點 | 實作核對 |
|---|---|
| N4 ADD 可由 OHLC／LE／AUTO／Effective 辨棒 | Application `BAR_CANDIDATE`；價自 Snapshot |
| `S`＝`LOCK_TOGGLE`；`A`／`D`／`F`／`Ctrl+Z`／`Esc` | modes＋hotkeys＋controller |
| R2：拖曳不誤觸；PAN／ZOOM 下正常單擊仍可編輯 | `graph_drag_guard.js`＋callback `drag-guard-store` |
| Fill Permission：中央 Modal；blocked keys；原子 ADD＋fill | controller／commands／UI overlay |
| 使用者可見繁中；工程碼不直出 | `user_messages.py`＋callbacks |
| Y AutoScale／可視 OHLC 高低（視圖） | `visible_ohlc_extremes`＋`relayoutData`；不增 Revision／Undo |
| 不重開 T06-A／B／C、T07、T08、T09；不進 A-2 | 遵守 |

---

## 3. 本機成熟工具（工程層）

於專案根目錄（2026-12-07）：

| 工具 | Exit | 結果 |
|---|---|---|
| `uv run --locked ruff check .` | **0** | PASS |
| `uv run --locked ruff format --check .` | **0** | PASS |
| `uv run --locked mypy` | **0** | PASS |
| `uv run --locked pytest -q` | **0** | **359 passed**；branch coverage **80.05%** |

本機工具 PASS ≠ CI ≠ Formal UAT ≠ Independent CR。遠端 CI：**PENDING**（未 Push）。

---

## 4. 瀏覽器開發驗證（真實 Dash＠`http://127.0.0.1:8055/`）

啟動：`uv run --locked python -m app.ui`  
標的：`2330.TW`／`1Y`／threshold 5%／LE 5  
Session 例：`sess-ade31191b71846af`

方法說明：以瀏覽器內 `dash_clientside.set_props` 注入 `clickData`／快捷鍵／Modal `n_clicks`，以及 Plotly `relayout`／PointerEvent；**仍走正式 callback 與同一 AnalysisController**。此為開發驗證，**不**取代 Owner 正式 UAT 或 Independent CR。

### 4.1 Fill Permission Modal（Owner：`TOMBSTONE_BLOCKS_FILL`）

前置：解鎖全部有效極點 → ADD LOW `2026-08-19`（價格 **2335**）→ REMOVE → ADD HIGH `2026-08-05`。

| 步驟 | 觀察 | 工程判定 |
|---|---|---|
| 衝突彈出 | 中央 overlay `display:flex`；標題「需要確認補點」；內文含 2026-08-05 高點與 2026-08-19 低點（2335）；無引擎碼外洩 | 符合 |
| 衝突時狀態 | Revision **不變**；點位表無 08-05／08-19 | 符合 |
| 取消 | feedback「已取消，狀態未變更。」；rev 不變 | 符合 |
| Esc | Modal 關閉；**維持新增高點**；rev 不變 | 符合 |
| 確認 | rev **39→40**；表出現 `2026-08-05 高點 MANUAL` 與 `2026-08-19` **AUTO_FILL**；Modal 關閉 | 符合（原子提交） |
| Undo | 兩點消失；rev 前進（T07 Undo 語意）；可復原 | 符合 |
| STALE | 注入過期 `revision` →「畫面資料已過期，請重新操作。」；rev 不變；不提交 | 符合 |

證據圖：

- `tmp/ui_review/t13a1-fill-modal-centered-20261207.png`
- `tmp/ui_review/t13a1-fill-after-confirm-undo-20261207.png`
- （歷史）`tmp/ui_review/t13a1-fill-permission-modal.png`

### 4.2 PAN／ZOOM 拖曳防誤觸與單擊編輯（R2）

| 案例 | 觀察 | 工程判定 |
|---|---|---|
| PAN + `drag-guard` suppress | Pointer 拖曳＞閾值後 `__saDragSuppress=true`；尾隨 click 不改 revision／不開 Modal | 符合 |
| PAN + 正常單擊 | 仍可觸發 Fill Permission Modal；編輯模式保持「新增高點」；拖曳顯示「平移」 | 符合 |
| ZOOM + suppress | revision 不變 | 符合 |
| ZOOM + 正常單擊 | 可開 Modal；拖曳顯示「縮放」 | 符合 |

### 4.3 Y 軸 AutoScale／可視 OHLC 高低

| 視圖 | 可視標示 | yaxis.range | Revision／Undo |
|---|---|---|---|
| 全區間 | 最高 2590（2026-10-06）／最低 1415（2025-12-18） | ≈[1356, 2649] | 不變 |
| 近端縮放 | 2550／1970 | ≈[1941, 2579] | 不變 |
| 平移視窗 | 2590／2335 | ≈[2322, 2603] | 不變 |
| 重設 | 回到 2590／1415 | 回到全區間 | 不變 |

`sameRev`／`sameUndo`：**true**（視圖功能）。

### 4.4 繁中與使用者導向訊息總覽

抽樣（載入後＋Modal）：按鈕／標籤／模式徽章／圖例（K線、ZZ AUTO（唯讀）、ZZ 有效（可編輯）、LE 參考（唯讀））／可視高低／Modal 全文均為自然繁中。  
`engineLeak` 掃描（TOMBSTONE／pivot_id／STALE_REVISION 等）於可見 feedback／Modal／狀態列：**false**。

**NOTE（非阻擋缺陷）**：成功編輯後 feedback 常顯示「就緒。」（對應引擎碼 `OK` 映射），圖表與點位表仍正確更新。Owner 若要求更明確成功摘要，可另開小幅文案調整；本輪不擴充。

---

## 5. 本輪缺陷處置

- **未發現需改碼之實質缺陷**（Modal 原子提交、取消／Esc／STALE、R2、Y 軸視圖均符合既有裁示）。
- **未**額外重構或擴功能。

---

## 6. 未解決／未執行事項

| 項目 | 狀態 |
|---|---|
| Owner Implementation Review | **PENDING** |
| 正式 UAT（含 UAT-14 完整手勢結案） | **PENDING** |
| Independent CR／Final Acceptance | **PENDING** |
| 遠端 CI | **PENDING**（未 Push） |
| A-1 產品 PASS 宣告 | **未宣告** |
| T13-A-2 Session Persistence | **NOT_STARTED** |
| T13-A-3／V07-UI | **NOT_STARTED** |
| 母 T06／VP-005／VP-011 | **PENDING**（不宣告 PASS） |
| Commit 授權 | **未取得** |

---

## 7. 正式驗收責任

| 角色 | 責任 |
|---|---|
| Implementation Agent | 本報告之實作與開發驗證證據；工程四態僅覆蓋本機成熟工具與已執行瀏覽器開發驗證 |
| Owner | Implementation Review（已 ACCEPT／PASS WITH NOTES）；Candidate Commit／Push／PR／CI 授權；正式 UAT 裁示 |
| Independent CR | **未執行**；不得以本報告或 Advisory Review 冒充 |
| CI | 於授權 Push／PR 後取得；本機 pytest ≠ 遠端 CI |

### 7.1 A-1 權威驗收項歸屬（不提前 PASS）

| 驗收項 | 本輪狀態 | 正式結案歸屬 |
|---|---|---|
| N4 圖層身分（§9.1.3；Owner Delta） | 已實作＋開發瀏覽器／單元證據 | Formal UAT／Independent CR |
| N5 同棒雙極 | 已實作（歧義 Modal）；完整瀏覽器結案待正式 UAT | Formal UAT／Independent CR |
| UAT-14（點擊／縮放保留 NFR-07） | 開發驗證部分覆蓋；正式手勢結案 **PENDING** | Formal UAT＠A-1 |
| Fill Permission Modal／快捷鍵／R2 拖曳防誤觸 | 已實作＋開發瀏覽器驗證 | Formal UAT／Independent CR |
| Y 軸 AutoScale／可視 OHLC 極值 | 已實作＋開發瀏覽器驗證（視圖；不改 Session） | Formal UAT／Independent CR |
| 繁中使用者訊息 | 已實作＋抽樣核對 | Formal UAT／Independent CR |
| 母 T06／VP-005／VP-011 | **PENDING**；不宣告 PASS | 母整合／後續授權 |

---

## 8. STOP

**STOP — AWAITING OWNER CI REVIEW**

- Candidate／Push／PR／CI 已完成（見 §1）  
- 不自行 Independent CR／Formal UAT／FA／Merge／Closeout  
- 不宣告 A-1／母 T06／VP PASS  
- 不進入 A-2  
