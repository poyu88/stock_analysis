# T09｜高低點獨立 CSV 匯出

- 狀態：**CONTRACT_FROZEN**（Owner 2026-12-05；實作另授）
- 對應需求：FR-07
- 前置依賴：T02（CLOSED）；實務銜接 T07 committed Session（CLOSED）
- 驗收矩陣：V07（**匯出工廠＠T09**；瀏覽器下載／同 revision＠T13-A）
- 契約：SPEC §8.2（D08-T09 Frozen）
- Base master：`972fdda15258bbce4f72dad975074d8823260e70`
- Contract Freeze：本輪 docs-only（Frozen ≠ Implementation／V07 PASS）

## 公開 API（凍結）

```python
export_pivots_csv(committed_session: Session) -> ExportResult
```

`ExportResult`（不可變）：`csv_bytes`、`filename`、`session_id`、`revision`、`row_count`。

## 輸入格式
Application 提供之當前 **committed** `Session`。工廠只讀 Effective；不新增 Commit 驗證框架。欄位與行為以 `../spec/SPEC.md` §8.2 為準。

## 輸出格式
UTF-8 BOM CSV bytes；檔名 `{safe_ticker}_pivots_r{revision}.csv`；固定 15 欄；空 Effective 成功僅標頭（`row_count=0`）。非法輸入沿用既有 `DomainError`。

## 實作範圍
- 完整 ZZ `effective_pivots`；忠實保留既有結構序（含同棒雙極兩種合法序）；不重排、不派生。
- 不匯出 AUTO／LE／Tombstone／事件；不受縮放／圖例隱藏影響。
- 落點：`src/app/exporting/pivots_csv.py`；優先 stdlib `csv`；不新增依賴。

## 驗收條件
BOM／欄序／空表／精度 round-trip／tombstone 不出現／revision 一致；**同棒雙極兩種結構序均為必要測試**。V07 工廠 PASS ≠ 瀏覽器下載 PASS（T13-A）。

## 依賴及禁止事項
不以波段 CSV 取代點位 CSV；不重新下載行情；不重開 T06～T08；不提前 T13-A／T14。Frozen ≠ 實作授權。

## 品質及交接
- 開工（實作另授時）：讀 AGENTS.md、PRD、SPEC §8.2、Workflow、Coding Standards、TDD、Integrity、Pending 及相關任務；核對 repo、branch、HEAD、工作樹及 Owner 授權，不擴大範圍。
- TDD：依核准契約記錄 RED → GREEN → REFACTOR → REGRESSION；既有原型特徵化不是當次 RED。測試預期獨立於 SUT；合成資料清楚標記、不得冒充真實 UAT。
- 正式工具：依 [VALIDATION_PLAN](../test/VALIDATION_PLAN.md) 逐項執行 locked Ruff lint、format check、strict Mypy、pytest＋80% app branch coverage；記錄實際命令、exit code、摘要、證據與工程四態。
- 初始驗收：PENDING（契約已 Frozen；實作／V07 未執行）。缺條件登記 [VERIFICATION_PENDING](../VERIFICATION_PENDING.md)。更新 TDD_STATUS 及交接；自檢非 Independent CR。
- Commit／Push／PR／Merge／Tag 各自授權；禁止 Force Push、擅自啟動 DEFERRED、降低品質門檻、讀寫正式資料或建 Overall 聚合器。
