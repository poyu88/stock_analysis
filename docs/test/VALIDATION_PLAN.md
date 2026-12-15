# VALIDATION_PLAN｜股票分析驗證計畫

文件狀態：DRAFT；本次未執行原型、下載行情、啟動 Dash 或跑 pytest。唯一實際檢查為來源靜態閱讀及 Python compile 診斷，見 [SOURCE_AUDIT](../audit/SOURCE_AUDIT.md)。

**T08／T09／T13 分責（契約 Freeze）**：V02 圖表工廠＝T08（SPEC §8.1；CLOSED）；V07 匯出工廠＝T09（SPEC §8.2 **Frozen** 2026-12-05）；CSV **下載功能**＝**T13-A-1**（**CLOSED**＠FA 2026-12-07；≠ 正式 V07-UI）；**正式 V07-UI／同 revision 整合驗收**＝**T13-A-3 CLOSED**（Formal UAT **PASS WITH NOTES**；FA **ACCEPT WITH NOTES**；V07-UI **PASS**＠`5412438…`）；V14 極點瀏覽器 Core＝**T13-A-1 CLOSED**，交易／PnL UI＝T13-B；Session Persistence＝**T13-A-2 CLOSED**（V06p／VP-005e **PASS**）。**G2.5 Parent Closeout（2026-12-08）**：母 T13-A **CLOSED WITH NOTES**；母 T06 **CLOSED**；母 V05／VP-005 **PASS**（Closeout tip `ebae966…`）；≠ VP-011／VP-003／部署效能 PASS。

## 1. 測試分層

- Unit：純函式、資料契約、指標、點位、編輯、波段、交易、損益及 CSV。
- Integration：provider 替身、session revision、圖/表/匯出同源、交易與點位分離；不依賴網路。
- UI：實際瀏覽器點 K 棒、工具模式／捷鍵（SPEC §9.1）、縮放、輸入框焦點、刷新及下載；跨重啟 Persistence（§9.2）。
- UAT：使用經授權、固定來源的行情快照與實際交易/期初部位，比對原始資料及獨立計算。真實資料未提供時維持 PENDING。測試替身及公式推導的人工案例只屬 unit 層，不能當真實成交或對帳證據。

## 2. 驗收矩陣

| 驗收 ID | 對應 | 案例與預期（待執行） |
|---|---|---|
| V01 | FR-01 | 指定有效股票與區間；實際行情日期/欄位/值對來源快照；錯誤股票與斷網時不改 committed snapshot |
| V02 | FR-02／T08 | K 線 OHLC 與快照同值、日期順序、週末無假 K 棒；ZZ AUTO／Effective／LE 圖層可區分；AUTO／MANUAL／AUTO_FILL／PROVISIONAL 樣式可辨；點位價＝真實 OHLC（無偏移資料）；Click Customdata 欄位契約（SPEC §8.1）。**圖表工廠 Formal UAT PASS**＠Owner FA／Closeout 2026-12-04（Candidate `4d161397…`；Merge `fcf198b…`；17／0／1；T08 **CLOSED**）；**UAT-14 瀏覽器＠T13-A-1 PASS**（Candidate `b675bf2…`；Merge `7ab28b1…`）；完整 V02／VP-003 敘述仍依母整合；≠ 自動 VP-003 PASS |
| V03 | FR-03 | 公式推導的短序列驗證左右 n 根、等高、尾端、同日雙點；未滿完整窗不確認；右不足可 PROVISIONAL（D02-T04） |
| V04 | FR-04 | 已知人工轉折序列、恰好門檻、初始化索引、空集合、同日歧義與暫定末點 |
| V05 | FR-05 | 母項：HIGH/LOW 取真實 High/Low；刪除後不復活；補點／衝突完整行為；T06-A＋B＋C＋V06＋V07-UI 條件已齊；**PASS**＠Owner G2.5 Parent Closeout 2026-12-08（≠ VP-011） |
| V05a | FR-05／T06-A | 核心 ADD／REMOVE；真實價；tombstone 禁復活；需補點／同棒異型／價向非法 → CONFLICT；LE 唯讀；revision／command_id；無部分成功（D03-T06-A） |
| V05b | FR-05／T06-B | 智慧補點／AUTO_FILL／統一 REMOVE／子波段／Operation Feedback（D03-T06-B／SPEC §6.2；**PASS**＠Owner Final Acceptance 2026-12-02；Candidate `11831aa…`） |
| V05c | FR-05／T06-C | EV（C01–C04／C08）；C06 結構序；**禁**同棒 AUTO_FILL；Pair ADD；R2；死結案例（D03-T06-C／SPEC §6.3；**PASS**＠Owner Final Acceptance 2026-12-04；Candidate `e4255b1…`） |
| V06 | FR-06／T07 | D03-T07／SPEC §6.4：增刪／補點／RESET／RECONFIGURE 成功提交後 undo 一步，參數與點位整包同步；Pair 原子一步；空 stack／非法／CONFLICT／NO_OP／STALE／跨 Session 不提交；revision 單調遞增不重用；≤30 丟最舊；連續 Undo；RESET／RECONFIGURE 可完整撤銷（**PASS**＠Owner Final Acceptance 2026-12-04；Candidate `3a9a875…`）。**澄清**：RECONFIGURE＝同 `session_id` 一步提交，**非**新 Session |
| V06p | FR-06／T13-A-2 | D05-T13A／SPEC §9.2／OD-A2 **Frozen**：Checkpoint round-trip（committed＋Undo≤30＋snapshot＋config）；含**新 Session** 暫存（P1）；啟動自動恢復且模式＝NAVIGATE、不重分析／不增 Undo（P2）；寫入失敗保留記憶體＋最後有效 Checkpoint、可重存且不增 revision／Undo（P3）；損毀／不相容不載入、不部分恢復（P4）；**不以 CSV 充 Session 備份**；Accepted Candidate `07eb43b…`；Formal UAT **PASS WITH NOTES**；Owner FA **ACCEPT WITH NOTES**；**V06p／VP-005e PASS**（T13-A-2 **CLOSED**） |
| V07 | FR-07／T09＋T13-A-3 | SPEC §8.2 工廠（T09 **CLOSED**＠`3a10b83…`）＋**V07-UI PASS**（T13-A-3 FA **ACCEPT WITH NOTES**；Formal UAT PASS WITH NOTES；ENG 6／6＋OL 4／4；Candidate `5412438…`；`UAT_T13A3_V07_UI.md`）；母 VP-005 **PASS**＠G2.5；≠ VP-011 PASS |
| V08 | FR-08／T10 | 缺欄、非法股數、跨股票、同日無序、重複、日期不在快照及未知期初，明確拒絕。**界線**：僅匯入／期初驗證與錯誤契約（見 SPEC §14 草案）；**不含**成本法正確性或正式對帳。D04 未解除／無真實資料時正式匯入 UAT＝PENDING；合成拒絕路徑≠真實 UAT PASS |
| V09 | FR-09／T11 | 平均成本、部分賣出、清倉、超賣、缺資料及精度；真實對帳需核准成本政策與權威基準（**D01**）。**≠ V08** |
| V10 | FR-09／T12・T13-B | PnL trace 與 PnlSeries 逐列相等、正紅負綠、零線、缺值不畫成零、點位增刪不改損益。**≠ V08** |
| V11 | FR-10/11 | 波段數與有效點位對應、回檔分母為零、少於兩點、最新暫定標記真實狀態 |
| V12 | FR-12 | MA/HV 預熱及交叉、指數缺值不 ffill、真實交易與策略訊號不同 |
| V13 | FR-13 | 局部區間替換、無資料/重疊拒絕、原始 bar_idx、手動操作不被覆寫 |
| V14 | NFR／T13 | import 無副作用、**單一** `create_app`、lint/test、交易資訊不出現在 log、圖表標記 active query；瀏覽器點擊／捷鍵／焦點／持續工具模式＠**T13-A-1**（§9.1）；Persistence＠**T13-A-2**；交易／PnL UI＠**T13-B**；T13-A PASS ≠ 完整 V14／T17 PASS |

### T03 本輪執行紀錄（2026-11-29）

- 本輪執行範圍：V01 契約子項（合成資料 + 受控 adapter 回應），不含真實 Yahoo 行情下載。
- 已覆蓋：
  - period/interval/market scope/query 驗證
  - 單層與 MultiIndex 欄位正規化
  - 日期排序/重複日期、NaN/Infinity、非法 OHLC、bar_idx 連續性
  - 空資料分流（`SUCCESS_NO_DATA` 需明確證據；空回應原因不明不得冒充成功）
  - Snapshot ID 可重現性（`fetched_at` 變化不影響 ID）
- 未覆蓋（保持 PENDING）：
  - 真實 Provider 行為驗證
  - 真實行情 UAT 與獨立行情來源逐列對帳

### T03 Owner Review Remediation 補測（2026-11-29）

- N1（例外分類）：
  - 驗證 `requests` / `curl-cffi` / built-in timeout/network 例外映射。
  - 驗證 `DomainError` passthrough 與 cause/retryable 契約。
  - 路徑：`YahooFinanceAdapter` + `MarketDataProvider`，非僅最外層 mock。
- N2（Volume 契約）：
  - 整數、整數值浮點、`pd.NA` 通過。
  - 小數、負值、Infinity、bool 拒絕並回 `DATA_QUALITY_ERROR`。
  - 大整數邊界（`2^53-1`）保留精度。
- N3（Snapshot Identity）：
  - 保留一致性測試（更名）。
  - 新增獨立 Golden Case（手工 canonical JSON + SHA-256）。
  - 驗證 metadata/query/OHLC/quality_flags 變動影響識別語意。

### T03 Provider Boundary Remediation 補測（OR-T03-N5/N6）

- Provider 公開介面邊界：
  - object adapter / callable adapter 對稱測試
  - timeout / connection / unexpected exception / DomainError passthrough
  - code、retryable、exception cause 契約
  - `KeyboardInterrupt` / `SystemExit` 不攔截
- Yahoo Adapter 回歸：
  - 第三方 timeout / network 例外維持既定分類
  - 非連線 `RequestException` 不再自動視為 `NETWORK_ERROR`

### T03 D08／UAT-T03-F1 Session Remediation（2026-11-29）

- D08 有效交易 K 棒契約：分析以有效 Bars 為基礎；非交易日不得進入有效序列。
- 單元測試：週末／假日／颱風排除；休市扁平棒排除；合法交易日 OHLC 相同或 Volume=0 不誤刪；日曆不完整拒絕；排除後 `bar_idx` 重編號；Snapshot Identity 變化／可重現。
- 固定 UAT 重播（私人證據）：2330／3105 排除 `2026-10-23` 後與官方日期集合對齊；^TWII 本無該日。
- **歷史 UAT-T03-F1 FAIL 保留**，不得直接覆寫為 PASS；本輪為 remediation replay。
- Volume 系統性差異、長期交易所日曆維運仍 PENDING。

### T03 D08 Formal UAT／F1 Resolution（2026-11-30；Owner 接受）

- Reviewed Head：`c6b7c93073d9c6f85d3cc1ec5c45bfaca19eba76`；CI Run `46280258621`。
- Independent Re-Review：**PASS WITH NOTES**；Clean Clone 99 passed＋1 skipped／87.15%。
- 固定 F1 重播：2330／3105 243→242 排除 `2026-10-23`；TWII 242→242；date extra/missing＝0。
- 真實 analysis-ready：**12／12 PASS**（2330／3105／^TWII × 6mo／1y／2y／3y）。
- Calendar：TWSE TAIEX 市場交易日集合（涵蓋 2023-11-01…2026-11-29）注入本輪驗收；適用 `.TW/.TWO/^TWII`；VP-028 長期維運仍 PENDING。
- OHLC vs 官方：PASS；Volume：**PENDING**（VP-027；非 Merge 阻擋）。
- F1 Findings Resolution：**RESOLVED**；Historical FAIL 永久保留；VP-026＝PASS。
- 完整 V01：**PENDING**（局部子項 PASS≠完整 V01 PASS）。

### T04 本輪執行紀錄（2026-11-30）

- 範圍：V03 合成 Golden Case（LE-01～LE-18）；D02-T04 已核准。
- 本機單元：左右 n 根、平台全保留、非連續同價、左邊界略過、右邊界 PROVISIONAL、短序列、同棒雙型、週末日曆間隙、未驗證拒絕、ID／排序／冪等、PROVISIONAL 重算。
- 真實固定行情 UAT：**PENDING**（待授權；規劃用 T03 私人 evidence）。
- V03 正式產品驗收／Independent CR／CI：**PENDING**。
- 不以原型 scipy 輸出為 Oracle。

### T04 Final Acceptance（2026-11-30；追加，不覆寫上列歷史 PENDING 敘述）

- Reviewed／Candidate／CI Head：`b0e6e04…`；Implementation：`de6da4e…`；Merge：`b9ff152…`。
- Independent CR：**PASS WITH NOTES**；固定行情 UAT：**PASS**（2330.TW 1y；四 window 全集合 Oracle≡SUT）。
- V03（T04 範圍）：**PASS**（Owner）；VP-004 總覽仍 PENDING（見 VP-004a／b）。
- Clean Clone：126 passed＋1 skipped（私有原型 skip≠完整性 PASS）；cover 88.37%。
- 私人證據：`20261130_t04_independent_cr_uat`；Manifest 32／32 核對通過。

### T05 本輪執行紀錄（2026-11-30）

- 範圍：V04 合成 Golden Case（ZZ-01～15 及對稱／邊界）；D02-T05-1～9 已核准並凍結於 SPEC §5.2。
- 本機單元：Decimal 門檻、NEUTRAL／UP／DOWN、分離索引、同價最早端點、S1 同棒極值優先、中立雙向／起始極值歧義、單調行情 CONFIRMED＋PROVISIONAL、確認點前綴穩定、ID／版本／D08 錯誤契約；關鍵案例 exact-set。
- 真實固定行情 UAT：**PENDING**（歷史；見下方 Final Acceptance）。
- V04 正式產品驗收／Independent CR／CI：**PENDING**（歷史）。
- 不以原型 `calculate_zigzag` 為唯一 Oracle。

### T05 Final Acceptance（2026-11-30；追加，不覆寫上列歷史 PENDING 敘述）

- Reviewed／Candidate／CI Head：`c767b4a…`；Implementation：`928633d…`；Merge：`6ef5c64…`。
- Independent CR：**PASS WITH NOTES**；固定行情 UAT／Prefix／Decimal：**PASS**（2330.TW 1y；2%／5%／10% Oracle≡SUT）。
- V04／VP-004b／VP-004：**PASS**（Owner）；其他 ticker／period 未覆蓋≠完整產品 UAT。
- 開發環境：160 passed；Clean Clone：159 passed＋1 skipped（私有原型 SHA；skip≠完整性 PASS）；cover 88.97%。
- 私人證據：`20261130_t05_independent_cr_uat`；Manifest 37／37；runners 已封存。
- Source SHA-256 與 T03／T04 固定檔一致：`0E1288E2…E84CC`。

### T06-A 本輪執行紀錄（2026-12-01；Final Closeout）

- 範圍：V05a 合成 Golden（PE-01～PE-18＋pe19～24／pe11c–d）；D03-T06-A 已凍結於 SPEC §6.1。
- 本機單元：真實 H/L、空集首 ADD、AUTO→MANUAL、MANUAL NO_OP、需補點 CONFLICT、同棒異型 CONFLICT、無效日／非 ready、合法／非法 REMOVE、tombstone 禁復活與重 ADD、價向／零振幅、LE 唯讀、snapshot／series／revision／command_id／不支援 op、原子性；T04／T05 全量回歸。
- Independent CR：**PASS WITH NOTES** @ Candidate `d9c5cba…`（Owner 2026-12-01 接受）。
- 固定行情 UAT：**PASS**（2330.TW 1y；13／13）；SYN-01～03：**PASS**（合成補足；≠實盤）。
- V05a／VP-005a：**PASS**；母 V05／VP-005：**PENDING**（待 T06-B／C）。
- Reviewed CI：`46549917328` SUCCESS；Merge：`7ebb606…`；master CI：`46555319538` SUCCESS。
- 開發環境：194 passed；Clean Clone：193 passed＋1 skipped（私有原型 SHA；skip≠完整性 PASS）；cover 88.78%。
- 私人證據：`20261201_t06a_independent_cr_uat`；Manifest 28／28 MATCH；source SHA `0E1288E2…E84CC`。
- 不以原型 Dash 點擊／補點為 Oracle；合成≠真實市場行情。

### T06-B 本輪執行紀錄（2026-12-01；Development／NOT_COMMITTED；歷史）

- 範圍：V05b 合成 Golden（SF／N1–N5／Operation Feedback）；D03-T06-B 凍結於 SPEC §6.2（**Feature Branch**；≠ master 已發布）。
- 本機單元：智慧補點、統一 REMOVE、Case B detect_zigzag E2E、事件前綴重播、同棒異型前置、子波段／校正、AUTO_FILL 拒絕刪除／升級、訊息契約；pe04／pe08／pe10 Authorized Evolution；T04／T05／T06-A 回歸。
- Independent CR／固定行情 UAT：**未授權**（PENDING）。
- V05b／VP-005b：**PENDING**；母 V05／VP-005：**PENDING**。
- 本機 REGRESSION：見 `TDD_STATUS.md` T06-B；**≠** 正式產品驗收 PASS。

### T06-B Candidate Freeze／PR／CI 紀錄（2026-12-01；追加）

- 狀態：**CANDIDATE_PUBLISHED**（feature branch；≠ Merge；≠ V05b PASS）。
- 本機 Candidate 工具（Freeze 前）：ruff／format／mypy／pytest 皆 exit 0；**209 passed**；branch cover **88.35%**（見 `TDD_STATUS.md` Candidate Freeze REGRESSION）。
- Independent CR／固定行情 UAT／Owner Final Acceptance：**未授權** → **PENDING**。
- V05b／VP-005b／母 V05／VP-005：**PENDING**。
- Disposable GUI MVP：僅 `_temp`；**不**納入本 Candidate／PR。

### T06-B Candidate Freeze #2／PR／CI 紀錄（2026-12-02；追加）

- 狀態：**CANDIDATE_FREEZE #2**（PR #7 更新 Head；≠ Merge；≠ V05b PASS）。
- Prior Candidate：`07092b0efb5f3e7fdbfba739ef4a4bca2cd57ca5`。
- Owner Acceptance：R5 Readiness 接受；R5-04／R5-09 Engine 證據關閉；原始 GUI 8／10 紀錄保留。
- 本機 Candidate 工具（Freeze 前）：ruff／format／mypy／pytest 皆 exit 0；**236 passed**；branch cover **86.52%**（見 `TDD_STATUS.md` Candidate Freeze #2 REGRESSION）。
- Independent CR／固定行情 UAT／Owner Final Acceptance：**未授權** → **PENDING**。
- V05b／VP-005b／母 V05／VP-005：**PENDING**。
- Disposable GUI R5：僅 `_temp`；**不**納入本 Candidate／PR。

### T06-B Owner Final Acceptance 紀錄（2026-12-02；追加；Merge 前）

- 狀態：**FINAL_ACCEPTED**（≠ T06-B CLOSED；≠ Merge 完成）。
- Accepted Product Candidate：`11831aa338e22b42393f8666c19fbd1d1aa77cf2`。
- Independent CR：**PASS WITH NOTES**（Owner 接受；ICR-T06B-N1～N5 OPEN／非阻擋）。
- Formal UAT：**PASS**（13／13）。
- Feature CI：Run `46815603226` SUCCESS。
- V05b／VP-005b：**PASS**。
- 母 V05／VP-005：**PENDING**（待 T06-C 等）。
- Owner GUI 原始 R5：**8／0／2** 保留；不得改寫 10／10。
- Skip 分層：Clean Clone `test_prototype_reference_sha256_when_private_copy_present`＝預期 skip；≠ V05b 阻擋。

### T06-B Merge／Closeout 紀錄（2026-12-02；追加）

- 狀態：**CLOSED**。
- Merge SHA：`4cfe7af68b8671036371e31c7896da7356f1cac6`；PR #7 MERGED。
- master CI：Run `46818941305` SUCCESS（`headSha`＝Merge SHA）。
- Feature tip（Final Acceptance docs）：`6f55b3826c32c75b7cdadf4ced4ce87ac7682f63`；CI `46818809692` SUCCESS。
- V05b／VP-005b：**PASS**；母 V05／VP-005：**PENDING**。

### T06-C Final Contract Freeze／V05c 驗收規格（2026-12-04；追加；歷史 Frozen 登錄）

- 狀態：SPEC §6.3 **D03-T06-C Frozen**（其後已實作／CR／UAT／FA；見下方 Owner Final Acceptance）。
- **必要合成 Golden（契約完整；已寫死）**：
  - EV-DL-01：死結 D1/D2/D3；錨 `H@D1(120)→L@D3(95)`；單點 ADD D2 H／L → CONFLICT；禁同棒 AUTO_FILL；禁暗轉 Pair。
  - EV-DL-02：明確 Pair ADD D2 H+L（EV 合格）→ `H120→L90→H130→L95`；原子 SUCCESS。
  - EV-R2：未達 EV 仍可恢復被抑原始 AUTO（對手法可 MANUAL；**不要求**原生雙極）。
  - EV-S1：單點人工異型 ADD：EV＋前錨＋結構合法 → SUCCESS；否則 CONFLICT。
  - EV-PARAM：C01–C04／C08——絕對 OR 相對；`N=20`／`k=2`／`abs_thr=0.08`／`≥`；不足 20 或中位 0 停用相對；無 prev_close 不合格；視窗不含目標日／未來。
  - EV-C05：任何路徑同棒 `AUTO_FILL` → 契約失敗（禁止行為）。
  - EV-C06：無前錨人工雙型拒；前錨變更重排／非法原子拒。
  - EV-PAIR-ATOM：Pair ADD 失敗零提交。
  - EV-B-REG：T06-B 中間棒 Fill／tombstone／Lock／Demote／Pair REMOVE 回歸。
  - EV-C07：非例外 pe05／SF-17 族回歸保留。
- **已移除**：同棒 AUTO_FILL 成功案例。

### T06-C Owner Final Acceptance 紀錄（2026-12-04；追加；Merge 前；歷史）

- 狀態：**FINAL_ACCEPTED**（歷史；見下方 Merge／Closeout）。
- Accepted Product Candidate：`e4255b120ff617b310c8087bcf787de69ce85026`。
- Independent CR：**PASS WITH NOTES**（N2 CLEARED；N1／N3／N4／N5 OPEN／非阻擋）。
- Formal UAT：**PASS**（16 PASS／0 FAIL／1 SKIP；FIXED_MARKET／SYNTHETIC／SKIP 分級保留）。
- Feature CI：Run `47300366387` SUCCESS。
- V05c／VP-005c：**PASS**。
- 母 V05／VP-005：**PENDING**（Undo／CSV 等未完成）。
- 固定行情限制（已接受）：無安靜原生同棒雙型 → R2 固定路徑 SKIP；無 `abs_thr≥0.08` → 絕對 EV＝SYNTHETIC。
- Skip 分層：Clean Clone 原型 SHA skip＝預期；私人 UAT-PF 已核對原型完整性。

### T06-C Merge／Closeout 紀錄（2026-12-04；追加）

- 狀態：**CLOSED**。
- Merge SHA：`ed8b414a3cfe371ecf3431d9bc46c69685180144`；PR #9 MERGED。
- master CI：Run `47310230308` SUCCESS（`headSha`＝Merge SHA）。
- Feature tip（Final Acceptance docs）：`7979179ea8d534254b290269cd2bdb87e44c3f7b`；CI `47310133098` SUCCESS。
- V05c／VP-005c：**PASS**；母 V05／VP-005：**PENDING**。

### T07 D03-T07 Contract Freeze（2026-12-04；docs-only；歷史）

- 狀態：SPEC §6.4 **D03-T07 Frozen**（歷史；其後已實作／UAT／FA）。
- Base master：`27e2e2d…`；Branch：`feature/t07-session-undo`。
- Owner 裁示要點：RECONFIGURE 清人工態重算；RESET 可 Undo 且不清空 stack；整包快照；無 Redo／無 DB。

### T07 Owner Final Acceptance 紀錄（2026-12-04；追加；歷史）

- 狀態：**FINAL_ACCEPTED**（歷史；見下方 Merge／Closeout）。
- Accepted Product Candidate：`3a9a875ae05028e6f6babdecfa4431b8180d7aa5`。
- Independent CR：**PASS WITH NOTES**（N1–N3 CLEARED；N4–N6 OPEN／非阻擋）。
- Formal UAT：**PASS**（16 PASS／0 FAIL／0 SKIP；FIXED_MARKET／SYNTHETIC／PRIVATE_FIXTURE／ENV）。
- Feature CI：Run `47326986778` SUCCESS。
- 私人 Fixture：UAT-PF 已補足 Clean Clone `PRIVATE_FIXTURE_UNAVAILABLE` skip 缺口。
- V06／VP-005d：**PASS**。
- 母 V05／VP-005：**PENDING**。

### T07 Merge／Closeout 紀錄（2026-12-04；追加）

- 狀態：**CLOSED**。
- Merge SHA：`8de6fcb269c712bd64921898569dea21cf6aa666`；PR #10 MERGED。
- master CI：Run `47330528536` SUCCESS（`headSha`＝Merge SHA）。
- Feature tip（Final Acceptance docs）：`8fa336ea77db97a950105bc4d884cd72e1619ec4`；CI `47330436613` SUCCESS。
- V06／VP-005d：**PASS**；母 V05／VP-005：**PENDING**。
- Owner GUI 正式驗收：留待正式 GUI；本輪不製臨時互動工具。
- Closeout tip：見本 Commit 完成後之 master tip（私人 MERGE_CLOSEOUT；不預填自指 SHA）。

### G2.5 Parent Closeout（2026-12-08；追加）

- Base／Closeout tip：`ebae96616ab07833c1dff65e1ebf328c54878b59`；tip CI [`48085711109`](https://github.com/poyu88/stock_analysis/actions/runs/48085711109) **SUCCESS**；Merge CI [`48084368888`](https://github.com/poyu88/stock_analysis/actions/runs/48084368888) **SUCCESS**。
- 母 T13-A：**CLOSED WITH NOTES**（A-1＋A-2＋A-3 均 CLOSED；Notes＝子項 ACCEPTED ICR／UAT Notes）。
- 母 T06：**CLOSED**（子項 CLOSED＋V07-UI PASS）。
- 母 V05／VP-005：**PASS**（V05a／b／c＋V06／V06p＋V07-UI）。
- **維持 PENDING**：VP-011、VP-003／完整 V02、部署／效能（VP-007 部署門檻）。
- 本輪：docs-only；**不** Merge；**不**開始 T10／T13-B。

### T13-A-3 FA／Merge／Closeout（2026-12-08；追加｜歷史）

- Final Acceptance：**ACCEPT WITH NOTES**；V07-UI：**PASS**；T13-A-3：**CLOSED**。
- Accepted Candidate：`5412438…`；PR #15；Formal UAT **PASS WITH NOTES**（ENG 6／6＋OL 4／4）。
- Merge／master CI：見 TDD_STATUS／FA_CLOSEOUT 回填。
- 母項建議（其後 G2.5 已登錄）：T13-A／T06／V05／VP-005；VP-011／VP-003／部署效能 **維持 PENDING**。
- 私人：`20261208_t13a3_formal_uat/FA_CLOSEOUT_T13A3.md`。

### T13-A-3 Formal UAT／ICR（2026-12-08；追加｜歷史）

- Independent CR：**PASS WITH NOTES**＠`5412438…`。
- ENGINEERING：**PASS 6／6**；OWNER_LIVE：**PASS 4／4**。
- 其後 FA **ACCEPT WITH NOTES**（見上節）。
- 公開摘要：`docs/test/UAT_T13A3_V07_UI.md`。

### T13-A-3 Integration（2026-12-08；追加｜工程送審｜歷史）

- 狀態：歷史（其後 ICR＋Formal UAT ENGINEERING）。
- Base：`79c1d5b…`（master tip CI `48035055908` SUCCESS）。
- 產品碼：**未改**；新增 `tests/test_t13a3_v07_ui_same_revision.py`。
- 本機 REGRESSION：404 passed；cover 80.48%；ruff／mypy exit 0。
- 報告：`docs/tasks/T13A3_IMPLEMENTATION_REPORT.md`；公開 UAT 摘要：`UAT_T13A3_V07_UI.md`。

### T13-A-1 Owner FA／Merge／Closeout（2026-12-07；追加）

- 狀態：**T13-A-1 CLOSED**（≠ 母 T13-A／T06／VP／A-2／A-3 PASS）。
- Accepted Candidate：`b675bf2…`；Merge SHA：`7ab28b1…`；PR #13 MERGED；master Merge CI `47857958702` SUCCESS。
- Formal UAT：**PASS WITH NOTES**；FA：**ACCEPT WITH NOTES**；N2／N3／N4／D1 CLEARED；N1／N5／N7 ACCEPTED；STALE Note（非 OWNER_LIVE）。
- CSV 下載功能＠A-1：**PASS**；正式 V07-UI 同 revision：其後 A-3 工程整合送審（見 T13-A-3 節）；瀏覽器 Formal UAT 仍 PENDING。
- A-2／A-3：歷史本 Closeout 時 **NOT_STARTED**（其後 A-2 **CLOSED**；A-3 另節）。

### T13-A Final Contract Freeze（2026-12-05；docs-only；歷史）

- 狀態：**CONTRACT_FROZEN**（歷史；其後 A-1 已實作／UAT／FA／Merge／Closeout）。
- Base：`700b914…`；Preflight／Partial Advisory PASS WITH NOTES（已吸收）。
- Frozen：SPEC §9.1（含 R1／R2／R4／R5）；§9.2（含 P1–P4）。
- 子階段：A-1＝Core＋CSV 下載功能＋UAT-14／N4／N5；A-2＝V06p／VP-005e；A-3＝正式 V07-UI 同 revision。

### T13-A Partial Contract Freeze（2026-12-05；docs-only；歷史）

- 狀態：**CONTRACT_PARTIAL**（歷史；已由 Final Freeze 取代）。
- 其時仍 OPEN：R1／R2／R4／R5、P1–P4。

### T09 D08-T09 Contract Freeze（2026-12-05；docs-only；歷史）

- 狀態：**CONTRACT_FROZEN**（歷史；其後已實作／UAT／FA／Merge／Closeout）。
- Owner 裁示：保留 Effective 結構序；僅完整 ZZ Effective；檔名／ExportResult／精度；同棒雙極兩序必要。

### T09 Owner Final Acceptance／Merge／Closeout（2026-12-05；追加）

- 狀態：**CLOSED**。
- Accepted Candidate：`3a10b834…`；Merge SHA：`bc33502…`；PR #12 MERGED。
- Candidate CI：`47462771512` SUCCESS；master Merge CI：`47464890368` SUCCESS。
- ICR：**PASS WITH NOTES**（N1 ACCEPTED；N2 CLEARED＠Closeout；N3 ACCEPTED／≠ auto-assert 已修復）。
- Formal UAT：**PASS** 14／0／0（FIXED_MARKET＋分級合成）。
- V07 工廠子集：**PASS**；完整 V07／母 VP-005／VP-011／完整 V02／VP-003：**PENDING**；瀏覽器下載＠T13-A。

### 測試與固定行情產物品質指引（跨任務；非新門檻）

1. **關鍵演算法 Golden Case**：優先對完整輸出集合做 exact-set 斷言（同時捕捉誤判、漏判、重複與非預期多餘輸出）；子集斷言可作輔助，但不宜作為唯一集合完整性證明。既有已正式受驗測試不因本指引自動重寫。
2. **固定行情驗收產物**：應含完整 `MarketSnapshot` 契約欄位，或保存可信、完整、可重現之重建資訊（來源 Snapshot ID／路徑／SHA、缺欄、重建值與規範依據）。禁止未記錄地假設契約欄位；禁止修改原始私人來源證據。

## 3. 毛額公式單元檢查（明確標示人工推導，不是實際交易）

以下僅說明已在原型存在的移動平均成本公式；D01 尚未核准，不得據此宣稱正式財務對帳完成。假設零期初且不含費稅：

| 順序 | 操作 | 股數 | 剩餘成本 | 收盤 | 預期未實現損益 |
|---|---|---:|---:|---:|---:|
| 1 | 買 100 股 @100 | 100 | 10000 | 110 | 1000 |
| 2 | 買 100 股 @120 | 200 | 22000 | 115 | 1000 |
| 3 | 賣 50 股 @130 | 150 | 16500 | 100 | -1500 |
| 4 | 賣 150 股 @105 | 0 | 0 | 105 | 0 |

這是公式示意，不是券商交易、golden dataset 或已執行結果；超賣應拒絕並無新結果，不能以 0 損益掩蓋錯誤。測試預期須獨立於受測函式計算，不可從實際輸出反推預期。

## 4. 正式品質檢查（母版，逐項記錄）
```powershell
uv sync --locked --dev
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked mypy
uv run --locked pytest
```
pytest 依 pyproject.toml 包含 app branch coverage 80%；不得降低範圍或門檻。局部 pytest 用於 RED/GREEN，不替代完整 regression；若全域 coverage 阻礙局部診斷，記錄工具原始結果，不把診斷當正式驗收。每個命令各記 Command、Exit Code、Summary、Status、Evidence；TDD_STATUS 只追加真實執行結果。CI 以 YAML 及對應 SHA 實際 jobs 為準。

## 5. 工程驗收四態與角色
依 Integrity：PASS（有效執行且符合）；FAIL（已有效驗證且不符合）；PENDING（缺規則、可信資料、環境、授權或有效結果）；N/A（有書面不適用依據）。任務進度、工具原生 NOT_RUN/BLOCKED、CR 三態、Backlog 狀態皆非此四態。必要驗證 PENDING 或 FAIL 時不得宣稱全部完成；不設 VALIDATION_PASS 或 Overall 聚合器。缺口寫 VERIFICATION_PENDING，已證實 FAIL 不可降級或覆寫。獨立 CR 由非實作 Agent 執行；UAT 由 Owner 或其授權者裁決；本機全綠不代替兩者或 CI。合成資料僅用於核准契約單元測試，獨立推導預期，不以 SUT 自身輸出當唯一 oracle。

## 6. 隔離與證據
日常 TDD 使用 tmp_path 或隔離工作區；真實資料 UAT 使用 `data/uat/stock_analysis/` 與 `output/uat_stock_analysis/`，正式或敏感驗收優先 clean clone 或適當隔離。檢查外部路徑、環境變數、venv、私人測資與輸出；clone/worktree 非 OS 沙箱。不直接操作正式資料。Owner 指定唯一 Backup Root／Temp Root；長期保存 CR/RCA、證據、SHA-256、索引，不備份可重建環境；無授權不建立根目錄、不刪除來源、不覆寫證據。
