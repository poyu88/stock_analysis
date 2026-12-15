# 08｜待決策、開發界線與交接

## 1. 決策登錄（除註明已核准者外，仍為草案）

| ID | 擬議方案 | 影響與解除條件 |
|---|---|---|
| D01 | 原型移動平均成本毛額模式；不含手續費、稅及股利；未指定 FIFO | 使用者核准成本法、費稅、精度及會計口徑；正式 PnL UAT PENDING |
| D02 | **局部極值子集已核准（2026-11-30，D02-T04-1～8）**（同上）。**ZigZag 子集已核准（2026-11-30，D02-T05-1～9）**：Decimal 門檻比較；NEUTRAL／UP／DOWN；分離 high_idx／low_idx；嚴格同價不移動；已定方向 S1 極值優先；中立態雙向／起始極值歧義暫緩；CONFIRMED 確認日＝成立棒日期；末端 PROVISIONAL；P0 不擴 Pivot ambiguity 欄；`detect_zigzag(snapshot, config)`／`zigzag-v1`；空／未建方向→空 PivotSet。細節見 SPEC §5.2 | T04／T05 各依核准子集；不以原型為唯一 Oracle |
| D03 | 人工點優先、tombstone、防止重算丟失，衝突拒絕、undo 整個狀態。**分項 D03-T06-A 已核准並落地（CLOSED／PR #6）**：見 SPEC §6.1。**分項 D03-T06-B 已核准並落地（CLOSED／PR #7）**：見 SPEC §6.2。**分項 D03-T06-C 已核准並落地（CLOSED／PR #9；Merge `ed8b414…`；V05c／VP-005c PASS）**：見 SPEC §6.3。**分項 D03-T07 已核准並落地（CLOSED／PR #10；Merge `8de6fcb…`；V06／VP-005d PASS）**：見 SPEC §6.4。**點位 CSV D08-T09 已落地（CLOSED／PR #12；Merge `bc33502…`；工廠 UAT PASS；SPEC §8.2）**。**母 V05／VP-005 PASS＠G2.5（2026-12-08）**；V07-UI **PASS**＠T13-A-3；母 T06 **CLOSED** | VP-011／完整 V02／VP-003／部署效能仍 PENDING；工廠 PASS ≠ 業務 UAT PASS |
| D04 | 交易 CSV 統一契約；完整歷史或明示期初；無正式對帳資料 | 提供真實交易/期初、同日順序、公司行動及可信對帳資料；不得自行假設零期初 |
| D05 | 單使用者本機 Dash；session 保存、30 步 undo；不建 DB。**與 T07 相交子集已納入 D03-T07／SPEC §6.4**：本機記憶體 Undo≤30、無 DB、無 Redo。**D05-T13A＝Frozen（2026-12-05 Final）**：跨工作階段 Persistence 納入 T13-A-2；單 Checkpoint；P1–P4 見 SPEC §9.2.3。**OD-A2-01～06＝Frozen（2026-12-07）**見 SPEC §9.2.4。**T13-A-2 CLOSED（2026-12-08）**：Accepted Candidate `07eb43b…`；V06p／VP-005e **PASS**；Merge `d7577b2…`。**T13-A-3 CLOSED（2026-12-08）**：Accepted Candidate `5412438…`；V07-UI **PASS**；PR #15。**G2.5 Parent Closeout（2026-12-08）**：母 T13-A **CLOSED WITH NOTES**；母 T06 **CLOSED**；母 V05／VP-005 **PASS**＠Base `ebae966…`；VP-011 **PENDING**。**不**延至 T13-B；不重開 T07；不以 CSV 充 Session 備份 | 部署、效能門檻、多端同步、VP-011／VP-003 等其餘項仍待確認；T10／T13-B 另授 |
| D06 | P1 原型功能保留追蹤，可在核心驗收後逐步交付 | 確認 P1 是否為首版發布必要項；不得以 P0 PASS 代替 P1 驗收 |
| D07 | **已核准（2026-11-29）**：P0 僅 yfinance；市場 `.TW/.TWO/^TWII`；`period=6mo/1y/2y/3y`；`interval=1d`；`auto_adjust=False`；`adjustment_mode=raw`；`exchange_tz=Asia/Taipei`；`start/end` 暫不納入正式查詢介面 | 真實 Provider 行為與真實行情 UAT 仍需另行授權與證據 |
| D08 | **已核准（2026-11-29）**：有效交易 K 棒序列原則；分析不以日曆日連續計算；經可信來源確認之非交易日不得形成有效 Bars；`bar_idx` 僅對有效 Bars 編號；排除須可追溯；analysis 入口強制可信 Calendar；Owner Acceptance PASS WITH NOTES（Notes A–D 見 SPEC §13） | F1 Findings Resolution **RESOLVED**（Owner 2026-11-30；Historical FAIL 保留）；VP-028 長期日曆維運 PENDING；Volume 對帳 VP-027 PENDING |

## 2. 初始交接

- 設計文件已生成；T01 已於本機獨立 repo 導入骨架（見下「T01 交接」歷史）。
- **任務進度現況（2026-11-29；追加，不覆寫歷史交接區塊）**：
  - **T01**：CLOSED（master／`origin/master` @ `5a34bd0…`）。
  - **T02**：本機資料契約已實作；Owner Review Remediation（OR-T02-N1～N4）進行中／待複審；**NOT_COMMITTED**（未 Push／PR）。
  - **T03～T17**：NOT_STARTED。
- **任務進度追加（2026-11-30；合併前）**：
  - **T01／T02**：CLOSED（維持）。
  - **T03**：READY_FOR_MERGE；Reviewed／UAT Head `c6b7c93…`；原 CR Head `8ec1a66…`；F1 阻擋已解除；**尚未 MERGED／CLOSED**。
  - **T04～T17**：NOT_STARTED（本輪不開始）。
- **任務進度追加（2026-11-30；T03 Closeout＋T04 實作）**：
  - **T01／T02**：CLOSED（維持）。
  - **T03**：**CLOSED**（PR #2 MERGED；Merge SHA `971d6593983d7d262585265a17fe97b61e4b6ebb`；master CI Run `46284097177` SUCCESS；F1／VP-026 RESOLVED／PASS；歷史 FAIL 保留）。
  - **T04**：實作中於 `feature/t04-local-extrema`；D02-T04 子集已核准；**NOT_COMMITTED**（本輪未授權 Commit／Push／PR）。
  - **T05～T17**：NOT_STARTED。
- **任務進度追加（2026-11-30；T04 Closeout）**：
  - **T01～T03**：CLOSED（維持）。
  - **T04**：**CLOSED**（PR #3 MERGED；Reviewed `b0e6e04…`；Merge `b9ff152…`；master CI `46341750088` SUCCESS；V03／VP-004a PASS；Independent CR PASS WITH NOTES；固定行情 UAT PASS）。
  - **T05～T17**：NOT_STARTED。
- 產品驗收：V03 PASS；完整 V01／Volume／長期日曆／VP-011／V04 仍 PENDING。
- 來源檢查：2545 行、SHA-256，見 [SOURCE_AUDIT](../audit/SOURCE_AUDIT.md)。
- D07／D08 已核准並落地於 T03；**D02 局部極值（T04）與 ZigZag（T05，D02-T05-1～9）子集已核准**；D03 分項 A／B／C 已落地、T07 已 Frozen（實作待授）；D01、D04、D05（其餘）、D06 仍未全部核准。
- **任務進度追加（2026-11-30；T05 實作中）**：
  - **T01～T04**：CLOSED（維持）。
  - **T05**：實作中於 `feature/t05-zigzag-engine`；D02-T05 已凍結於 SPEC §5.2；**NOT_COMMITTED**（歷史；後續交接覆寫現況）。
  - **T06～T17**：NOT_STARTED。
  - V04／VP-004b：維持 **PENDING**（待 Independent CR＋固定行情 UAT）。
- **任務進度追加（2026-11-30；T05 Commit／Push／PR 準備）**：
  - **T01～T04**：CLOSED（維持）。
  - **T05**：Implementation `928633d…` 已本機 Commit；Closeout／OR-T05-N6～N8 進行中；授權 Push／PR／CI；**未** Merge／Independent CR／UAT（歷史）。
  - **T06～T17**：NOT_STARTED。
  - V04／VP-004b：維持 **PENDING**（歷史）。
- **任務進度追加（2026-11-30；T05 Final Closeout）**：
  - **T01～T04**：CLOSED（維持）。
  - **T05**：**CLOSED**（PR #5 MERGED；Reviewed `c767b4a…`；Merge `6ef5c64…`；master CI `46369854854` SUCCESS；V04／VP-004b／VP-004 PASS；Independent CR PASS WITH NOTES；固定行情 UAT PASS）。
  - **T06～T17**：NOT_STARTED。
  - 產品驗收：V03／V04 PASS；完整 V01／Volume／長期日曆／VP-011 仍 PENDING。
- **任務進度追加（2026-12-01；T06-A 開工／D03-T06-A 凍結）**：
  - **T01～T05**：CLOSED（維持；不重開）。
  - **T06**：母項 IN_PROGRESS；拆分 T06-A／B／C；不立 T06-D。
  - **T06-A**：IN_PROGRESS @ `feature/t06a-core-editing`；Base `b283566…`；D03-T06-A 已凍結；**NOT_COMMITTED**（歷史）。
  - **T06-B／C／T07～T17**：NOT_STARTED（另授）。
  - V05a／VP-005a：PENDING；母 V05／VP-005：PENDING。
- **任務進度追加（2026-12-01；T06-A Owner Review＋Remediation）**：
  - **T06-A**：**READY_FOR_COMMIT**（Owner Review PASS WITH NOTES；OR-N1～N5 處理中／後；不標 CLOSED／READY_FOR_MERGE）（歷史）。
  - V05a／VP-005a／母 V05／VP-005：維持 **PENDING**。
  - Independent CR／固定行情 UAT：未授權。
- **任務進度追加（2026-12-01；T06-A Candidate Commit）**：
  - **T06-A**：**CANDIDATE_PUBLISHED**；Implementation `24a6b6f5b1687d0e8482101ffa023fad50d460d3`；Candidate＝分支 tip（含文件同步）；待 Push／PR／CI。
  - V05a／VP-005a／母 V05／VP-005：維持 **PENDING**。
- **任務進度追加（2026-12-01；T06-A Final Closeout）**：
  - **T01～T05**：CLOSED（維持；不重開）。
  - **T06-A**：**CLOSED**（PR #6 MERGED；Reviewed／Candidate `d9c5cba…`；Merge `7ebb606…`；Reviewed CI `46549917328`；master CI `46555319538` SUCCESS）。
  - **T06**：母項仍 **IN_PROGRESS**；T06-B **IN_PROGRESS**（`feature/t06b-smart-reconciliation`；D03-T06-B 已 Freeze；**NOT_COMMITTED**）；T06-C **NOT_STARTED**；不立 T06-D。
  - **T07～T17**：NOT_STARTED。
  - V05a／VP-005a：**PASS**；V05b／VP-005b：**PENDING**；母 V05／VP-005：**PENDING**。
  - D03-T06-A：已核准並落地；D03-T06-B：已 Freeze（本機分支；≠ master 已發布）；D03 整體 ≠ 完成。
  - Independent CR：PASS WITH NOTES；固定行情 UAT：PASS；CR-T06A-N1～N4 OPEN／非阻擋。
  - 產品驗收：V03／V04／V05a PASS；完整 V01／Volume／長期日曆／母 V05／VP-011 仍 PENDING。
- **任務進度追加（2026-12-01；T06-B Candidate Freeze／PR／CI）**：
  - **T06-B**：**CANDIDATE_PUBLISHED**（Owner 授權 Commit／Push／PR／CI；**不** Merge／Closeout／Ind.CR／正式 UAT）。
  - Development CR：**PASS WITH NOTES**；OR-T06B-N1～N3／DEV-T06B-N2 **RESOLVED**；DEV-T06B-N1／N3／RED Evidence OPEN／非阻擋。
  - V05b／VP-005b／母 V05／VP-005：維持 **PENDING**。
  - Disposable GUI MVP：僅 `_temp`；不入 Candidate／PR。
- **任務進度追加（2026-12-02；T06-B Owner Final Acceptance）**：
  - **T06-B**：**FINAL_ACCEPTED**（Accepted Product Candidate `11831aa…`；V05b／VP-005b **PASS**；待 Merge／master CI／Closeout 後標 CLOSED）。
  - Independent CR：**PASS WITH NOTES**（ICR-T06B-N1～N5 OPEN／非阻擋；Owner 接受）。
  - Formal UAT：**PASS** 13／13；Feature CI `46815603226` SUCCESS。
  - 母 V05／VP-005：維持 **PENDING**；T06-C／T07+ 不啟動；ENG-GOV 另授。
- **任務進度追加（2026-12-02；T06-B Merge／Closeout）**：
  - **T06-B**：**CLOSED**；PR #7 MERGED；Merge `4cfe7af…`；master CI `46818941305` SUCCESS。
  - V05b／VP-005b：**PASS**；母 V05／VP-005：**PENDING**。
  - ICR-T06B-N1～N5：OPEN／非阻擋（不標 RESOLVED）。
  - Temp §7 清理：Closeout 後執行；T06-C／ENG-GOV 不啟動。
- **任務進度追加（2026-12-04；T06-C Owner Final Acceptance）**：
  - **T06-C**：**FINAL_ACCEPTED**（Accepted Product Candidate `e4255b1…`；V05c／VP-005c **PASS**；本輪授權 Merge；Closeout 另授）。
  - Independent CR：**PASS WITH NOTES**（N2 CLEARED；N1／N3／N4／N5 OPEN／非阻擋；Owner 接受）。
  - Formal UAT：**PASS**（16／0／1）；Candidate CI `47300366387` SUCCESS。
  - R2 裁示確認：恢復原始 AUTO 鍵免 EV（另一極可 MANUAL）；不要求原生雙極。
  - 固定行情限制接受：R2 固定 SKIP；絕對 EV＝SYNTHETIC。
  - 母 V05／VP-005：維持 **PENDING**；T07+ 不啟動；本輪不做 Closeout／集中清理。
- **任務進度追加（2026-12-04；T06-C Merge／Closeout）**：
  - **T06-C**：**CLOSED**；PR #9 MERGED；Merge `ed8b414…`；master CI `47310230308` SUCCESS。
  - V05c／VP-005c：**PASS**；母 V05／VP-005：**PENDING**。
  - ICR-T06C-N1／N3／N4／N5：OPEN／非阻擋（N2 CLEARED）。
  - Temp §7 清理：Closeout 後執行；不自行啟動 T07+。
- **任務進度追加（2026-12-04；D03-T07 Contract Freeze）**：
  - **T07**：**CONTRACT_FROZEN**（SPEC §6.4；Branch `feature/t07-session-undo`；Base `27e2e2d…`）。
  - Owner 裁示：RECONFIGURE＝清人工態重算；RESET＝同行情同參純 AUTO 且可 Undo、不清空 stack；整包快照 Undo；revision 單調；≤30；新 Session 不繼承。
  - VP-005d：**PENDING**（Frozen ≠ PASS）；V06／母 V05／VP-005：**PENDING**。
  - 本輪：**僅**文件 Freeze＋docs-only Commit；**不**實作／TDD／Push／PR（歷史）。
- **任務進度追加（2026-12-04；T07 Implementation／TDD）**：
  - **T07**：**IMPLEMENTATION_LOCAL**（workspace commit／undo／reset／reconfigure；`session_id`；合成 V06 13 案；REGRESSION 265 passed）。
  - V06／VP-005d／母 V05／VP-005：**PENDING**；不宣告 PASS。
  - 本輪：Feature Commit；**不** Push／PR／Merge／UAT／Closeout。
- **任務進度追加（2026-12-04；T07 Formal Fixed-Market UAT）**：
  - Candidate／CI Head：`3a9a875…`；CI `47326986778` SUCCESS；ICR PASS WITH NOTES（N1–N3 CLEARED；N4–N6 非阻擋）。
  - Formal UAT：**PASS** 16／0／0（私人 `20261204_t07_formal_uat`）；FIXED_MARKET／SYNTHETIC／PRIVATE_FIXTURE／ENV 分級保留。
  - V06／VP-005d／母 V05／VP-005：其後 FA 登錄 PASS／PENDING。
  - 本輪（歷史）：不 FA／Merge／Closeout。
- **任務進度追加（2026-12-04；T07 Owner Final Acceptance）**：
  - **T07**：**FINAL_ACCEPTED**（歷史；其後 Merge／Closeout）。
  - Accepted Product Candidate `3a9a875…`；V06／VP-005d **PASS**。
  - 母 V05／VP-005：**PENDING**。
- **任務進度追加（2026-12-04；T07 Merge／Closeout）**：
  - **T07**：**CLOSED**（Merge `8de6fcb…`；PR #10；master CI `47330528536` SUCCESS）。
  - V06／VP-005d：**PASS**；母 V05／VP-005／VP-011：**PENDING**。
  - Temp：依 Backup Policy §7 方案 B 集中清理（見私人 CLEANUP_LOG）。
  - 本輪：僅結案文件；不改產品碼／Frozen／工程母版；不啟動下一產品任務。
- **任務進度追加（2026-12-04；D08-T08 Contract Freeze＋T13 分階段）**：
  - **T08**：**CONTRACT_FROZEN**（SPEC §8.1；Base `af1e29ce…`）。圖層＝ZZ AUTO／Effective／LE；樣式區分 AUTO／MANUAL／AUTO_FILL／PROVISIONAL；真實 OHLC；Click Customdata 最小欄位凍結。
  - **TASK_PLAN**：新增 **T13-A**（依賴 T07／T08／T09）與 **T13-B**（依賴 T13-A／T11／T12）；T17 完整 P0 依賴 **T13-B**；維持單一 `create_app`。
  - V02／V07／V14 責任分界已最小同步 VALIDATION_PLAN。
  - 本輪（歷史）：**僅**文件 Freeze。
- **任務進度追加（2026-12-04；T08 Implementation／TDD）**：
  - **T08**：**IMPLEMENTATION_LOCAL**＠`feature/t08-kline-visualization`；Freeze docs `d0b55f0…`；`plotly>=7.2.0` 已入 lock。
  - API：`build_kline_figure(..., *, auto_pivots=, reference_pivots=, click_context=)`；缺 context 不偽造 session／revision。
  - 本機：ruff／format／mypy exit 0；pytest **284 passed**；cov **86.83%**。
  - 其後已 Push／PR／CI／ICR／UAT／FA（見下）。
- **任務進度追加（2026-12-04；T08 Owner Final Acceptance）**：
  - **T08**：**FINAL_ACCEPTED**（歷史；其後 Merge／Closeout）；Accepted Candidate `4d161397…`；CI `47337819697` SUCCESS；ICR PASS WITH NOTES；UAT **PASS** 17／0／1。
  - N1 接受；N2／N3 其後 CLEARED；N4／N5／UAT-14→T13-A。
- **任務進度追加（2026-12-04；T08 Merge／Closeout）**：
  - **T08**：**CLOSED**（Merge `fcf198b…`；PR #11；master CI `47341211733` SUCCESS）。
  - N2／N3 **CLEARED**；N1 ACCEPTED；N4／N5／UAT-14 OPEN／PENDING＠T13-A。
  - 完整 V02／VP-003／母 V05／VP-005／VP-011：**PENDING**；未啟動 T09／T13。
  - Temp：依 Backup Policy §7 方案 B 集中清理（見私人 CLEANUP_LOG）。
- **任務進度追加（2026-12-05；D08-T09 Contract Freeze）**：
  - **T09**：**CONTRACT_FROZEN**（SPEC §8.2；Base `972fdda…`；docs `1f20604…`）。
  - 列序＝保留 committed Effective 結構序（覆蓋舊 series/date/type）；僅完整 ZZ Effective；檔名／ExportResult／精度已裁；同棒雙極兩序＝必要測試。
  - V07 工廠＠T09、瀏覽器下載同 revision＠T13-A 分責維持。
  - 歷史：僅文件 Freeze。
- **任務進度追加（2026-12-05；T09 Implementation／TDD）**：
  - **T09**：**IMPLEMENTATION_LOCAL**＠`feature/t09-pivot-export`（歷史；其後 Push／ICR／UAT／FA／Merge）。
  - API：`export_pivots_csv`／`ExportResult`；stdlib `csv`；無新依賴。
  - 本機：ruff／format／mypy exit 0；pytest **293 passed**；cov **87.08%**。
- **任務進度追加（2026-12-05；T09 Merge／Closeout）**：
  - **T09**：**CLOSED**（Merge `bc33502…`；PR #12；master Merge CI `47464890368` SUCCESS）。
  - ICR PASS WITH NOTES；UAT **PASS** 14／0／0；FA **ACCEPT**。
  - N1 **ACCEPTED**；N2 **CLEARED**（本 Closeout）；N3 **ACCEPTED**（UAT 證據；≠ auto-assert 已修復）。
  - 完整 V07／母 V05／VP-005／完整 V02／VP-003／VP-011：**PENDING**；瀏覽器下載／同 revision→**T13-A**。
  - Temp：依 Backup Policy §7 方案 B 集中清理（見私人 CLEANUP_LOG）。
  - 本輪：僅結案文件；不改產品碼／測試／Frozen。

### G2.5 Parent Closeout（2026-12-08；追加）

```text
Task ID: G2.5 / Parent T13-A＋T06＋V05／VP-005
Status: AWAITING OWNER G2.5 PARENT CLOSEOUT REVIEW（docs-only；不 Merge）
Base: ebae96616ab07833c1dff65e1ebf328c54878b59
Closeout tip CI: 48085711109 SUCCESS；Merge CI: 48084368888 SUCCESS
Disposition:
  T13-A = CLOSED WITH NOTES
  T06 = CLOSED
  V05／VP-005 = PASS
Remain PENDING: VP-011；VP-003／完整 V02；部署／效能
≠ T10／T13-B；≠ product code
```

### T13-A-1 ICR Findings Correction（2026-12-07；追加）

```text
Task ID: T13-A-1
Status: AWAITING OWNER CORRECTION REVIEW
PR: https://github.com/poyu88/stock_analysis/pull/13
ICR: PASS WITH NOTES @ 77b9dcc… (private 20261207_t13a1_independent_cr)
Fixed: N3 Modal gate+STALE identity; N4 LOCK_TOGGLE×N5 continue; N2 report sync
Accepted Notes (no code): N1/N5/N6/N7 → Formal UAT / optional later
Correction Candidate: 52618d0295aa64db44d74ad33cda373418e2946f
Correction CI: https://github.com/poyu88/stock_analysis/actions/runs/47831211495 SUCCESS
≠ Formal UAT / FA / Merge / A-1 PASS / A-2
Next: Owner Correction Review → Independent Delta Review
```

### T13-A-1 Candidate／PR／CI（2026-12-07；歷史）

```text
Task ID: T13-A-1
Status: AWAITING OWNER CI REVIEW (historical; ICR later PASS WITH NOTES @ 77b9dcc…)
Candidate SHA: 77b9dcc07f86f23810b72f0b135f6cb266e90886
PR: https://github.com/poyu88/stock_analysis/pull/13
CI: https://github.com/poyu88/stock_analysis/actions/runs/47828327459 SUCCESS
```

### T13-A-1 Implementation Completion（2026-12-07；歷史）

```text
Task ID: T13-A-1
Status: IMPLEMENTATION_LOCAL (AWAITING OWNER IMPLEMENTATION REVIEW) [historical]
Report: docs/tasks/T13A1_IMPLEMENTATION_REPORT.md
```

### T13-A-1 Checkpoint Resume（2026-12-07；歷史）

```text
Task ID: T13-A-1
Status: IMPLEMENTATION_LOCAL (IN_PROGRESS — OWNER GUI REVIEW) [historical]
Branch: feature/t13a1-core-gui @ e1b30c2 + uncommitted Modal/Contract-Delta/Y-autoscale
```

### T13-A-1 Implementation 交接（2026-12-05；追加）

```text
Task ID: T13-A-1
Status: IMPLEMENTATION_LOCAL (AWAITING A-1 IMPLEMENTATION REVIEW)
Branch: feature/t13a1-core-gui
Base: 700b914573a59ff3209865b3179d8e78009d131f
Freeze docs: 71ac0b0…
Deps: dash>=4.5.2 locked; import app still no dash
Entry: uv run --locked python -m app.ui  → http://127.0.0.1:8055/
pytest: 318 passed / cov ~80.6%; ruff/mypy exit 0
Dev browser: HTTP 200 smoke (≠ formal UAT/ICR)
Not done: A-2 Persistence; A-3 V07-UI formal; Push/PR
Mother T06/VP-005/VP-011: PENDING
Next: Owner A-1 Implementation Review; no Push/PR/A-2 without auth
```

- **A-1 GUI 追記（2026-12-05；N4／LE；非獨立 Remediation）**：
  - **根因（Owner 證據：ADD HIGH 點 LE → `LAYER_NOT_EDITABLE`）**：`resolve_graph_click` 將 `le_reference` 一律視為不可編輯**序列目標**（§9.1.3 N4）。此與編輯模式為 ADD_HIGH／ADD_LOW **無關**（非 ADD LOW 誤解）。
  - **Owner 裁示（2026-12-05；已寫入 SPEC §9.1）**：N4 ADD 可由 OHLC／LE／AUTO／Effective 辨識交易棒；`S`＝`LOCK_TOGGLE`；R2 單擊在 PAN／ZOOM 下仍可編輯。Application 統一 BAR 解析；不改 T06／T07。
  - **A-1 Modal／Commit 追記（2026-12-05）**：Fill Permission 改中央 Modal；`TOMBSTONE_BLOCKS_FILL` 須回傳確切 blocked keys 供原子確認；正式 GUI 使用者可見文案一律繁中（工程碼僅留 Log）。
  - **A-1 Y 軸追記（2026-12-07）**：可視區間 OHLC 最高／最低標示＋Y AutoScale；視圖功能不增 Revision／Undo。

### T13-A Final Contract Freeze 交接（2026-12-05；追加；歷史）

```text
Task ID: T13-A
Status: CONTRACT_FROZEN (historical; A-1 Implementation started)
Base: 700b914573a59ff3209865b3179d8e78009d131f
Frozen: SPEC §9.1 D09-T13A; SPEC §9.2 D05-T13A (incl. R1/R2/R4/R5/P1–P4)
```

- **任務進度追加（2026-12-05；T13-A Final Contract Freeze；docs-only）**：
  - Owner 核准 R1／R2／P1–P4／R4／R5；全部寫入 SPEC §9.1／§9.2。
  - 狀態：**CONTRACT_FROZEN**；**不**授權 Implementation；Dash 安裝／lock 待 A-1 實作授權。
  - 母 T06 維持 **IN_PROGRESS**；不提前 VP-005／VP-011 PASS。

### T13-A Contract Freeze（Partial）交接（2026-12-05；歷史）

```text
Task ID: T13-A
Status: CONTRACT_PARTIAL (historical; superseded by Final Freeze)
Base: 700b914573a59ff3209865b3179d8e78009d131f
Preflight Advisory: PASS WITH NOTES (absorbed)
Frozen subset: SPEC §9.1.1–§9.1.3 GUI ops; SPEC §9.2.1–§9.2.2 Persistence requirements
Open at time: R1/R2/R4/R5; P1–P4
Next: Owner Contract Review → Final Freeze
```

- **任務進度追加（2026-12-05；T13-A Partial Contract Freeze；docs-only；歷史）**：
  - 其後由 Final Freeze 承接；本塊保留作歷史。

### T09 Merge／Closeout 交接（2026-12-05；追加）

```text
Task ID: T09
Status: CLOSED
Accepted Candidate: 3a10b834…
Merge SHA: bc33502… / master Merge CI 47464890368 SUCCESS
Candidate CI: 47462771512 SUCCESS
ICR: PASS WITH NOTES (N1 ACCEPTED; N2 CLEARED; N3 ACCEPTED≠auto-assert fixed)
UAT: PASS 14/0/0
VP: factory V07 subset PASS; full V07 PENDING @ T13-A; mother VP-005 PENDING; VP-011 PENDING
Evidence: private 20261205_t09_formal_uat/ + 20261205_t09_independent_cr/
Next: do not auto-start T13-A; Owner auth required
```

### T09 Implementation 交接（2026-12-05；歷史）

```text
Task ID: T09
Status: IMPLEMENTATION_LOCAL (historical; superseded by Closeout)
Branch: feature/t09-pivot-export
Base: 972fdda15258bbce4f72dad975074d8823260e70
Freeze docs: 1f2060490a44f4bfa600ec5b6c07741f23c585e2
API: export_pivots_csv(committed_session) -> ExportResult
Path: src/app/exporting/pivots_csv.py
Tests: tests/test_pivots_csv.py (9); full suite 293 passed / cov 87.08%
```

### T09 Contract Freeze 交接（2026-12-05；歷史）

```text
Task ID: T09
Status: CONTRACT_FROZEN (historical; superseded by Implementation)
Base: 972fdda15258bbce4f72dad975074d8823260e70
Docs: 1f2060490a44f4bfa600ec5b6c07741f23c585e2
Contract: SPEC §8.2 D08-T09 (pivots CSV factory)
```

### T08 Merge／Closeout 交接（2026-12-04；追加）

```text
Task ID: T08
Status: CLOSED
Accepted Candidate: 4d161397…
FA tip: a46555c… / CI 47341118586 SUCCESS
Merge SHA: fcf198b… / master CI 47341211733 SUCCESS
VP: factory V02 subset PASS; full V02/VP-003 PENDING; mother VP-005 PENDING; VP-011 PENDING
Notes: N1 ACCEPTED; N2/N3 CLEARED; N4/N5/UAT-14 → T13-A
Evidence: private 20261204_t08_formal_uat/ + 20261204_t08_independent_cr/
Next: do not auto-start T09/T13-A; Owner auth required
```

### T08 Owner Final Acceptance 交接（2026-12-04；歷史）

```text
Task ID: T08
Status: FINAL_ACCEPTED (historical; superseded by Closeout)
Accepted Candidate / CI: 4d161397… / 47337819697 SUCCESS
PR: #11
ICR: PASS WITH NOTES
UAT: PASS 17/0/1 (UAT-14 PENDING @ T13-A)
```

### T08 Implementation 交接（2026-12-04；歷史）

```text
Task ID: T08
Status: IMPLEMENTATION_LOCAL (historical; superseded by FA)
Branch: feature/t08-kline-visualization
Base: af1e29ce… / Freeze docs: d0b55f0… / Implementation: 4d161397…
API: build_kline_figure(snapshot, pivots=(), indicators=None, *, auto_pivots, reference_pivots, click_context)
Tests: tests/test_kline_figure.py (12); full suite 284 passed / cov 86.83%
```

### T08 Contract Freeze 交接（2026-12-04；歷史）

```text
Task ID: T08
Status: CONTRACT_FROZEN (historical; superseded by Implementation)
Base: af1e29ce9743a72cf45ebd4ae5868e814a08dfd0
Docs: d0b55f0d3aa862007ee0b362418e44c22bce3e4e
Contract: SPEC §8.1 D08-T08 (layers + click customdata)
TASK_PLAN: T13-A (T07+T08+T09); T13-B (T13-A+T11+T12); T17 → T13-B
```

### T07 Merge／Closeout 交接（2026-12-04；追加）

```text
Task ID: T07
Status: CLOSED
Accepted Candidate: 3a9a875…
FA tip: 8fa336e… / CI 47330436613 SUCCESS
Merge SHA: 8de6fcb… / master CI 47330528536 SUCCESS
VP: VP-005d PASS; mother VP-005 PENDING; VP-011 PENDING
Evidence: private 20261204_t07_formal_uat/ + 20261204_t07_independent_cr/
Next: T08 contract frozen 2026-12-04; implementation still requires separate Owner auth
```

### T07 Owner Final Acceptance 交接（2026-12-04；歷史）

```text
Task ID: T07
Status: FINAL_ACCEPTED (historical; superseded by Closeout)
Accepted Candidate / CI: 3a9a875… / 47326986778 SUCCESS
Evidence: private 20261204_t07_formal_uat/ (UAT + OWNER_FINAL_ACCEPTANCE)
VP: VP-005d PASS; mother VP-005 PENDING
```

### T07 Formal UAT 交接（2026-12-04；歷史）

```text
Task ID: T07
Status: UAT_COMPLETE_AWAITING_FA (historical; superseded by FA)
Candidate / CI: 3a9a875… / 47326986778 SUCCESS
Evidence: private 20261204_t07_formal_uat/UAT_REPORT_T07.md
VP: subsequently PASS after Owner FA; mother VP-005 PENDING
```

### T07 Implementation 交接（2026-12-04；歷史）

```text
Task ID: T07
Status: IMPLEMENTATION_LOCAL (TDD/REGRESSION local; historical)
Repo / branch / Frozen: feature/t07-session-undo; Freeze f76b785…; Base 27e2e2d…
Contract: SPEC §6.4 D03-T07
VP: VP-005d PENDING; mother VP-005 PENDING
Next: superseded by Push／CR／UAT
```

### T07 Contract Freeze 交接（2026-12-04；歷史）

```text
Task ID: T07
Status: CONTRACT_FROZEN (docs-only; superseded by Implementation)
Repo / branch / Base: feature/t07-session-undo from master @ 27e2e2d…
Contract: SPEC §6.4 D03-T07
```

### T06-B 實作交接（2026-12-01；追加；不覆寫上列歷史）

```text
Task ID: T06-B
Status: READY_FOR_OWNER_REVIEW (local Implementation/TDD/Dev CR; NOT_COMMITTED)
Repo / branch / Base: master @ c0b7c997c3c626a1af04b920d79f64672ed5bfaf ; feature/t06b-smart-reconciliation
Authorized scope: T06-B smart fill + Contract Freeze docs; no Commit/Push/PR/Merge; no Ind.CR/UAT
Contract: SPEC §6.2 D03-T06-B (B01-B07; N1-N5; Operation Feedback)
Next: Owner Review → Commit auth → Push/PR → CI → Independent CR → fixed UAT
```

### T06-B Candidate Freeze／PR／CI 交接（2026-12-01；追加；不覆寫上列歷史）

```text
Task ID: T06-B
Status: CANDIDATE_PUBLISHED (Commit/Push/PR/CI authorized; no Merge/Closeout/Ind.CR/formal UAT)
Repo / branch / Base: master @ c0b7c997c3c626a1af04b920d79f64672ed5bfaf ; feature/t06b-smart-reconciliation
Contract: SPEC §6.2 D03-T06-B; derive_effective_pivots=Base-only; reconcile_effective_pivots=full smart fill + conflict
Dev CR: PASS WITH NOTES (OR-N1..N3/DEV-N2 RESOLVED; DEV-N1 GUI OPEN; DEV-N3 Ind.CR PENDING; RED evidence Accepted OPEN)
Local tools (pre-commit): ruff/format/mypy/pytest exit 0; 209 passed; cover 88.35%
GUI MVP: disposable _temp only; NOT in this Candidate/PR
Next: CI Head == Candidate → Owner GUI manual trial → Owner-auth Ind.CR + fixed UAT → Merge only after Final Acceptance
```

### T06-B Lock／Historical Intent Evolution 交接（2026-12-02；追加；未 Commit）

```text
Task ID: T06-B
Status: LOCAL_EVOLUTION_READY_FOR_OWNER_GUI_TRIAL (NOT new Candidate Freeze; NOT committed)
Baseline Candidate: 07092b0efb5f3e7fdbfba739ef4a4bca2cd57ca5 / PR #7
Authorized: Contract delta B01/B03/Historical Intent B + Engine + TDD + Dev CR + disposable GUI R4
Not authorized: Commit/Push/PR remote/Merge/Ind.CR/formal UAT/Closeout/V05b PASS
Contract: SPEC §6.2 Authorized Evolution (Lock≠Source; REMOVE_REQUIRES_SAME_PIVOT; allow_fill_keys)
Local tools: ruff/format/mypy/pytest exit 0; 217 passed; cover 87.66%
GUI: _temp .../20261201_t06b_owner_gui_mvp Build 20261202-r4-lock-fill-intent
Next: Owner GUI trial → further auth for Ind.CR / UAT / Commit
```

### T06-B R5 Demotion／Pair REMOVE 交接（2026-12-02；追加；未 Commit）

```text
Task ID: T06-B
Status: LOCAL_R5_READY_FOR_OWNER_GUI_TRIAL (NOT Candidate Freeze; NOT committed)
Baseline Candidate: 07092b0efb5f3e7fdbfba739ef4a4bca2cd57ca5 / PR #7
Authorized: Demotion + Adjacent Manual Pair REMOVE + Modal + Engine/TDD/Dev CR/GUI R5
Not authorized: Commit/Push/PR remote/Merge/Ind.CR/formal UAT/Closeout/V05b PASS
Contract: SPEC §6.2 item 14; preview_remove_alternatives; pair_pivot_id; DEMOTE
Local tools: ruff/format/mypy/pytest exit 0; 227 passed; cover 86.02%
GUI: Build 20261202-r5-manual-anchor-release @ http://127.0.0.1:8055/?v=20261202-r5
Next: Owner R5 trial → further auth
```

### T06-B Candidate Freeze #2 交接（2026-12-02；Owner 授權 Freeze／Commit／Push／CI）

```text
Task ID: T06-B
Status: CANDIDATE_FREEZE_AUTHORIZED (Commit/Push/CI; no Merge/Closeout/Ind.CR/formal UAT)
Prior Candidate: 07092b0efb5f3e7fdbfba739ef4a4bca2cd57ca5 / PR #7
Owner Acceptance: R5 Readiness READY; R5-04/R5-09 Engine evidence accepted; R5-05 Attestation kept
Contract: SPEC §6.2 Authorized Evolution (Lock/Fill/Demote/Pair) + R5 §14
Local tools: see TDD_STATUS Candidate Freeze #2 REGRESSION
Next: Push → CI Head == new Candidate → Owner-auth Ind.CR + fixed UAT → Merge only after Final Acceptance
```

### T06-B Owner Final Acceptance 交接（2026-12-02；追加；Merge 前）

```text
Task ID: T06-B
Status: FINAL_ACCEPTED (V05b/VP-005b PASS; awaiting Merge/master CI/Closeout; NOT CLOSED yet)
Accepted Product Candidate: 11831aa338e22b42393f8666c19fbd1d1aa77cf2
PR: #7 OPEN; Candidate CI 46815603226 SUCCESS
Independent CR: PASS WITH NOTES (ICR-T06B-N1..N5 OPEN/non-blocking; Owner accepted)
Formal UAT: PASS 13/13
Owner GUI R5: 8/0/2 retained; R5-04/09 Engine accepted; R5-05 Attestation kept
Mother V05/VP-005: PENDING
Next: Docs tip CI → Merge PR #7 → master CI → Closeout → Temp §7 cleanup
```

### T06-B Final Closeout 交接（2026-12-02；追加）

```text
Task ID: T06-B
Status: CLOSED
Accepted Product Candidate: 11831aa338e22b42393f8666c19fbd1d1aa77cf2
Final Acceptance Docs: 6f55b3826c32c75b7cdadf4ced4ce87ac7682f63
Merge SHA: 4cfe7af68b8671036371e31c7896da7356f1cac6
PR: #7 MERGED
master CI: 46818941305 SUCCESS (headSha=Merge)
V05b/VP-005b: PASS; Mother V05/VP-005: PENDING
ICR Notes: ICR-T06B-N1..N5 OPEN/non-blocking (Owner accepted; not RESOLVED)
Next: Temp §7 cleanup for T06-B temps; do NOT start T06-C or ENG-GOV without Owner auth
```

### T06-C Contract Partial Login 交接（2026-12-04；追加；歷史；已被 Final Freeze 覆寫現況）

```text
Task ID: T06-C
Status: CONTRACT_PARTIAL (historical; superseded by Final Freeze below)
```

### T06-C Final Contract Freeze 交接（2026-12-04；追加）

```text
Task ID: T06-C
Status: D03-T06-C FROZEN (docs Final Freeze; implementation NOT_STARTED)
Repo / branch / Base: master @ 72b5a5b5f621676e870b4183903b59af0e882532 (+ docs Freeze commit)
Contract: SPEC §6.3 complete (C01-C08 + prior EV/R2/C05/C06/Pair ADD)
Authorized this round: Final Freeze docs + docs-only Commit
Not authorized: product Implementation/TDD; Push/PR; V05c/VP-005c/mother V05 PASS
V05c/VP-005c: PENDING (acceptance plan ready; awaiting Implementation auth)
Next: Owner-authorized Feature Branch + Implementation/TDD
```

### T06-C Implementation／TDD 交接（2026-12-04；追加；歷史）

```text
Task ID: T06-C
Status: IMPLEMENTATION_LOCAL (historical; superseded by FA below)
Branch: feature/t06c-exceptional-volatility
Base Freeze tip: b3dfbfe3835833d42126e09ff8d91d52e163c36b
Contract: SPEC §6.3
Local REGRESSION: ruff/format/mypy exit 0; 245 passed; cover 86.05%
V05c/VP-005c/mother V05: PENDING
Next: Owner Review → auth Push/PR/Independent CR/fixed UAT
```

### T06-C Owner Final Acceptance 交接（2026-12-04；追加；歷史）

```text
Task ID: T06-C
Status: FINAL_ACCEPTED (historical; superseded by Merge/Closeout)
Accepted Product Candidate: e4255b120ff617b310c8087bcf787de69ce85026
PR: #9
Candidate CI: 47300366387 SUCCESS
Independent CR: PASS WITH NOTES (N2 CLEARED; N1/N3/N4/N5 OPEN)
Formal UAT: PASS 16/0/1 (FIXED_MARKET/SYNTHETIC/SKIP retained)
Mother V05/VP-005: PENDING
Next: Merge PR #9 → verify master SHA/CI → Closeout (separate auth)
```

### T06-C Merge／Closeout 交接（2026-12-04；追加）

```text
Task ID: T06-C
Status: CLOSED
Accepted Product Candidate: e4255b120ff617b310c8087bcf787de69ce85026
FA docs tip: 7979179ea8d534254b290269cd2bdb87e44c3f7b
Merge SHA: ed8b414a3cfe371ecf3431d9bc46c69685180144
master CI (Merge): 47310230308 SUCCESS
V05c/VP-005c: PASS
Mother V05/VP-005: PENDING
Next: STOP (no next product task without Owner auth); Temp §7 cleanup this round
```

### T05 實作交接（2026-11-30；Owner Review Remediation 後追加）

```text
Task ID: T05
Status: READY_FOR_COMMIT (local tools PASS; Development CR PASS WITH NOTES; Owner Review PASS WITH NOTES)
Repo / branch / Base: master @ 4c29fd84fdc1f70431f4c75176ce74e3e7110a3e ; feature/t05-zigzag-engine
Authorized scope: T05 ZigZag only; local Commit authorized this round; no Push/PR/Merge; no UAT download; no T06+
Contract: SPEC §5.2 D02-T05-1..9; OR-T05-N1..N5 remediation
Modified / added: src/app/analytics/zigzag.py, __init__.py; tests/test_zigzag.py; docs (SPEC/D02/T05/VP/TDD/DEV_CR/VALIDATION)
Commands: uv sync --locked --dev; ruff check; ruff format --check; mypy; pytest
Results: see TDD_STATUS T05 REGRESSION (post-remediation)
Acceptance: V04 synthetic local PASS; Independent CR / fixed UAT / CI PENDING (VP-004b)
OR notes: N1 formal PENDING retained; N2 SPEC wording; N3 version aliases + Decimal localcontext; N4 handoff; N5 dead code + DOWN hold test
Next: local Commit → Owner auth Push/PR → CI → Independent CR → fixed-snapshot UAT
```

### T05 Closeout／Push 交接（2026-11-30；追加；不覆寫上列歷史）

```text
Task ID: T05
Status: PUSH_PR_READY (Implementation committed; Closeout remediation; Push/PR/CI authorized; no Merge/UAT/Independent CR)
Repo / branch / Base: master @ 4c29fd84… ; feature/t05-zigzag-engine
Implementation SHA: 928633d5da698388c99dd11046d87d0472ea6288
Candidate HEAD: branch tip after Closeout Commit (logged in PR/CI report; not self-filled here per Workflow §2.11)
OR-T05-N6/N8: docs synced to committed state; root cause = execution lag vs §2.11 (norm already adequate; no new rule)
OR-T05-N7: UP hold exact-set added (symmetric to DOWN hold)
Decimal: exact coefficient token + operand-adequate prec (unequal legal thresholds must not collide)
Next: Push → PR → CI Head == Candidate → Owner auth Independent CR + fixed UAT
```

### T05 Final Closeout 交接（2026-11-30；追加）

```text
Task ID: T05
Status: CLOSED
Reviewed / Candidate / CI Head: c767b4a402a9ba7edc687f00dd4642bc2f618ac4
Merge SHA: 6ef5c64e0d6afbeed1ab03c9ab11aa84053fee4c @ 2026-11-30T06:55:32Z
master CI: Run 46369854854 SUCCESS (headSha=Merge SHA)
Independent CR: PASS WITH NOTES (Owner accepted); Notes CR-T05-N1..N4 OPEN/non-blocking
Fixed UAT: PASS (2330.TW 1y; 2%/5%/10% exact-set + Prefix + Decimal)
V04 / VP-004b / VP-004: PASS; OR-T05-N1 RESOLVED
Evidence: private 20261130_t05_independent_cr_uat Manifest 37/37; runners archived
Dev pytest: 160 passed; Clean Clone: 159 passed + 1 skipped (private prototype SHA; skip ≠ integrity PASS)
Next: Owner-authorized T06 Preflight; Temp cleanup per Backup Policy §7.3
```

### T06-A 實作交接（2026-12-01；追加；不覆寫上列歷史）

```text
Task ID: T06-A
Status: READY_FOR_OWNER_REVIEW (local tools PASS; Development CR PASS WITH NOTES; NOT_COMMITTED)
Repo / branch / Base: master @ b283566300f3ddb3811f715331dc7351cf08fc0f ; feature/t06a-core-editing
Authorized scope: T06-A core editing only; no Commit/Push/PR/Merge; no Ind.CR/UAT; no T06-B/C; no T07+
Contract: SPEC §6.1 D03-T06-A (R1-B, R5-A, R6); EditResult; apply_edit
Commands: uv sync --locked --dev; ruff check; ruff format --check; mypy; pytest
Results: 186 passed; branch cover 88.27%; see TDD_STATUS T06-A REGRESSION
Acceptance: local synthetic Golden/tools PASS only; formal V05a/VP-005a PENDING (Ind.CR + fixed UAT)
Dev CR: PASS WITH NOTES (DEV-T06A-N1..N4 OPEN/non-blocking)
Next: Owner Review → Commit auth → Push/PR → CI → Independent CR → authorized fixed-snapshot UAT
```

### T06-A Owner Review Remediation 交接（2026-12-01；追加）

```text
Task ID: T06-A
Status: READY_FOR_COMMIT (Owner Review PASS WITH NOTES; OR notes disposition recorded; Candidate Commit/Push/PR authorized; no Merge/Ind.CR/UAT)
Repo / branch / Base: master @ b283566… ; feature/t06a-core-editing
OR-N1: RESOLVED — docs status sync (no CLOSED / READY_FOR_MERGE / formal V05a PASS)
OR-N2: RESOLVED (reachable) — pe19-pe24; unreachable branches documented
OR-N3: RESOLVED — single-code asserts (pe11 naming deferred to Final Freeze)
OR-N4: Accepted Non-blocking — original RED terminal log unavailable; summary retained; no fabricated RED
OR-N5: RESOLVED — SPEC §6.1 item 2 + apply_edit/EditResult docstring (candidate ≠ T07 commit)
Dev CR N1/N2: Accepted Non-blocking; N3/N4: RESOLVED (with unreachable notes)
Next: Candidate Commit → Push → PR → CI; then Owner-auth Independent CR + fixed UAT
```

### T06-A Candidate Commit 交接（2026-12-01；追加）

```text
Task ID: T06-A
Status: CANDIDATE_PUBLISHED (Implementation committed; PR #6; historical tip 2f37e31… CI 46548246623 SUCCESS; no Merge/Ind.CR/UAT)
Repo / branch / Base: master @ b283566300f3ddb3811f715331dc7351cf08fc0f ; feature/t06a-core-editing
Implementation SHA: 24a6b6f5b1687d0e8482101ffa023fad50d460d3
Historical Candidate tip: 2f37e31da0196b855415b6ae8d4af62bfd2aba37
Local tools: 192 passed; cover 88.57%; see TDD_STATUS Remediation REGRESSION
Formal V05a/VP-005a: PENDING (local/CI ≠ product acceptance)
Next: Final Notes Freeze Commit → update PR #6 → new CI Head == new tip
```

### T06-A Final Candidate Freeze 交接（2026-12-01；追加）

```text
Task ID: T06-A
Status: CANDIDATE_FROZEN (Final Notes remediation; update PR #6; no Merge/Ind.CR/UAT; formal V05a PENDING)
Repo / branch / Base: master @ b283566… ; feature/t06a-core-editing ; PR #6
Fixes: SPEC §6.1 item-2 citation; OR status semantics; pe11 rename; pe11c/d PRICE_DIRECTION Golden; local≠formal V05a wording
Local tools: 194 passed; cover 88.78%; see TDD_STATUS Final Freeze REGRESSION
New Candidate HEAD: branch tip after this freeze Commit (PR/CI headSha; do not self-fill)
Next: Push → PR #6 updated → CI Head == tip → Owner-auth Independent CR + fixed UAT
```

### T06-A Final Acceptance／Merge／Closeout 交接（2026-12-01；追加）

```text
Task ID: T06-A
Status: CLOSED
Accepted Candidate: d9c5cba45584b12694b0ab38079da49307411dcb
Merge SHA: 7ebb60631066edcca73a37c859ffc1d7bd4a0dd2 @ 2026-12-01T01:41:16Z
PR: #6 MERGED (gh pr merge --merge; no amend/rebase/force-push)
Reviewed CI: 46549917328 SUCCESS (headSha=Candidate)
master CI: 46555319538 SUCCESS (headSha=Merge SHA)
Independent CR: PASS WITH NOTES (Owner accepted 2026-12-01)
Fixed UAT: PASS (2330.TW 1y; 13/13) + SYN-01..03 PASS (synthetic; not real market)
V05a / VP-005a: PASS; mother V05 / VP-005: PENDING
D03-T06-A: approved and landed; D03 overall incomplete
CR-T06A-N1..N4: OPEN/non-blocking (Owner accepted); OR-N4 Accepted Non-blocking
Evidence: private 20261201_t06a_independent_cr_uat; BK-20261201-T06A-CR-UAT; Manifest 28/28 MATCH
Dev pytest: 194 passed; Clean Clone: 193 passed + 1 skipped (private prototype SHA; skip ≠ integrity PASS)
Next: Owner-authorized T06-B Preflight only; Temp cleanup TMP-20261201-T06A-CR-UAT per Backup Policy §7.3
```

### T04 契約交接規則（僅交接；不開始 T04）

- 使用 analysis-ready `MarketSnapshot`；未驗證 diagnostic 行情不得進入正式分析。
- 有效 `bar_idx` 為分析位置基礎；固定視窗 N＝N 根有效 K 棒；不以日曆日差計算。
- 不補造週末、假日及休市日行情；空行情／資料不足須有明確語意。
- Volume 尚未完成獨立準確性驗收（VP-027）；VP-028 長期日曆限制仍存在。

### T04 實作交接（2026-11-30；追加）

```text
Task ID: T04
Status: READY_FOR_OWNER_REVIEW (local tools PASS; Development CR PASS WITH NOTES; NOT_COMMITTED)
Repo / branch / HEAD base: master @ 971d659… ; feature/t04-local-extrema (uncommitted)
Governance version: 1.1.0-template @ 9bb9cb2…
Authorized scope: T04 local extrema only; no Commit/Push/PR/Merge; no T05+; no scipy; no live download
Modified / added: src/app/analytics/* ; tests/test_local_extrema.py ; docs (SPEC§5.1/D02/T03 closeout/T04/VP/TDD/DEV_CR)
Commands: uv sync --locked --dev; ruff check; ruff format --check; mypy; pytest
Results: 124 passed; branch cover 88.34%
Acceptance: V03 synthetic local PASS; real UAT / Independent CR / CI PENDING (VP-004)
Next: Owner Review → Commit auth → Push/PR → CI → Independent CR → authorized fixed-snapshot UAT
```

### T04 Closeout 交接（2026-11-30；追加）

```text
Task ID: T04
Status: CLOSED
Reviewed / Candidate / CI Head: b0e6e04e6b21c1096712e732bcabcad3629e9b6d
Merge SHA: b9ff152b51e341b4d65dbdac66d33c770daf97d7 @ 2026-11-30T02:34:48Z
master CI: Run 46341750088 SUCCESS
Independent CR: PASS WITH NOTES (Owner accepted); Notes CR-T04-N1..N3 OPEN/non-blocking
Fixed UAT: PASS (2330.TW 1y; four windows exact-set)
V03 / VP-004a: PASS; VP-004 / VP-004b: PENDING (ZigZag)
OR-T04-N1: RESOLVED; private evidence 20261130_t04_independent_cr_uat Manifest 32/32
Next: Owner-authorized isolation lifecycle / storage optimization; T05 not started
```

### T01 交接（2026-11-29）— 歷史紀錄保留

```text
Task ID: T01
Status: COMPLETE_PENDING_OWNER_REVIEW (local tools PASS; no Commit/CR/CI)
Repo / branch / HEAD: C:\Users\billh\python_test\stock_analysis / master / UNBORN (no commits)
Governance version: 1.1.0-template @ 9bb9cb2a8bb4689533c4b1a3cbf517f2af1fb704 (tag v1.1.0)
Authorized scope / prohibited actions: T01 only; no Commit/Push/remote/PR/Tag; no T02+; no market download
Modified files / untracked files: entire tree untracked (first commit not authorized)
Commands actually executed: uv python install 3.11; uv lock; uv sync --locked --dev; ruff; mypy; pytest
Results / evidence path / source checksum: _private_backups\stock_analysis\20261129_t01_bootstrap\evidence\; ZIP 1da502…; PY 767574…
Acceptance ID and judgment: T01 init sub-items PASS locally; full V14 PENDING; historical import FAIL retained
Pending / blocked / owner / unblock condition: VP-001b/010/011…；Independent CR；Git Commit；Private GitHub
Next authorized step: Owner Review → Independent CR and/or Commit authorization; then T02
```

### 現況摘要（2026-11-29；追加，不覆寫上列歷史）

```text
T01 Status: CLOSED
master / origin/master HEAD: 5a34bd014491ea4768a183b7e80953092a57855a
Remote: origin https://github.com/poyu88/stock_analysis.git (PUBLIC)
Initial CI: Run 46246159328 SUCCESS @ 7653bb1…
Closeout CI: Run 46246634176 SUCCESS @ 5a34bd0…
```

### T02 交接（2026-11-29）— 初始實作（歷史保留）

```text
Task ID: T02
Status: READY_FOR_OWNER_REVIEW (local tools PASS; NOT_COMMITTED; no Push/PR/CI/CR)
Repo / branch / HEAD base: master @ 5a34bd0… ; feature/t02-data-contracts (uncommitted worktree)
Governance version: 1.1.0-template @ 9bb9cb2a8bb4689533c4b1a3cbf517f2af1fb704
Authorized scope: T02 domain contracts only; no Commit/Push/PR/Merge; no T03+
Modified / added: src/app/domain/* ; tests/test_domain_models.py ; docs updates (T02/TDD_STATUS/VP/SPEC附記/交接)
Commands: uv sync --locked --dev; ruff check; ruff format --check; mypy; pytest
Results: 54 passed; branch cover 86.32%; evidence under 20261129_t02_data_contracts/evidence/
Acceptance: contract-layer local PASS; V01/V03/V08/V14 full FR PENDING; VP-017/018/019 added
Next authorized step: Owner Review → Commit auth → Push/PR → CI → Independent CR → Merge
```

### T02 Owner Review Remediation 交接（2026-11-29；追加）

```text
Task ID: T02
Status: READY_FOR_REREVIEW (OR-T02-N1..N4 fixed locally; NOT_COMMITTED; no Push/PR/CI/CR)
Branch: feature/t02-data-contracts @ base 5a34bd0…
Scope: N1 DomainError for missing JSON fields; N2 strict bool; N3 docs; N4 negative tests
Results: DEV 61 passed / 87.91% cover; ISO 60 passed + 1 skipped
Evidence: 20261129_t02_or_remediation/evidence/ ; docs/test/OWNER_REVIEW_T02_FINDINGS.md
Next: Owner re-review → Commit auth → Push/PR → CI (VP-020) → Independent CR
```

### T02 Independent CR Acceptance（2026-11-29；追加；Merge 前）

```text
Task ID: T02
Status: AWAITING_MERGE (Independent CR accepted; Merge not yet executed)
PR: #1 ; Reviewed Head edac0d4… ; Reviewed CI Run 46262142632
Independent CR Verdict: PASS WITH NOTES (CR 三態)
Owner Acceptance: 2026-11-29
VP-020a/b: PASS ; VP-023 T02 manual UAT: N/A ; VP-011 full UAT: PENDING
Notes OPEN (non-blocking): CR-T02-N1, CR-T02-N2→VP-022/T03 Preflight
Next: authorized doc commit (if any) → verify PR CI → Merge Commit → sync master → master CI → CLOSED
```

## 3. 交接紀錄模板（每次執行後由 Agent 據實填寫）

```text
Task ID:
Status:
Repo / branch / HEAD:
Governance version:
Authorized scope / prohibited actions:
Modified files / untracked files:
Commands actually executed:
Results / evidence path / source checksum:
Acceptance ID and judgment:
Pending / blocked / owner / unblock condition:
Next authorized step:
```

## 4. 治理對齊後的交接
本輪只修改文件。工程未完成項登記 [VERIFICATION_PENDING](../VERIFICATION_PENDING.md)；任務 NOT_STARTED 是進度而非驗收狀態。來源靜態診斷為歷史紀錄，沒有重跑原型。

## 5. D01／D04 Owner Decision List（ENG-GOV-DELTA／PR-4；待裁）

> 與上表 D01／D04 列**並存**；本節列出待 Owner 裁決之問題、建議方案與影響。  
> **Agent 不得**自行選定成本法、費稅、股利、公司行動或期初成本政策。T10 產品實作仍待另授。

### 5.1 D01（成本／損益口徑）

| ID | 待裁決問題 | 建議方案（非決定） | 影響 |
|---|---|---|---|
| D01-Q1 | 正式成本法：移動加權平均毛額 vs FIFO vs 其他？ | 維持「可表示標籤＋owner_approved」；正式法由 Owner 明示後鎖定詞彙（連動 VP-019） | 鎖定前：V09 正式 UAT＝PENDING；僅可驗證拒絕路徑／標籤毛額 |
| D01-Q2 | 手續費、交易稅是否納入成本／PnL？ | 預設草案：毛額模式明確標籤；費稅另欄或另政策 | 影響 PnlRow 欄位與對帳 |
| D01-Q3 | 股利／除權息／分割如何影響成本與股數？ | 未裁前：遇公司行動→阻擋受影響範圍正式結果（對齊既有 SPEC §7） | 連動 VP-015；不得 silently adjust |
| D01-Q4 | 顯示與計算精度（小數位、四捨五入）？ | 計算保留高精度 Decimal；展示精度另裁 | 測試 oracle 與 UAT 容差 |
| D01-Q5 | 已實現損益是否納入本產品範圍？ | 既有契約：不自動納入；若需要另開需求 | 避免範圍膨脹 |

### 5.2 D04（交易 CSV／期初／對帳資料）

| ID | 待裁決問題 | 建議方案（非決定） | 影響 |
|---|---|---|---|
| D04-Q1 | 統一 CSV 欄位集與券商映射由誰提供？ | Owner／資料提供者提供映射；工程不自建券商抓取 | 阻擋真實匯入 UAT |
| D04-Q2 | 同日多筆順序鍵：時間戳 vs 顯式 seq？ | 契約要求「可信順序」；缺則拒絕 | V08 案例設計 |
| D04-Q3 | 完整歷史 vs 明示期初：是否允許混合？ | 允許但條件互斥檢查；禁止假設零期初 | SPEC §14.2 |
| D04-Q4 | 真實對帳基準（獨立計算／對帳單）來源？ | Owner 指定隔離副本；禁止範例交易冒充 | VP-006 維持 PENDING 直至提供 |
| D04-Q5 | 公司行動與行情口徑如何與 D07 raw 對齊？ | D07 已核准 raw；財務口徑仍待 D01／D04 | VP-015 |

### 5.3 與 T10 開工條件（建議；非自動授權）

1. 本節至少 D04-Q1～Q3 有 Owner 書面裁示（或明示「僅合成拒絕路徑、正式 UAT PENDING」）。  
2. D01 未裁示時：T10 可驗證 V08 **拒絕／結構**；不得宣稱正式持倉／成本 PASS。  
3. 另需獨立 **T10 實作授權**（本 PR-4 不含）。
