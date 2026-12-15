# Code Review Template

| 欄位 | 內容 |
|---|---|
| Reviewer | （獨立於實作角色） |
| 日期 | |
| 範圍（PR／分支／SHA） | |
| 結論 | `PASS`／`PASS WITH NOTES`／`FAIL` |

> `PASS WITH NOTES` 僅適用非阻擋問題。本結論不取代 UAT，亦不授權 Merge。

## Findings

| Finding ID | Severity | File | Line | Evidence | Violated Rule | Risk | Required Fix | Verification Method |
|---|---|---|---|---|---|---|---|---|
| CR-01 | | | | | | | | |

## 阻擋項追蹤

| Finding ID | 狀態 | 重驗證據 |
|---|---|---|
| | OPEN／RESOLVED | |

## 資安對照（適用時）

控制 ID 僅供追溯（見 `docs/SECURITY_POLICY.md`），不要求填滿全項矩陣。無對應攻擊表面 → 註明無此表面。任務未要求且未授權執行之工具 → 註明未採用／未授權，勿為每個工具強制 `PENDING`。已證實缺失 → Finding／工程 `FAIL`；待裁決修復方案可另列 NOTES 或待驗證項，不得覆蓋 `FAIL`。

| 控制 ID | 適用（是／否／無此表面） | Finding 或說明 | 證據層（文件／配置／實際驗證） |
|---|---|---|---|
| | | | |

## 備註（NOTES）

（非阻擋）
