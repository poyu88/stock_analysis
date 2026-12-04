# T06-C｜Exceptional Volatility & Same-Bar

- 狀態：**IMPLEMENTATION_LOCAL**（`D03-T06-C Frozen`；Feature Branch 本機實作完成；≠ CLOSED／≠ V05c PASS）
- 對應需求：FR-05 子集／V05c
- 前置依賴：T06-B（CLOSED）
- 母任務：T06｜手動增刪及智慧補點（仍 IN_PROGRESS；完整母 V05 待本項落地＋整合）
- 驗收矩陣：V05c／VP-005c **PENDING**（契約已 Frozen；≠ 母 V05／VP-005；≠ 產品 PASS）
- 契約：SPEC §6.3（完整 Frozen）
- Base master（Freeze 前 tip）：`72b5a5b5f621676e870b4183903b59af0e882532`

## 契約摘要（不得削弱）

1. EV＝人工**新建**同棒雙型資格閘門；非偵測；非全域 validate。
2. C01–C04／C08：`(H−L)/prev_close`；絕對 OR 相對；`N=20`，`k=2`，`abs_thr=0.08`；SPEC 常數；`≥`；不足 20 筆或中位 0 → 停用相對；無 prev_close → 不具資格；視窗排除目標日及未來。
3. R2：恢復原始 AUTO 免 EV（對手法可 MANUAL）。
4. C05：**禁止**同棒 AUTO_FILL（含人工操作觸發之自動補點）；無中間棒 → CONFLICT；中間棒 Fill＝T06-B。
5. C06：結構序；無前點人工雙型拒絕；原生雙型尊重原序。
6. Explicit Same-Bar Pair ADD：明確確認之同棒 H＋L 原子新增；禁自動觸發。
7. C07：Authorized Evolution；保留非例外回歸。Reason Code 優先沿用；LE→ZZ＝人工 ADD 契約。

## 輸入／輸出（實作授權後）

- 輸入：analysis-ready `MarketSnapshot`、`Session`、`EditCommand`（含 Pair ADD 最小 schema）。
- 輸出：`EditResult`＋成功時不可變候選 `Session`（`revision+1`；history＝T07）。

## 實作邊界（另授）

- `src/app/editing/`＋必要 domain 欄位；不改 T04／T05；不新建雙型生命週期管理器。
- **禁止**：同棒 AUTO_FILL；自動 Pair；跨棒／任意批量 ADD；MOVE／REPLACE／T06-D。

## 驗收條件

見 [VALIDATION_PLAN](../test/VALIDATION_PLAN.md) V05c 與 VP-005c。Frozen ≠ V05c PASS。

## 本機實作摘要

- Branch：`feature/t06c-exceptional-volatility`
- 新增：`src/app/editing/ev.py`；`EditOperation.PAIR_ADD`；結構序／validate／ADD 異型 EV／R2
- 測試：`tests/test_pivot_t06c.py`；n3 非 EV 回歸調整
- REGRESSION：245 passed；cover 86.05%

## 下一授權步驟

Owner Review →（另授）Push／PR／Independent CR／UAT／Merge。
