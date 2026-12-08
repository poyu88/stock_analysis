# T13-A-3 Formal UAT — V07-UI 同 Revision（公開摘要）

| 欄位 | 值 |
|---|---|
| Candidate（Product｜不變） | `5412438b270fd38ea7ff67b26b58e6ead1a193da` |
| PR | [#15](https://github.com/poyu88/stock_analysis/pull/15) |
| Independent CR | **PASS WITH NOTES**（PR [comment](https://github.com/poyu88/stock_analysis/pull/15#issuecomment-7517627018)；私人 `20261208_t13a3_independent_cr/`） |
| ENGINEERING Formal UAT | **PASS 6／6**（私人 `20261208_t13a3_formal_uat/`；PR [comment](https://github.com/poyu88/stock_analysis/pull/15#issuecomment-7517824143)） |
| OWNER_LIVE | **AWAITING OWNER**（下方 OL-1～OL-4） |
| Formal UAT Verdict | **PASS WITH NOTES**（ENGINEERING 完成；OL 待 Owner） |
| FA readiness | **READY WITH NOTES**（≠ FA／Merge；≠ 母項 PASS） |
| 產品碼 | **未改** |

> 本檔為 Repository 登錄摘要，供審查；完整機器證據在私人 Backup。CSV **不要求** Owner 逐筆核對。

---

## Independent CR 必要摘要

| 項 | 結果 |
|---|---|
| Verdict | **PASS WITH NOTES** |
| Base→Candidate | **無** `src/`／`pyproject.toml`／`uv.lock` 變更 |
| Clean Clone | 403 passed＋1 skipped；cover 80.48%；ruff／mypy exit 0 |
| 阻擋 Finding | **無** |
| Notes | ICR-T13A3-N1～N3 **OPEN／非阻擋**；A3-R01～R03 **ACCEPTED** |

---

## ENGINEERING UAT 必要摘要（Agent｜6／6 PASS）

同一 committed revision 下驗證：狀態列／圖 customdata／有效極點表／CSV（BOM、15 欄、結構序、逐列 date／type／bar_idx／price／source／status）一致。

| ID | 情境 | 結果 |
|---|---|---|
| U1 | Baseline | PASS |
| U2 | 成功編輯 | PASS |
| U3 | 視圖重建後匯出（revision 不變） | PASS |
| U4 | Undo | PASS |
| U5 | 重啟前 | PASS |
| U6 | 跨重啟恢復（NAVIGATE） | PASS |

---

## Owner 必須親自操作（OL-1～OL-4）

**環境：** http://127.0.0.1:8058/ ｜ Checkpoint＝私人 `data_owner_live/` ｜**勿動**正式 Checkpoint／8057  

**固定操作參數：**

| 參數 | 指定 |
|---|---|
| 股票 | `2330.TW` |
| 區間 | `1y`（與 A-1 慣例相同；LIVE 可接受） |
| 編輯模式 | 鍵盤 `A` 切至 **ADD LOW** |
| 點擊目標 | 圖上**最右側可見 K 棒**（右端 bar）；若 Feedback＝CONFLICT／失敗，向左逐根再試直到 **SUCCESS** |
| 日期 | **不預填日曆日**（依當日 1y 載入後右端 bar 的實際交易日；Owner 以畫面上該棒為準） |

### OL-1｜狀態列 revision 語意

1. 開啟 8058 → 載入 `2330.TW`／`1y`。  
2. 記錄狀態列 **修訂＝R0**（載入後整數）。  
3. `A` → ADD LOW → 點右端合法 bar → 須 **SUCCESS**。  
4. 確認修訂變為 **R0+1**；點位表列數有合理變化。  
5. 按 **Undo** → 修訂變為 **R0+2**；表／圖回到編輯前樣貌（列數／點位語意合理）。  

**預期 PASS：** 編輯使 revision＋1；Undo 再＋1 且畫面回編輯前。

### OL-2｜瀏覽器匯出觸發

1. 於 OL-1 編輯成功後、Undo **前**（或再編輯一次至明確修訂 **R***）。  
2. 記下當前狀態列修訂 **R***。  
3. 按 **匯出 CSV**。  

**預期 PASS：** 瀏覽器下載成功；檔名含 `_pivots_r{R*}.csv`（例：`2330.TW_pivots_r2.csv`）。**不必**開啟檔案逐列核對。

### OL-3｜視圖操作後匯出

1. 維持 OL-2 當下修訂 **R***（不要 Undo／再編輯）。  
2. 僅對圖表做 **縮放或平移**（不點編輯）。  
3. 再按一次 **匯出 CSV**。  

**預期 PASS：** 狀態列修訂仍為 **R***；新下載檔名仍含 `_pivots_r{R*}.csv`。

### OL-4｜跨重啟恢復

1. 再做一次成功編輯（同 OL-1 點擊規則）→ 記下修訂 **R_final** 與點位表大致列數／可見極點。  
2. 關閉瀏覽器分頁；**結束僅 8058 行程**（勿關 8057）。  
3. 依同環境重啟 8058（Checkpoint 仍為 `data_owner_live`）→ 再開 http://127.0.0.1:8058/。  
4. 確認：模式＝**一般（NAVIGATE）**；修訂＝**R_final**；圖／點位表與關閉前一致。  
5. 再按 **匯出 CSV** → 檔名含 `_pivots_r{R_final}.csv`。  

**預期 PASS：** 跨重啟後 revision／畫面一致；匯出檔名 revision 相符。

### 回報格式

```
OWNER_LIVE: OL-1 PASS/FAIL; OL-2 PASS/FAIL; OL-3 PASS/FAIL; OL-4 PASS/FAIL
NOTES: …
```
