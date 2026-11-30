# T04｜固定視窗局部極值

- 狀態：**CLOSED**（PR #3 MERGED；master CI SUCCESS；Owner 接受 Independent CR＋固定行情 UAT）
- 對應需求：FR-03
- 前置依賴：T02（資料契約）、T03／D08（analysis-ready Snapshot）
- 驗收矩陣：V03（本範圍 **PASS**）
- Branch：`feature/t04-local-extrema`（基準 master `971d659…`）
- Implementation SHA：`de6da4e921f45ef8702d01eabb578761e2df3515`
- Reviewed／Candidate／CI Head：`b0e6e04e6b21c1096712e732bcabcad3629e9b6d`
- Merge SHA：`b9ff152b51e341b4d65dbdac66d33c770daf97d7`（2026-11-30T02:34:48Z）
- master CI：Run `46341750088` SUCCESS（`headSha`＝Merge SHA）
- Algorithm version：`local-extrema-v1`

## 輸入格式
analysis-ready `MarketSnapshot`、`AnalysisConfig(method=LOCAL_EXTREMA, window=正整數)`。欄位定義以 `../spec/SPEC.md` 為準；D02-T04 已於 2026-11-30 核准（見 SPEC §5.1）。

## 輸出格式
`PivotSet`（型別別名 `tuple[Pivot, ...]`），含 window／status／confirmed_at_date；確定性 `series_id`／`pivot_id`；成功與錯誤採明確契約。

## 實作範圍
- 模組：`src/app/analytics/extrema.py`（純 Python；無 scipy）。
- High>=／Low<=；完整左右窗；左不足略過；右不足 PROVISIONAL；平台與非連續同價全保留；不同 window 獨立；同棒雙型可保留。
- 入口強制 `require_analysis_ready_snapshot`；`algorithm_version` 須等於 `local-extrema-v1`。

## 驗收條件
- 合成 Golden Case LE-01～LE-18＋OR-T04-N3：本機／Clean Clone 通過。
- Final Independent CR：**PASS WITH NOTES** @ `b0e6e04…`（無阻擋）。
- 固定行情 UAT（2330.TW 1y／w=5/10/20/60）：**PASS**（獨立 Oracle 全集合）。
- V03（T04 範圍）：**PASS**（Owner 2026-11-30）。
- Clean Clone：126 passed＋1 skipped（skip＝私有原型 SHA；≠完整性 PASS）；cover 88.37%。

## Independent CR Notes（非阻擋；Owner 接受）

| ID | 處理 |
|---|---|
| CR-T04-N1 | OPEN／非阻擋；UAT 全集合已補；後續關鍵演算法優先 exact-set（本輪不改已驗收測試） |
| CR-T04-N2 | 真實樣本同棒雙型 **N/A**；合成 LE-15 仍為必要功能證據 |
| CR-T04-N3 | stage_e 缺 `currency`；UAT 以 D07／Provider 預設 **TWD** 重建並留追溯；原始證據未改 |

## Owner／OR 狀態

- OR-T04-N1：**RESOLVED**；OR-T04-N2～N4：**RESOLVED**
- VP-004：**不得**整列 PASS → 見 VP-004a（V03 PASS）／VP-004b（V04 PENDING）

## 依賴及禁止事項
不強制高低交替；不計算 ZigZag；不新增第三方依賴；不下載真實行情入 PUBLIC repo；不修改原始參考 Python。

## T03 Closeout 附記（文件增補；不重開 T03）

- PR #2 MERGED；Merge SHA `971d6593983d7d262585265a17fe97b61e4b6ebb`
- master CI Run `46284097177` SUCCESS
- T03 CLOSED；UAT-T03-F1 Findings Resolution＝RESOLVED；VP-026＝PASS（歷史 FAIL 保留）

## 品質及交接
- Commit／Push／PR／Merge／Tag 各自授權；禁止 Force Push、擅自啟動 DEFERRED、降低品質門檻、讀寫正式資料或建 Overall 聚合器。
- 私人正式證據：`…\_private_backups\stock_analysis\20261130_t04_independent_cr_uat`（Manifest 32／32 核對通過）。
- 隔離環境清理待 Owner 另授權；本輪不清理。
