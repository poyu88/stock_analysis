# T09｜高低點獨立 CSV 匯出

- 狀態：**IMPLEMENTATION_LOCAL**（Feature `feature/t09-pivot-export`；Owner 授權 Implementation／TDD）
- 對應需求：FR-07
- 前置依賴：T02（CLOSED）；實務銜接 T07 committed Session（CLOSED）
- 驗收矩陣：V07（**匯出工廠＠T09**；瀏覽器下載／同 revision＠T13-A）
- 契約：SPEC §8.2（D08-T09 Frozen）
- Base master：`972fdda15258bbce4f72dad975074d8823260e70`
- Contract Freeze docs：`1f2060490a44f4bfa600ec5b6c07741f23c585e2`
- Implementation：本 Feature tip（見交接；不於同 Commit 預填自指 SHA）
- 本輪：**不**宣告完整 V07／母 VP-005 PASS；**不** Push／PR／ICR／UAT／Merge

## 公開 API（凍結／已實作）

```python
export_pivots_csv(committed_session: Session) -> ExportResult
```

`ExportResult`（不可變）：`csv_bytes`、`filename`、`session_id`、`revision`、`row_count`。

落點：`src/app/exporting/pivots_csv.py`；stdlib `csv`；**無**新依賴。

## 輸入格式
Application 提供之當前 **committed** `Session`。工廠只讀 Effective；不新增 Commit 驗證框架。欄位與行為以 `../spec/SPEC.md` §8.2 為準。

## 輸出格式
UTF-8 BOM CSV bytes；檔名 `{safe_ticker}_pivots_r{revision}.csv`；固定 15 欄；空 Effective 成功僅標頭（`row_count=0`）。非法輸入沿用既有 `DomainError`。

## 實作範圍
- 完整 ZZ `effective_pivots`；忠實保留既有結構序（含同棒雙極兩種合法序）；不重排、不派生、不改 Session、不寫磁碟。
- 不匯出 AUTO／LE／Tombstone／事件；不受縮放／圖例隱藏影響。
- 測試：`tests/test_pivots_csv.py`（合成；含兩種同棒結構序與冪等匯出）。

## 驗收條件
工廠契約單元／整合本機覆蓋；**完整 V07／瀏覽器下載仍 PENDING＠T13-A**。不得以本輪冒充母 VP-005 PASS。

## 依賴及禁止事項
不以波段 CSV 取代點位 CSV；不重新下載行情；不重開 T06～T08；不提前 T13-A／T14；不新增第三方依賴。

## 品質及交接
- TDD：RED（缺 `app.exporting`）→ GREEN → REGRESSION（見 `TDD_STATUS.md`）。
- 正式工具：locked Ruff lint／format／Mypy／pytest＋80% branch coverage；各記 exit code。
- Commit／Push／PR／Merge／Tag 各自授權；禁止 Force Push。
