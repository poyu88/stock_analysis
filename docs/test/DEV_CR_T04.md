# Development CR — T04 Local Extrema

| 欄位 | 值 |
|---|---|
| Task | T04／FR-03／V03／M03b |
| Reviewer | Implementing Agent（**非** Independent CR） |
| Date | 2026-11-30 |
| Branch | `feature/t04-local-extrema` |
| Base | `971d6593983d7d262585265a17fe97b61e4b6ebb` |
| Commit | 見本檔 Owner Review Remediation 段（修復後本機 Commit） |
| Verdict | **PASS WITH NOTES**（CR 三態） |

## Scope reviewed

- `src/app/analytics/extrema.py`、`__init__.py`
- `tests/test_local_extrema.py`
- SPEC §5.1、D02-T04、T04／T03 任務文件、VP-004、TDD_STATUS

## Checks

| 項 | 結果 |
|---|---|
| 符合 D02-T04-1～8 | PASS |
| D08 `require_analysis_ready_snapshot` | PASS |
| algorithm_version 與實作一致（OR-T04-N3） | PASS（修復後） |
| 無新增第三方依賴 | PASS |
| 未實作 ZigZag／圖表／編輯／匯出 | PASS |
| 獨立 Golden Case（非 SUT 反推） | PASS |
| Ruff／format／mypy／pytest≥80% | PASS（本機；見 TDD_STATUS） |
| 真實行情 UAT | PENDING（未授權） |
| Independent CR／CI | N/A（尚未） |

## Findings（初始 Development CR）

| ID | Severity | Status | Note |
|---|---|---|---|
| DEV-T04-N1 | Info | OPEN／非阻擋 | V03 真實固定行情 UAT 尚未執行；不得以本機單元代替 |
| DEV-T04-N2 | Info | OPEN／非阻擋 | `normalize.py` 單檔 branch cover 約 78%（既有）；全庫仍 ≥80% |
| DEV-T04-N3 | Info | OPEN／非阻擋 | ZigZag 相關 D02 仍未核准；不得從 T04 推論 T05 行為 |

## Owner Review Remediation（2026-11-30）

| ID | Severity | Status | Note |
|---|---|---|---|
| OR-T04-N1 | Info | OPEN／PENDING | 真實 UAT、遠端 CI、Independent CR 未完成；V03／VP-004 維持 PENDING；T04 不標 CLOSED |
| OR-T04-N2 | Info | **RESOLVED** | `local_extrema_pivot_id` 非 SPEC 公開服務介面；呼叫端使用 Pivot.pivot_id；**不**納入 `app.analytics.__all__` |
| OR-T04-N3 | Medium | **RESOLVED** | 修復前可接受任意 `config.algorithm_version` 卻仍跑 v1；現改為必須等於 `ALGORITHM_VERSION`，否則 `INVALID_VALUE` |

### OR-T04-N3 設計理由

- SPEC／Pivot 要求輸出攜帶 `algorithm_version`；D02-T04-7 要求 ID 含該版本且可重現。
- `AnalysisConfig.algorithm_version` 契約僅「非空字串」，未定義跨演算法版本目錄 → **不**擴成通用版本框架。
- 最小修復：本入口拒絕不相符版本，確保 series_id／pivot_id／Pivot.algorithm_version 與實際演算法一致。

## Blocking findings

無（OR-T04-N3 已修復）。

## Next

Owner 授權 Push／PR → CI → Final Independent CR → 授權固定行情 UAT → Merge 授權。
