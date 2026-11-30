# T04｜固定視窗局部極值

- 狀態：READY_FOR_PR（OR Remediation＋文件 Closeout；**未** CLOSED；V03／VP-004／OR-T04-N1 **PENDING**）
- 對應需求：FR-03
- 前置依賴：T02（資料契約）、T03／D08（analysis-ready Snapshot）
- 驗收矩陣：V03
- Branch：`feature/t04-local-extrema`（基準 master `971d659…`）
- Implementation SHA：`de6da4e921f45ef8702d01eabb578761e2df3515`
- Candidate HEAD：文件 Closeout 後之 PR Head（Push／PR 報告登錄）
- Algorithm version：`local-extrema-v1`

## 輸入格式
analysis-ready `MarketSnapshot`、`AnalysisConfig(method=LOCAL_EXTREMA, window=正整數)`。欄位定義以 `../spec/SPEC.md` 為準；D02-T04 已於 2026-11-30 核准（見 SPEC §5.1）。

## 輸出格式
`PivotSet`（型別別名 `tuple[Pivot, ...]`），含 window／status／confirmed_at_date；確定性 `series_id`／`pivot_id`；成功與錯誤採明確契約。

## 實作範圍
- 模組：`src/app/analytics/extrema.py`（純 Python；無 scipy）。
- High>=／Low<=；完整左右窗；左不足略過；右不足 PROVISIONAL；平台與非連續同價全保留；不同 window 獨立；同棒雙型可保留。
- 入口強制 `require_analysis_ready_snapshot`。

## 驗收條件
獨立 Golden Case LE-01～LE-18（`tests/test_local_extrema.py`）涵蓋確認日、短序列、平台、末端暫定、重算、未驗證拒絕、ID／排序。V03 本機單元：**PASS**；真實固定行情 UAT：**PENDING**（待後續授權）。Final Independent CR／CI／Merge：**PENDING**。

## 依賴及禁止事項
不強制高低交替；不計算 ZigZag；不新增第三方依賴；不下載真實行情；不修改原始參考 Python；不提前 T05～T17。

## T03 Closeout 附記（文件增補；不重開 T03）

- PR #2 MERGED；Merge SHA `971d6593983d7d262585265a17fe97b61e4b6ebb`
- master CI Run `46284097177` SUCCESS
- T03 CLOSED；UAT-T03-F1 Findings Resolution＝RESOLVED；VP-026＝PASS（歷史 FAIL 保留）
- Remaining Pending：VP-027／VP-028／VP-018／VP-015／VP-011；完整 V01 PENDING；CR-T03-N1～N4／CR-D08-N1～N3 OPEN／非阻擋

## 品質及交接
- 開工：讀 AGENTS.md、PRD、SPEC、Workflow、Coding Standards、TDD、Integrity、Pending 及相關任務；核對 repo、branch、HEAD、工作樹及 Owner 授權，不擴大範圍。
- TDD：依核准契約記錄 RED → GREEN → REFACTOR → REGRESSION；既有原型特徵化不是當次 RED。測試預期獨立於 SUT；合成資料清楚標記、不得冒充真實 UAT。
- 正式工具：依 [VALIDATION_PLAN](../test/VALIDATION_PLAN.md) 逐項執行 locked Ruff lint、format check、strict Mypy、pytest＋80% app branch coverage；記錄實際命令、exit code、摘要、證據與工程四態。
- 初始驗收：本機工具 PASS；產品 V03 真實 UAT／Independent CR／CI＝PENDING。缺條件登記 [VERIFICATION_PENDING](../VERIFICATION_PENDING.md)。更新 TDD_STATUS 及交接；自檢非 Independent CR。
- Commit／Push／PR／Merge／Tag 各自授權；禁止 Force Push、擅自啟動 DEFERRED、降低品質門檻、讀寫正式資料或建 Overall 聚合器。
