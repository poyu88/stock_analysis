# T05｜ZigZag 自動轉折引擎

- 狀態：PUSH_PR_READY（本機 Commit 完成；本輪授權 Push／PR／CI；Merge／Independent CR／UAT 未授權）
- 對應需求：FR-04
- 前置依賴：T02（契約）、T03（D08 Snapshot）、T04（Pivot／ID 模式參考；**非**演算法前置）
- 驗收矩陣：V04／VP-004b（正式產品驗收仍 **PENDING**）
- 契約：SPEC §5.2（D02-T05-1～9）；Base master `4c29fd84fdc1f70431f4c75176ce74e3e7110a3e`
- Branch：`feature/t05-zigzag-engine`
- Implementation SHA：`928633d5da698388c99dd11046d87d0472ea6288`（含 OR-T05-N1～N5）
- Candidate HEAD：Closeout／PR tip（於 Push／PR 後登錄；本檔不預填自身 Commit SHA，見 Workflow §2.11）

## 輸入格式
analysis-ready `MarketSnapshot` + `AnalysisConfig(method=ZIGZAG, threshold=Decimal ratio, algorithm_version=zigzag-v1)`。

## 輸出格式
`PivotSet = tuple[Pivot, ...]`：含 `CONFIRMED`／`PROVISIONAL`、`confirmed_at_date`、確定性 `series_id`／`pivot_id`；錯誤走 `DomainError`。

## 實作範圍
純 Python O(n) NEUTRAL／UP／DOWN 狀態機；分離 high／low 索引；Decimal 門檻（運算元足夠精度＋精確 token）；S1 同棒極值優先；中立態歧義暫緩；末端暫定。不呼叫 Local Extrema；不擴 Pivot ambiguity 欄；不新增依賴。

## 驗收條件
合成 Golden exact-set PASS（本機）。V04／VP-004b 待 Independent CR＋固定行情 UAT 後再評。

## 依賴及禁止事項
不處理手動點／Undo／HYBRID／自動交易；不虛構日內順序；不重新下載行情；本輪不 Merge；不開始 T06+。

## 品質及交接
- 開工：讀 AGENTS.md、PRD、SPEC、Workflow、Coding Standards、TDD、Integrity、Pending 及相關任務；核對 repo、branch、HEAD、工作樹及 Owner 授權，不擴大範圍。
- TDD：依核准契約記錄 RED → GREEN → REFACTOR → REGRESSION；既有原型特徵化不是當次 RED。測試預期獨立於 SUT；合成資料清楚標記、不得冒充真實 UAT。
- 正式工具：依 [VALIDATION_PLAN](../test/VALIDATION_PLAN.md) 逐項執行 locked Ruff lint、format check、strict Mypy、pytest＋80% app branch coverage；記錄實際命令、exit code、摘要、證據與工程四態。
- 初始驗收：PENDING。缺條件登記 [VERIFICATION_PENDING](../VERIFICATION_PENDING.md)，寫明 Reason、Evidence、Next Action；已證實 FAIL 保留。更新 TDD_STATUS 及交接；自檢非 Independent CR。
- Commit／Push／PR／Merge／Tag 各自授權；禁止 Force Push、擅自啟動 DEFERRED、降低品質門檻、讀寫正式資料或建 Overall 聚合器。
