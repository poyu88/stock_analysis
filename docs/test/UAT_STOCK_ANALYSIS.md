# UAT｜股票分析專案（未執行）
執行者、日期、PR／branch／SHA、授權與可信資料待補。計畫隔離路徑 `data/uat/stock_analysis/`、`output/uat_stock_analysis/`；尚未在目標 repo 核對，不能宣稱隔離實測。依母版 UAT_TEMPLATE 及 VALIDATION_PLAN。

| ID | 項目 | 工程狀態 | 證據 |
|---|---|---|---|
| U1 | 股價／K線 V01–02 | PENDING | none |
| U2 | 高低點 V03–04 | PENDING | none |
| U3 | 手動增刪／Undo V05–06 | PENDING | 引擎子集＠T07 PASS ≠ GUI；瀏覽器＠T13-A-1 |
| U3b | Session Persistence V06p | **PASS**（T13-A-2 CLOSED＠`07eb43b…`；FA ACCEPT WITH NOTES） | SPEC §9.2；私人 `20261208_t13a2_formal_uat/`；≠ 母 VP-005／A-3 |
| U4 | 高低點 CSV V07 | **PASS WITH NOTES**（A-3 ENG 6／6＋OL 4／4；FA READY） | T09 工廠 PASS；A-1 下載功能 CLOSED；A-3 Formal UAT＠`5412438…`／`UAT_T13A3_V07_UI.md`；≠ 母 VP-005 PASS；FA／Merge 另授 |
| U5 | 交易及未實現損益 V08–10 | PENDING | none |
| U6 | P1 V11–13（依核准範圍） | PENDING | none |
| U7 | 整合與安全 V14 | PENDING | 極點 GUI／捷鍵＠T13-A-1；Persistence＠T13-A-2；交易／PnL＠T13-B |

業務裁決尚未作成；裁決條件由 Owner 核准，不是工程 Overall 聚合器。真實交易資料、期初、成本法及獨立對帳未提供。
