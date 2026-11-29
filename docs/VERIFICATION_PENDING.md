# Verification Pending｜股票分析專案

新專案初始化登記，非母版歷史結果。依 AGENT_INTEGRITY 四態；缺條件登記，重驗追加證據，不覆寫歷史 FAIL。

| ID | Requirement | Acceptance Criteria | Status | Reason | Evidence | Next Action |
|---|---|---|---|---|---|---|
| VP-001 | 母版導入／目標 repo | 核對來源 SHA、規範版本、實際設定與路徑 | PASS（本機導入） | 本機已於 `C:\Users\billh\python_test\stock_analysis` 導入 pin SHA；**遠端 GitHub／CI 仍未建立** | `docs/audit/TEMPLATE_ADOPTION.md`；`EV-T01-INHERIT-HASH*.txt` | Owner 授權建立 Private remote 後另驗 CI |
| VP-001b | 遠端 GitHub Actions | 候選 SHA 必要 jobs（ruff／mypy／pytest）SUCCESS | **PASS** | Push `7653bb1…` 觸發 Python CI；Run `46246159328` conclusion=success；jobs ruff／mypy／pytest 皆 success | `https://github.com/poyu88/stock_analysis/actions/runs/46246159328`；私人 `EV-REMOTE-CI-RUN-JSON.txt` | 後續 Commit 須各自查對應 SHA 的 CI；本項僅證明 Initial Commit |
| VP-002 | 業務依賴與本機工具 | locked sync、各必要工具各有 exit code 及證據 | PASS（工程工具）／PENDING（業務依賴） | 工程工具鏈已 PASS；pandas／yfinance／plotly／dash **尚未**授權安裝 | `EV-T01-UV-SYNC.txt` 等 | 後續任務授權後再 lock／重驗 |
| VP-003 | 行情真實資料 UAT V01/V02 | 來源快照及逐列一致 | PENDING | 未下載或提供快照；本輪禁止行情下載 | none | Owner 授權行情讀取與隔離快照 |
| VP-004 | 極值與 ZigZag V03/V04 | D02 確認且獨立預期測試通過 | PENDING | 邊界/平台/同日規則待核准；未實作 | SPEC §5 | 核准 D02，執行 T04/T05 |
| VP-005 | 編輯/Undo/CSV V05–V07 | D03 核准，圖表/匯出同 revision | PENDING | 未實作／未核准 D03 | SPEC §6/8 | 核准 D03，T06–T09 |
| VP-006 | 交易與損益 V08–V10 | 成本口徑及可信真實交易對帳逐日一致 | PENDING | D01/D04 未決，缺交易及期初 | 原型範例非真實證據 | 取得核准成本法、資料與獨立對帳 |
| VP-007 | UI 與部署 V14（UI 子項） | 真實瀏覽器操作與效能及隔離符合 | PENDING | 未啟動、D05 未決；T01 僅完成初始化子項 | T01 報告 K 節 | T13、核准部署/效能條件 |
| VP-008 | P1 V11–V13 | Owner 確認發布範圍並完成適用驗證 | PENDING | D06：T14–T16 列後續 P1 | PRD | 授權後 T14–T16；若確定不適用附理由 |
| VP-009 | （併入 VP-001b） | — | N/A | 與 VP-001b 合併，避免重複 | — | 使用 VP-001b |
| VP-010 | Independent CR | 獨立 reviewer、真實 findings 與結論；無未關閉阻擋性 Finding | **PASS** | 完整 T01 Independent CR 已執行並經 Owner 接受；Verdict＝**PASS WITH NOTES**（CR 三態，勿寫入本欄） | `docs/test/INDEPENDENT_CR.md`（T01 Final）；歷史 Manifest `c26fd7…` | 後續變更另開 CR；遠端 CI 見 VP-001b |
| VP-011 | UAT 業務裁決 | 隔離環境與 Owner 核准契約及證據 | PENDING | 未執行 | none | 取得真實資料及 UAT 授權 |
| VP-012 | Cursor Hooks runtime | 若採用，依實際 runtime 契約重驗 | PENDING | NOT_RUN；L3 非本案完整安全邊界 | 母版 L3 | Owner 決定是否啟用並核實 |
| VP-013 | Manifest 外部相容 | 取得可信 consumer/schema 並驗證 | PENDING | 未知外部消費者；overall DEPRECATED | template | 不修改模板；若使用外部 consumer 再驗證 |
| VP-014 | 備份與暫存根 | Owner 指定唯一根、路徑核對 | PASS | Backup=`...\ _private_backups`；Temp=`...\ _temp`；子目錄 `stock_analysis` 已用 | BACKUP_INDEX | 維持單一根；不自建第二根 |
| VP-015 | 公司行動/行情口徑 | D07及 D01/D04 核准且有權威來源 | PENDING | 未核准或取得可信資料 | SPEC §4/7 | 核准並提供對帳及行情口徑 |

## Historical FAIL（不覆寫）

| ID | Item | Status | Evidence |
|---|---|---|---|
| T01-IMPORT-BROKEN | demo 刪除後 `__init__` 仍引用 → import FAIL | FAIL→已重驗 PASS | `EV-T01-IMPORT-FAIL-before.txt`；`EV-T01-IMPORT-PASS-after.txt` |
| T01-FORMAT-1 | 首次 `ruff format --check` 因 bootstrap test 格式 FAIL | FAIL→已重驗 PASS | `EV-T01-RUFF-FORMAT.txt`；`EV-T01-RUFF-FORMAT-RECHECK.txt` |
| CR-01 | 必要測試 `assert prototype.is_file()` 依賴 gitignored 私有原型 → 無檔環境 FAIL | FAIL→修復後複審 **RESOLVED**（Owner 登記；歷史 FAIL 保留） | `EV-CR01-BEFORE-ISO-PYTEST.txt`；`INDEPENDENT_CR.md` Resolution |

## 私有來源完整性（VP-016；分環境）

| 範圍 | Status | Evidence | 說明 |
|---|---|---|---|
| DEV／本機有原型檔 | **PASS**（私有完整性） | 最終回歸 DEV pytest；SHA `767574…` | 僅適用有檔環境 |
| ISO／CI 無原型檔 | **N/A／未執行完整性** | ISO：25 passed + 1 skipped | skip＝工具原生；**不得**當來源完整性 PASS |
| 正式必要產品／工程測試（無私有檔） | 見最終 DEV／ISO 品質結果 | `EV-FINAL-*` | 與私有完整性分離 |

| ID | Requirement | Status | Reason | Next Action |
|---|---|---|---|---|
| VP-016 | 原型 SHA 完整性（分環境） | 見上表 | 不可用單一狀態混淆 CI 與私有完整性 | Commit 仍排除原型；有檔環境持續核對 |
| CR-04 | `input/reference` 文件可提交性 | OPEN（非阻擋） | `input/*` 使原型／README／`.gitkeep` 皆 ignore；Owner 接受現階段不改 `.gitignore` | 若正式文件缺失成問題再授權調整例外順序 |
