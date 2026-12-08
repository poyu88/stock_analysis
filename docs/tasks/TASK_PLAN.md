# TASK_PLAN｜任務拆解與執行順序

任務狀態為滾動更新：T01–T05 **CLOSED**；**T06-A CLOSED**（V05a／VP-005a PASS）；T06 母項仍 **IN_PROGRESS**（A／B／C 子項 CLOSED；完整母 V05 待 T13-A V07-UI／同 revision）；**T06-B CLOSED**（V05b／VP-005b PASS；PR #7 MERGED）；**T06-C CLOSED**（V05c／VP-005c PASS；PR #9 MERGED；Merge `ed8b414…`）；**T07 CLOSED**（V06／VP-005d PASS；PR #10 MERGED；Merge `8de6fcb…`）；**T08 CLOSED**（PR #11 MERGED；Merge `fcf198b…`；圖表工廠 UAT PASS；≠ 完整 V02／VP-003）；**T09 CLOSED**（PR #12 MERGED；Merge `bc33502…`；工廠 UAT PASS；≠ 完整 V07／母 VP-005 PASS）；**T13-A**＝A-1 **CLOSED**；A-2 **CLOSED**（V06p／VP-005e PASS＠`07eb43b…`；FA ACCEPT WITH NOTES）；A-3 Formal UAT **PASS WITH NOTES**／**AWAITING OWNER FA**（ENG 6／6＋OL 4／4；≠ 已 FA／Merge）；≠ 母 T13-A／T06／VP PASS；T10～T12／T13-B／T14～T17 維持 NOT_STARTED（另授）。T01–T13 為核心交付所需工作；T14–T16 為原型功能延續。T17 為整合與驗收。每項任務只修改其授權範圍，前置任務未滿足則先報告，不自行擴張。

| ID | 工作 | 直接依賴 | 需求 | 優先 |
|---|---|---|---|---|
| T01 | 專案骨架與原型隔離 | — | NFR-01/05 | P0 |
| T02 | 共用資料契約（PR #1 MERGED；T02 CLOSED） | T01 | NFR-02/03 | P0 |
| T03 | 股價 provider 與驗證（PR #2 MERGED；T03 CLOSED） | T02 | FR-01 | P0 |
| T04 | 固定窗高低點（PR #3 MERGED；T04 CLOSED） | T02 | FR-03 | P0 |
| T05 | ZigZag 引擎（PR #5 MERGED；T05 CLOSED） | T02 | FR-04 | P0 |
| T06 | 點位新增、刪除與補點（母項 IN_PROGRESS；A／B／C 子項 PASS；V06 PASS；完整 V05 待 V07／CSV） | T04,T05 | FR-05 | P0 |
| T06-A | Core Pivot Editing（PR #6 MERGED；T06-A CLOSED；V05a PASS） | T04,T05 | FR-05 子集 | P0 |
| T06-B | Smart Pivot Reconciliation（PR #7 MERGED；T06-B CLOSED；V05b PASS） | T06-A | FR-05 子集 | P0 |
| T06-C | Exceptional Volatility & Same-Bar（PR #9 MERGED；T06-C CLOSED；V05c PASS） | T06-B | FR-05 子集 | P0 |
| T07 | Session 與 undo（PR #10 MERGED；T07 CLOSED；V06／VP-005d PASS；Merge `8de6fcb…`） | T03,T06 | FR-06 | P0 |
| T08 | K 線與點位圖（CLOSED＠PR #11；Merge `fcf198b…`；SPEC §8.1） | T02 | FR-02/03/04 | P0 |
| T09 | 點位 CSV（**CLOSED**＠PR #12；工廠子集 PASS；完整 V07＠T13-A） | T02 | FR-07 | P0 |
| T10 | 交易匯入與期初持倉 | T02 | FR-08 | P0 |
| T11 | 未實現損益計算 | T10 | FR-09 | P0 |
| T12 | 未實現損益圖 | T02 | FR-09 | P0 |
| T13 | Dash UI 核心整合（母項；分 T13-A／T13-B） | T13-A,T13-B | FR-01–09 | P0 |
| T13-A | 正式極點編輯 GUI（A-1 **CLOSED**；A-2 **CLOSED**；A-3 Formal UAT **PASS WITH NOTES**／**AWAITING FA**；含 D05-T13A／§9.2） | T07,T08,T09 | FR-01–07 子集＋Session Persistence | P0 |
| T13-B | 交易與損益整合（同一 create_app 擴充） | T13-A,T11,T12 | FR-08/09 | P0 |
| T14 | 波段統計、CSV 及散佈圖 | T05,T06 | FR-10/11 | P1 |
| T15 | 均線、HV、訊號及指數比較 | T03,T08 | FR-12 | P1 |
| T16 | 混合 ZigZag | T05,T06,T07 | FR-13 | P1 |
| T17 | 整合回歸、UAT 與交接 | T13-B；若納入 P1 則 T14–T16 | 全部 | P0/P1 |

## 交付階段（非品質聚合）

- G0：T01/T02，專案與契約可檢查、來源保存、授權確認。
- G1：T03/T04/T05/T08，行情與自動點位可獨立繪圖。固定窗、ZigZag 不可互相取代。
- G2：T06/T07/T09，手動增刪、undo、點位匯出可追溯。
- G2.5：T13-A（A-1 **CLOSED**；A-2 **CLOSED**；A-3 Formal UAT **PASS WITH NOTES**／**AWAITING FA**），正式極點編輯 GUI＋**本機 Session Persistence**（§9.2／OD-A2）；**不含**交易損益；可先於 G3 驗收。子階段：A-1 Core → A-2 Persistence → A-3 正式 V07-UI／母條件。
- G3：T10/T11/T12，交易資料與損益。D01/D04 未解除時僅可驗證毛額公式與拒絕路徑；正式損益驗收保持 PENDING。
- G4：T13-B／T17，交易／PnL 與五項需求端到端整合；P1 可獨立排程並標示未交付。P0 與 P1 報告分開，不能用核心通過宣稱全原型已保留。T13-A PASS ≠ 完整 T13／T17 PASS。

## 依賴與並行

T02 後 T03/T04/T05/T08/T09/T10/T12 可並行；T06 必須等自動點位契約；T07 等行情與編輯；T11 等交易驗證。**T13-A** 等 T07＋T08＋T09，**不等** T10–T12。**T13-B** 等 T13-A＋T11＋T12。M08/M09 不依賴實際網路或演算法實作即可獨立開發，最終整合須驗證相同 revision。單一 `create_app()`／Application 架構維持；禁止第二套 UI 或第二編輯引擎。任務內容見 `tasks/`。每項完成應更新證據、狀態、未決事項與下一步，不自行宣稱 PASS。

## 工程流程
每一任務依母版 Workflow/TDD；前置任務不自動授權。T17 不是 Overall gate；逐項記錄工具與驗收結果，CR、UAT、CI 分開。T14–T16 為 P1、Owner 授權後才做。
