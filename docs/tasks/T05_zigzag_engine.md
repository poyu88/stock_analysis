# T05｜ZigZag 自動轉折引擎

- 狀態：**CLOSED**
- 對應需求：FR-04
- 前置依賴：T02（契約）、T03（D08 Snapshot）、T04（Pivot／ID 模式參考；**非**演算法前置）
- 驗收矩陣：V04／VP-004b **PASS**；VP-004 總覽 **PASS**（V03＋V04）
- 契約：SPEC §5.2（D02-T05-1～9）
- Base master（合併前）：`4c29fd84fdc1f70431f4c75176ce74e3e7110a3e`
- Implementation SHA：`928633d5da698388c99dd11046d87d0472ea6288`
- Reviewed／Candidate／CI Head：`c767b4a402a9ba7edc687f00dd4642bc2f618ac4`
- PR：[#5](https://github.com/poyu88/stock_analysis/pull/5) MERGED
- Merge SHA：`6ef5c64e0d6afbeed1ab03c9ab11aa84053fee4c` @ 2026-11-30T06:55:32Z
- master CI（Merge）：[46369854854](https://github.com/poyu88/stock_analysis/actions/runs/46369854854) SUCCESS
- Independent CR：PASS WITH NOTES；固定行情 UAT／Prefix／Decimal：PASS
- 私人證據：`20261130_t05_independent_cr_uat`（Manifest 37；runners 已封存）
- 開發環境 pytest：160 passed；Clean Clone：159 passed＋1 skipped（私有原型 SHA；skip≠完整性 PASS）

## 輸入格式
analysis-ready `MarketSnapshot` + `AnalysisConfig(method=ZIGZAG, threshold=Decimal ratio, algorithm_version=zigzag-v1)`。

## 輸出格式
`PivotSet = tuple[Pivot, ...]`：含 `CONFIRMED`／`PROVISIONAL`、`confirmed_at_date`、確定性 `series_id`／`pivot_id`；錯誤走 `DomainError`。

## 實作範圍
純 Python O(n) NEUTRAL／UP／DOWN 狀態機；分離 high／low 索引；Decimal 門檻（運算元足夠精度＋精確 token）；S1 同棒極值優先；中立態歧義暫緩；末端暫定。不呼叫 Local Extrema；不擴 Pivot ambiguity 欄；不新增依賴。

## 驗收條件
合成 Golden exact-set、Independent CR、固定行情 UAT（2330.TW 1y；2%／5%／10%）與 Prefix Replay 已完成。其他 ticker／period 未覆蓋項另列 Pending，≠完整產品 UAT（VP-011）。

## 依賴及禁止事項
不處理手動點／Undo／HYBRID／自動交易；不虛構日內順序。結案後不重開 T01～T04；T06+ 待 Owner 另授。

## 品質及交接
- Independent CR／UAT 證據見私人 Backup；公開 repo 不含真實行情。
- CR-T05-N1～N4：OPEN／非阻擋（Owner 接受）。
- Temp Clean Clone 依 Backup Policy §7.3 於 CLOSED 後例行清理（方案 B）。
