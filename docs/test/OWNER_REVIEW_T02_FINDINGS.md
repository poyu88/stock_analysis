# Owner Review Findings｜T02 Data Contracts

Verdict（Owner 初審）：**PASS WITH NOTES**（Findings OR-T02-N1～N4）
Owner Re-Review：**PASS**（2026-11-29）
Resolution Source：**Owner Re-Review PASS**
Findings 裁決：**OR-T02-N1～N4 = RESOLVED**（Owner 裁決；**≠** Independent CR）

實作回覆歷史：**READY_FOR_REREVIEW** → Owner 複審後 **RESOLVED**。

Independent CR：**尚未執行**（VP-020 CR 子項仍 PENDING）。

---

## OR-T02-N1 — JSON 必要欄位錯誤契約

| 欄位 | 內容 |
|---|---|
| Finding ID | OR-T02-N1 |
| 原始問題 | `contracts.py` 缺必要欄位時可能 `KeyError`，非 `DomainError` |
| 實際位置 | `src/app/domain/contracts.py`（各 `_*_from_json` 曾用 `data["field"]`） |
| 規格依據 | SPEC 失敗回傳結構化錯誤；T02 驗收非法輸入拒絕 |
| 修復內容 | 新增 `_require_field`／`_require_list_field`；缺欄／必要欄 null → `INVALID_STRUCTURE`；不 broad-except |
| 負向測試 | `test_or_n1_*` |
| 回歸 | DEV 61 passed；ISO 60 passed + 1 skipped |
| 證據 | `EV-OR-T02-RED-BEFORE.txt`；`EV-OR-T02-PYTEST.txt` |
| 剩餘限制 | 未知欄位允許／拒絕政策未定義 → 不新增全面政策 |
| 實作回覆歷史 | READY_FOR_REREVIEW |
| Owner 裁決 | **RESOLVED**（Owner Re-Review PASS） |

## OR-T02-N2 — Strict Boolean Deserialization

| 欄位 | 內容 |
|---|---|
| Finding ID | OR-T02-N2 |
| 原始問題 | `bool(...)` 寬鬆轉換 `auto_adjust`／`owner_approved` |
| 實際位置 | `_query_from_json`／`_cost_policy_from_json` |
| 規格依據 | Owner 裁示：僅 JSON true／false；與建構子 bool 契約一致 |
| 修復內容 | `_require_bool`／`_optional_bool_with_default`；拒絕字串／數字／null |
| 負向測試 | `test_or_n2_*` |
| 回歸 | 同上 |
| 證據 | 同上 |
| 剩餘限制 | `owner_approved=True` 仍只是資料旗標，≠ D01 核准 |
| 實作回覆歷史 | READY_FOR_REREVIEW |
| Owner 裁決 | **RESOLVED**（Owner Re-Review PASS） |

## OR-T02-N3 — 文件現況一致性

| 欄位 | 內容 |
|---|---|
| Finding ID | OR-T02-N3 |
| 原始問題 | `DECISIONS_AND_HANDOFF.md` 仍寫「T02–T17 仍 NOT_STARTED」 |
| 實際位置 | `docs/spec/DECISIONS_AND_HANDOFF.md` §2 |
| 修復內容 | 追加現況：T01 CLOSED；T02 本機＋Remediation；T03–T17 NOT_STARTED；歷史區塊保留 |
| 實作回覆歷史 | READY_FOR_REREVIEW |
| Owner 裁決 | **RESOLVED**（Owner Re-Review PASS） |

## OR-T02-N4 — 有效負向測試

| 欄位 | 內容 |
|---|---|
| Finding ID | OR-T02-N4 |
| 原始問題 | 缺部分具 SPEC 依據之負向案例 |
| 規格依據 | SPEC AnalysisConfig「window 或 threshold」；LOCAL_EXTREMA／ZIGZAG 參數分離 |
| 修復內容 | 增補 LOCAL_EXTREMA+threshold／ZIGZAG+window 拒絕；JSON 非法 Enum → `INVALID_ENUM`（`_require_enum`） |
| 負向測試 | `test_or_n4_*` |
| 剩餘限制 | 未另創無依據業務規則；wave % 單位仍 VP-017 |
| 實作回覆歷史 | READY_FOR_REREVIEW |
| Owner 裁決 | **RESOLVED**（Owner Re-Review PASS） |

---

## Owner Re-Review 備註（移交 Independent CR）

`_parse_decimal` 仍使用 `except Exception` 包裝 Decimal 轉換。

### Independent CR 後續（2026-11-29）

- Independent CR Verdict：**PASS WITH NOTES**；Owner Acceptance。
- 該備註落為 **CR-T02-N1**（OPEN／非阻擋）；見 `INDEPENDENT_CR.md`／`ENGINEERING_BACKLOG.md` ENG-T02-N1。
- **CR-T02-N2**：多根 `bar_idx` 連續性 → VP-022／T03 Preflight。
- 本輪 Merge Closeout **不**修改正式程式。
