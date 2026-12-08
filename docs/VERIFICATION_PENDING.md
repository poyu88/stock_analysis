# Verification Pending｜股票分析專案

新專案初始化登記，非母版歷史結果。依 AGENT_INTEGRITY 四態；缺條件登記，重驗追加證據，不覆寫歷史 FAIL。

| ID | Requirement | Acceptance Criteria | Status | Reason | Evidence | Next Action |
|---|---|---|---|---|---|---|
| VP-001 | 母版導入／目標 repo | 核對來源 SHA、規範版本、實際設定與路徑 | PASS（本機導入） | 本機已於 `C:\Users\billh\python_test\stock_analysis` 導入 pin SHA；**遠端 GitHub／CI 仍未建立** | `docs/audit/TEMPLATE_ADOPTION.md`；`EV-T01-INHERIT-HASH*.txt` | Owner 授權建立 Private remote 後另驗 CI |
| VP-001b | 遠端 GitHub Actions | 候選 SHA 必要 jobs（ruff／mypy／pytest）SUCCESS | **PASS** | Push `7653bb1…` 觸發 Python CI；Run `46246159328` conclusion=success；jobs ruff／mypy／pytest 皆 success | `https://github.com/poyu88/stock_analysis/actions/runs/46246159328`；私人 `EV-REMOTE-CI-RUN-JSON.txt` | 後續 Commit 須各自查對應 SHA 的 CI；本項僅證明 Initial Commit |
| VP-002 | 業務依賴與本機工具 | locked sync、各必要工具各有 exit code 及證據 | PASS（工程工具＋已授權業務依賴）／PENDING（其餘未 lock 項） | 工程工具鏈已 PASS；已授權並 lock：`pandas`／`yfinance`／`plotly>=7.2.0`（T08）；**dash>=4.5.2**（T13-A-1；R4）；`import app` 仍不載入 dash | `pyproject.toml`／`uv.lock`；T13-A-1 tests | 維持；不連帶其他非必要依賴 |
| VP-003 | 行情真實資料 UAT V01/V02 | 來源快照及逐列一致 | PENDING | T03 完成 12／12 OHLC 對帳；Volume＝VP-027；T08 圖表工廠 Formal UAT **PASS**（17／0／1）≠ 完整 V02 PASS；UAT-14＠T13-A-1 **PASS**；完整 V02／母整合敘述仍未裁 | `20261129_t03_d08_rereview_uat`；`20261204_t08_formal_uat`；`UAT_T13A1` | 維持 PENDING；≠ 工廠／T08／T13-A CLOSED 關閉本列 |
| VP-004 | 極值與 ZigZag V03/V04（總覽） | VP-004a＋VP-004b 均 PASS | **PASS** | V03／V04 解除條件均已滿足（僅涵蓋局部極值＋ZigZag 驗收範圍；≠完整產品 UAT／VP-011） | VP-004a／b；SPEC §5／§5.2 | 維持；其他產品驗收另列 |
| VP-004a | V03 局部極值（T04／FR-03） | D02-T04 核准；合成 Golden＋固定行情 UAT；Independent CR 無阻擋 | **PASS** | Owner 2026-11-30 接受 CR PASS WITH NOTES＋UAT PASS；Reviewed `b0e6e04…`；Merge `b9ff152…` | 私人 `20261130_t04_independent_cr_uat`；`INDEPENDENT_CR.md` T04；PR #3 | Notes CR-T04-N1～N3 維持 OPEN／非阻擋 |
| VP-004b | V04 ZigZag（T05／FR-04） | D02-ZigZag 核准；合成 Golden＋Independent CR＋固定行情 UAT | **PASS** | Owner 2026-11-30 接受 CR PASS WITH NOTES＋UAT／Prefix／Decimal PASS；Reviewed `c767b4a…`；Merge `6ef5c64…`；master CI `46369854854` | 私人 `20261130_t05_independent_cr_uat`；PR #5 | Notes CR-T05-N1～N4 OPEN／非阻擋；其他 ticker／period 未覆蓋≠完整產品 UAT |
| VP-005 | 編輯/Undo/CSV V05–V07 | 母項：V05a＋V05b＋V05c 及 V06／V07 條件滿足；圖表/匯出同 revision | **PASS** | Owner G2.5 Parent Closeout（2026-12-08）明示；子項 V05a／b／c／VP-005d／VP-005e 皆 PASS；V07-UI **PASS**＠T13-A-3（`5412438…`）；Closeout tip `ebae966…` CI SUCCESS；≠ VP-011 | SPEC §6/6.1/6.4/8.2/9.2；`FA_CLOSEOUT_T13A3.md`；`UAT_T13A3_V07_UI.md`；TDD_STATUS G2.5 | 維持；業務 UAT 見 VP-011 |
| VP-005e | Session Persistence V06p（T13-A-2） | SPEC §9.2／OD-A2 **Frozen**（P1–P4）：Checkpoint round-trip＋跨重啟＋損毀／不相容／寫入失敗／重試不增 revision | **PASS** | Owner FA **ACCEPT WITH NOTES**（2026-12-08）；Accepted Candidate `07eb43b…`；Formal UAT 9/9 PASS；Finding W2-02 CLEARED；N1／N5／N6／D2 ACCEPTED；≠ 母 VP-005／A-3 | 私人 `20261208_t13a2_formal_uat/UAT_REPORT_T13A2.md`；`FA_CLOSEOUT_T13A2.md`；SPEC §9.2 | T13-A-2 **CLOSED**；A-3／母整合另授 |
| VP-005a | V05a 核心編輯（T06-A） | D03-T06-A；合成 Golden＋Independent CR＋固定行情 UAT | **PASS** | Owner 2026-12-01 接受 CR PASS WITH NOTES＋UAT PASS；Reviewed `d9c5cba…`；Merge `7ebb606…`；master CI `46555319538` | 私人 `20261201_t06a_independent_cr_uat`；PR #6 | Notes CR-T06A-N1～N4 OPEN／非阻擋；≠母 V05／VP-005 |
| VP-005b | V05b 智慧補點（T06-B） | D03-T06-B；合成 Golden＋Independent CR＋固定行情 UAT | **PASS** | Owner 2026-12-02 Final Acceptance；Candidate `11831aa…`；CR PASS WITH NOTES；UAT 13／13；Merge `4cfe7af…`；master CI `46818941305` SUCCESS；T06-B CLOSED；ICR-T06B-N1～N5 OPEN／非阻擋 | 私人 `20261202_t06b_independent_cr_uat`；SPEC §6.2；PR #7 | Notes 維持 OPEN；≠母 VP-005 |
| VP-005c | V05c 震盪／同棒（T06-C） | D03-T06-C Frozen 後：實作＋合成 Golden＋Independent CR＋固定行情 UAT | **PASS** | Owner 2026-12-04 Final Acceptance＋Merge／Closeout；Accepted Candidate `e4255b1…`；Merge `ed8b414…`；master CI `47310230308` SUCCESS；ICR PASS WITH NOTES（N2 CLEARED）；UAT 16／0／1；T06-C **CLOSED**；≠母 VP-005 | 私人 `20261204_t06c_formal_uat`／`20261204_t06c_independent_cr`；PR #9；SPEC §6.3 | Notes N1／N3／N4／N5 OPEN／非阻擋 |
| VP-005d | V06 Session／Undo（T07） | D03-T07／SPEC §6.4 Frozen 後：實作＋合成 Golden（含 30 步邊界、連續 Undo、revision 防重用、跨 Session stale、RESET／RECONFIGURE 完整撤銷）＋Independent CR＋固定行情 UAT | **PASS** | Owner 2026-12-04 Final Acceptance＋Merge／Closeout；Accepted Candidate `3a9a875…`；Merge `8de6fcb…`；master CI `47330528536` SUCCESS；ICR PASS WITH NOTES（N1–N3 CLEARED）；UAT 16／0／0；T07 **CLOSED**；≠母 VP-005 | SPEC §6.4；`T07_session_undo.md`；私人 `20261204_t07_formal_uat`／`20261204_t07_independent_cr`；PR #10 | Notes N4–N6 OPEN／非阻擋；≠母 VP-005 |
| VP-006 | 交易與損益 V08–V10 | 成本口徑及可信真實交易對帳逐日一致 | PENDING | D01/D04 未決，缺交易及期初 | 原型範例非真實證據 | 取得核准成本法、資料與獨立對帳 |
| VP-007 | UI 與部署 V14（UI 子項） | 真實瀏覽器操作與效能及隔離符合 | PENDING | T13-A **CLOSED WITH NOTES**（極點 GUI／Persistence／V07-UI 已履）；部署／效能門檻仍未決；完整 V14（含交易／PnL）待 T13-B | T01 報告 K 節；TASK_PLAN；SPEC §8.1／§9.1／§9.2 | 部署/效能另裁；T13-B＝交易／PnL |
| VP-008 | P1 V11–V13 | Owner 確認發布範圍並完成適用驗證 | PENDING | D06：T14–T16 列後續 P1 | PRD | 授權後 T14–T16；若確定不適用附理由 |
| VP-009 | （併入 VP-001b） | — | N/A | 與 VP-001b 合併，避免重複 | — | 使用 VP-001b |
| VP-010 | Independent CR | 獨立 reviewer、真實 findings 與結論；無未關閉阻擋性 Finding | **PASS** | 完整 T01 Independent CR 已執行並經 Owner 接受；Verdict＝**PASS WITH NOTES**（CR 三態，勿寫入本欄） | `docs/test/INDEPENDENT_CR.md`（T01 Final）；歷史 Manifest `c26fd7…` | 後續變更另開 CR；遠端 CI 見 VP-001b |
| VP-011 | UAT 業務裁決 | 隔離環境與 Owner 核准契約及證據 | PENDING | 未執行 | none | 取得真實資料及 UAT 授權 |
| VP-012 | Cursor Hooks runtime | 若採用，依實際 runtime 契約重驗 | PENDING | NOT_RUN；L3 非本案完整安全邊界 | 母版 L3 | Owner 決定是否啟用並核實 |
| VP-013 | Manifest 外部相容 | 取得可信 consumer/schema 並驗證 | PENDING | 未知外部消費者；overall DEPRECATED | template | 不修改模板；若使用外部 consumer 再驗證 |
| VP-014 | 備份與暫存根 | Owner 指定唯一根、路徑核對 | PASS | Backup=`...\ _private_backups`；Temp=`...\ _temp`；子目錄 `stock_analysis` 已用 | BACKUP_INDEX | 維持單一根；不自建第二根 |
| VP-015 | 公司行動/行情口徑 | D07及 D01/D04 核准且有權威來源 | PENDING | D07（T03 行情查詢口徑）已核准並落地；D01/D04（成本/損益與公司行動財務口徑）仍未核准 | SPEC §4/7；T03 任務與測試 | 待 D01/D04 核准與真實對帳來源 |
| VP-017 | WaveRow `change_pct`／`retrace_pct` 單位 | SPEC 明確單位（比例 vs 百分數）並有獨立預期 | PENDING | Owner 已鎖定 ZigZag threshold 為內部小數；**未**將同一規則套用至 wave 百分比欄 | SPEC §2 WaveRow；T02 tests 僅驗證有限浮點 | Owner 裁示單位後更新契約／測試 |
| VP-018 | 空 Snapshot 與行情成功語意 | 空 bars 是否可稱為查詢成功；與 provider 錯誤區分 | PENDING | T03 已落地語意：`SUCCESS_WITH_DATA` / `SUCCESS_NO_DATA`（需 `no_data_confirmed=True`）/ 原因不明空回應→`PROVIDER_UNAVAILABLE`；OR-T03-N1 與 OR-T03-N5/N6 已補強 adapter/provider 邊界錯誤契約；惟尚未有真實 Yahoo 行為與 UAT 證據 | `tests/test_market_provider.py`；OR-T03 evidence；T03 本機回歸 | 後續授權真實行情驗證與 UAT 證據補齊 |
| VP-019 | CostPolicy 字面值完整詞彙 | fee_mode／corporate_action_policy／PnlRow.calculation_status 受控詞彙 | PENDING | T02 僅保留非空字串＋可表示之 CostMethod 標籤；D01 未核准 | `CostPolicy`／`PnlRow` | D01 核准後鎖定詞彙 |
| VP-020 | T02 遠端 CI／Independent CR（總覽） | 見 VP-020a／VP-020b 分項皆 PASS | **PASS**（總覽＝分項皆滿足） | 分項分別取證；CR Verdict＝PASS WITH NOTES（CR 三態，勿寫入本欄） | `INDEPENDENT_CR.md` T02；Run `46262142632` | Merge 後另核 master Push CI（不改寫本項 Reviewed Head CI） |
| VP-020a | T02 遠端 CI（Feature／PR） | 對應 Feature Head SHA 之必要 Jobs SUCCESS | **PASS** | Run `46262142632`；event=`pull_request`；`headSha`=`edac0d4…`；ruff／mypy／pytest success | https://github.com/poyu88/stock_analysis/actions/runs/46262142632 | 若文件 Commit 產生新 Head，須另核對該 Head 之 PR CI |
| VP-020b | T02 Independent CR | Independent CR 結論；無未關閉阻擋 Finding；Owner Acceptance | **PASS** | Verdict＝**PASS WITH NOTES**（CR 三態）；Owner 2026-11-29 接受；阻擋 Finding＝無 | `docs/test/INDEPENDENT_CR.md` T02；私人 `CR_REPORT_T02.md` | Notes CR-T02-N1／N2 另追蹤 |
| VP-021 | ZigZag threshold 上下界（資料契約欄位） | 內部比例 0.005–0.30 與 PRD FR-04「可調 0.5–30%」一致；越界拒絕可驗證 | **PASS**（契約欄位） | Owner 接受 PRD FR-04 範圍適用於 ZigZag threshold 契約欄位；實作 `_validate_threshold`＋越界測試（如 `Decimal("5")` 拒絕）；**≠** D02 演算法政策核准 | PRD FR-04；`models.py`；`test_analysis_config_rejects_percent_scale_threshold`；Owner Closeout 裁示 | 演算法行為仍見 VP-004／D02 |
| VP-022 | Snapshot 多根 bar_idx 連續性／日期遞增 | T03 Preflight 確認 SPEC 依據、責任邊界（契約 vs normalize）、缺口處理與測試 | PASS | 已依 Owner 裁示採分層責任 C：Normalizer 生成排序與連續 `bar_idx`；Domain 強化非空集合不變性（遞增唯一日期、0 起連續索引、actual range 對齊）；OR-T03 抽查涵蓋 JSON 反序列化路徑 | `src/app/domain/models.py`；`src/app/market/normalize.py`；`tests/test_domain_models.py`；`tests/test_market_provider.py` | 後續 Independent CR 針對 T03 差異複核 |
| VP-023 | T02 獨立人工 UAT | 書面確認不適用或完成 UAT | **N/A** | T02 為 M01 資料契約模組：無 UI／無 provider 網路行為／無真實交易路徑；契約子項已由自動化單元測試覆蓋；Owner＋Reviewer 接受不需獨立人工 UAT | PRD／SPEC／T02／VALIDATION_PLAN；`INDEPENDENT_CR.md` §M | **≠** 完整產品 UAT；VP-011 仍 PENDING |
| VP-024 | T03 遠端 PR CI | 對應 T03 PR Head SHA 之必要 Jobs（ruff/mypy/pytest）SUCCESS | **PASS** | D08／UAT Reviewed Head `c6b7c93…`：Run `46280258621` success（ruff／mypy／pytest）；歷史 Run `46272387852` @ `8ec1a66…` 保留 | https://github.com/poyu88/stock_analysis/actions/runs/46280258621 | 若結案文件 Commit 產生新 Head，須另核對該 Head PR CI（僅文件差異可承接） |
| VP-025 | T03 Independent CR | 獨立 reviewer 完成 Diff 審查；無未關閉阻擋 Finding | **PASS** | 原 CR PASS WITH NOTES @ `8ec1a66…`；D08 Re-Review PASS WITH NOTES @ `c6b7c93…`；Owner 2026-11-30 接受；阻擋 Finding 無 | `INDEPENDENT_CR.md` T03；私人 `CR_REPORT_T03.md`／`CR_REREVIEW_T03_D08.md` | Notes CR-T03-N1～N4／CR-D08-N1～N3 維持 OPEN／非阻擋 |
| VP-026 | UAT-T03-F1 非交易日幽靈 K 棒 | 分析就緒入口強制交易日驗證；經確認非交易日不得進入有效 Bars；無 calendar 不得冒充就緒 | **PASS** | Owner 接受 F1 Resolution（10／10）；Merge 阻擋解除；**歷史 FAIL 列永久保留** | `20261129_t03_d08_rereview_uat`；`EV-F1-RESOLUTION.md` | Findings Resolution＝RESOLVED（見 Historical FAIL 註記） |
| VP-027 | Volume 獨立對帳口徑 | Yahoo vs TWSE/TPEx exact 或具權威單位映射 | PENDING | 真實 UAT OHLC PASS；Volume exact 0／242（單位未決）；**非** T03 Merge 必要阻擋 | Stage F reconcile | 查明單位／交易範圍後重對 |
| VP-028 | 長期交易所交易日來源 | 可追溯 TWSE/TPEx／臨時休市來源納入正式 Provider 預設路徑 | PENDING | 本輪 UAT 注入 TWSE TAIEX 市場日曆（涵蓋 2023-11-01…2026-11-29；適用 `.TW/.TWO/^TWII` 本輪驗收）；長期自動更新／預設來源／臨時休市維運未完成；超出涵蓋不得冒充已驗證；**非** T03 Merge 必要阻擋 | D08；`session.py`；`EV-E-CALENDAR-META.json` | Owner 授權長期來源／維運方案 |
| VP-029 | Stage C 歷史 Temp 清理 | 清單授權＋§7.3 全滿足＋清理紀錄入 Backup；不得僅依 CLOSED／目錄名刪除 | **PASS** | Owner Final Review 2026-11-30 接受；清單 `CLC-20261130-STAGE-C1-v1`；C2 22／22 DELETED；CLEANUP_LOG／INDEX Retention 在私人 Backup；實際 Free ≈+253 MB；基準 `b38e721…`；DEV-ISO-N1 RESOLVED；Stage A／B／C1／C2 CLOSED | `20261130_stage_c1_evidence_preservation/CLEANUP_LOG.md`；`STAGE_C2_CLOSEOUT.md` | 維持；後續 Temp 依 §7 例行／清單規則 |

## Historical FAIL（不覆寫）

| ID | Item | Status | Evidence |
|---|---|---|---|
| T01-IMPORT-BROKEN | demo 刪除後 `__init__` 仍引用 → import FAIL | FAIL→已重驗 PASS | `EV-T01-IMPORT-FAIL-before.txt`；`EV-T01-IMPORT-PASS-after.txt` |
| T01-FORMAT-1 | 首次 `ruff format --check` 因 bootstrap test 格式 FAIL | FAIL→已重驗 PASS | `EV-T01-RUFF-FORMAT.txt`；`EV-T01-RUFF-FORMAT-RECHECK.txt` |
| CR-01 | 必要測試 `assert prototype.is_file()` 依賴 gitignored 私有原型 → 無檔環境 FAIL | FAIL→修復後複審 **RESOLVED**（Owner 登記；歷史 FAIL 保留） | `EV-CR01-BEFORE-ISO-PYTEST.txt`；`INDEPENDENT_CR.md` Resolution |
| UAT-T03-F1 | Yahoo 對 2330／3105 產出官方休市日 `2026-10-23` 幽靈 K 棒 | **FAIL**（歷史永久保留）→ Findings Resolution **RESOLVED**（Owner 2026-11-30；VP-026＝PASS；不覆寫本列 FAIL 原文） | `20261129_t03_real_uat`；`20261129_t03_d08_rereview_uat` |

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
