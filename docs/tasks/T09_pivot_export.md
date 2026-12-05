# T09｜高低點獨立 CSV 匯出

- 狀態：**CLOSED**（Owner 2026-12-05 Final Closeout；PR #12 MERGED）
- 對應需求：FR-07
- 前置依賴：T02（CLOSED）；實務銜接 T07 committed Session（CLOSED）
- 驗收矩陣：V07 **匯出工廠子集 PASS**；**完整 V07／瀏覽器下載 PENDING＠T13-A**；≠ 母 V05／VP-005 PASS
- 契約：SPEC §8.2（D08-T09 Frozen）
- Base master：`972fdda15258bbce4f72dad975074d8823260e70`
- Contract Freeze docs：`1f2060490a44f4bfa600ec5b6c07741f23c585e2`
- Accepted Product Candidate：`3a10b834d729e1dce16d19f22e1a723f6be5547b`
- Merge SHA：`bc3350228d58d68e382e721c2f4a8113bfdc88d9`
- Candidate CI：`47462771512` SUCCESS；master Merge CI：`47464890368` SUCCESS
- Independent CR：**PASS WITH NOTES**（私人 `20261205_t09_independent_cr`）
- Formal UAT：**PASS** 14／0／0（私人 `20261205_t09_formal_uat`）
- Notes：N1 **ACCEPTED**；N2 **CLEARED**（本 Closeout 文件同步）；N3 **ACCEPTED**（已補 UAT 非空 threshold 證據；**不**宣稱自動化 assertion 已修復）

## 公開 API 最終簽章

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
匯出工廠 Formal UAT 已 PASS；完整 V07／瀏覽器下載＝PENDING（T13-A）。不得以本任務 CLOSED 冒充母 V05／VP-005／完整產品 UAT。

## 依賴及禁止事項
結案後不重開 T06～T08；不自行啟動 T13-A／T14；不改 Frozen §8.2 除非另授。

## 品質及交接
- Independent CR／UAT／FA／Merge 證據見私人 Backup；PUBLIC 不含真實行情。
- Closeout tip／CI：見本輪報告（不於同一 Commit 預填自指 SHA）。
- 移交 T13-A：瀏覽器 CSV 下載；圖／表／CSV 同 revision（見 `T13A_pivot_editing_gui.md`）。
