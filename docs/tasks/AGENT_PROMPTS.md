# Cursor Agent 專案指令（非第二套治理）
## A｜唯讀 preflight
```text
請唯讀核對 repo、branch、HEAD、工作樹、AGENTS.md、STANDARDS_VERSION.md、pyproject.toml、uv.lock、CI YAML 與 docs/audit/TEMPLATE_ADOPTION.md。
閱讀 docs/prd/PRD.md、docs/spec/SPEC.md、MODULE_DECOMPOSITION、DECISIONS_AND_HANDOFF、docs/tasks/TASK_PLAN.md、docs/test/VALIDATION_PLAN.md、docs/VERIFICATION_PENDING.md 以及原型。回報規格衝突、證據、待決策與可獨立完成任務。禁止改檔、安裝、網路行情下載、啟動 Dash、操作正式 DB 或 Git 寫入。缺條件 PENDING；不自行選寬鬆規則。停止等待 Owner 授權。
```
## B｜單任務實作（明確授權後）
```text
請只實作 Owner 指定的 TXX，@ 選取 docs/tasks/TXX_*.md；遵循 AGENTS.md 所列唯一權威文件。先確認前置依賴、已核准契約、可改檔清單與風險隔離；前置未授權不自行實作。RED/GREEN/REFACTOR/REGRESSION 真實留證，既有特徵化不冒充 RED。逐項執行 uv locked Ruff lint、format、Mypy、pytest，保留 exit code。缺可信條件列 PENDING 並登記；有效不符列 FAIL。不要降低門檻或建 Overall 聚合器。完成後更新 TDD_STATUS、Pending、交接。Commit、Push、PR、Merge、Tag 未逐項授權不得做；禁止 Force Push。
```
## C｜獨立 CR（另一角色）
```text
唯讀審查候選 SHA/diff、需求、契約、測試、獨立預期、證據及反規避。按 CR_TEMPLATE 寫 Finding ID/Severity/File/Line/Evidence/Rule/Risk/Fix/Verification。結論 PASS/PASS WITH NOTES/FAIL；未獨立執行不冒充 CR；不改碼或合併。必要問題修正後另做獨立複審。
```
## D｜UAT 與交接
```text
依 UAT_TEMPLATE 及 VALIDATION_PLAN，先核對隔離路徑、候選 SHA、資料授權、可信對帳基準。逐項四態；缺條件 PENDING，已證實 FAIL 保留。記錄 scope、repo/branch/HEAD、治理版本、命令及 exit code、證據、未決事項與下一個允許動作。不可以單元測試代替真實資料 UAT。停止等待獨立 Git 授權。
```
`/feature` 非母版已確認命令，不預設存在。
