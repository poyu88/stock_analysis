# OWNER_REVIEW_T03_FINDINGS

狀態：CLOSED（Owner Re-Review completed）  
範圍：`feature/t03-market-provider`（未 Commit）

| Finding ID | Severity | File / Scope | Actual Evidence | Required Fix | Verification Method | Implementation Status | Re-Review Status |
|---|---|---|---|---|---|---|---|
| OR-T03-N1 | High | `src/app/market/yahoo.py`, `src/app/market/provider.py`, `tests/test_market_provider.py` | 修復前：`EV-OR-T03-RED-BEFORE-N1-N3.txt`（curl timeout 被分類為 `PROVIDER_UNAVAILABLE`） | 將第三方 timeout/network 例外集中於 Yahoo Adapter 映射；保留 `DomainError` cause 與 retryable 契約；Provider 不重複轉換 | 單元測試（adapter+provider 路徑）＋全量品質回歸 | RESOLVED | ACCEPTED_BY_OWNER |
| OR-T03-N2 | Medium | `src/app/market/normalize.py`, `tests/test_market_provider.py` | 修復前：`EV-OR-T03-RED-BEFORE-N1-N3.txt`（volume=123.9 未拒絕） | 實作 Volume 嚴格契約：合法 null／非負整數；拒絕小數、負值、bool、Infinity；禁止截斷 | 單元測試（normalize 正式路徑）＋全量品質回歸 | RESOLVED | ACCEPTED_BY_OWNER |
| OR-T03-N3 | Medium | `tests/test_market_provider.py` | 舊測試使用 SUT payload helper，oracle 非獨立 | 保留一致性測試並更名；新增獨立 Golden Case（手工 canonical JSON + SHA-256）與語意變更測試 | 獨立 golden 測試＋全量品質回歸 | RESOLVED | ACCEPTED_BY_OWNER |
| OR-T03-N4 | Verification Evidence | `docs/test/TDD_STATUS.md`、evidence | 修復前 RED 已存在但需正確分類 | 保留 import failure 歷史；新增 N1-N3 真實 RED/GREEN/REGRESSION 記錄，不虛構 RED | TDD_STATUS 與 evidence 檢查 | RESOLVED | ACCEPTED_BY_OWNER |
| OR-T03-N5 | High | `src/app/market/provider.py`, `src/app/market/yahoo.py`, `tests/test_market_provider.py` | Provider 邊界可能外洩 Adapter 原生例外；Callable/Object 路徑契約不一致風險 | Provider 補上 Adapter 呼叫邊界錯誤契約（Domain passthrough、Timeout/Connection 分類、未知例外 `ADAPTER_ERROR`；不捕捉 BaseException） | 公開 `fetch_snapshot` 路徑參數化回歸＋全量品質回歸 | RESOLVED | ACCEPTED_BY_OWNER |
| OR-T03-N6 | Medium | `tests/test_market_provider.py` | 缺少 Provider 邊界 object/callable 對稱回歸測試 | 新增 object/callable 對稱測試（code/retryable/cause、Domain 原物件、SystemExit/KeyboardInterrupt）與 N1 相關回歸 | pytest（RED→GREEN）＋全量品質回歸 | RESOLVED | ACCEPTED_BY_OWNER |

## Owner Re-Review 結論

- Verdict：**PASS WITH NOTES**
- Remaining Notes：
  - VP-018 真實 Provider 行為尚未完成驗收。
  - 真實 Yahoo `3y` 查詢支援尚未以真實資料確認。
  - 正式 Yahoo Adapter 尚無可靠「正常空行情」確認能力。
  - 真實行情獨立來源對帳尚未執行。
- 本檔為 Owner Re-Review；**非** Independent CR Verdict。
