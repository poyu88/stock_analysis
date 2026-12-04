# T08｜K 線與高低點繪圖

- 狀態：**CONTRACT_FROZEN**（SPEC §8.1；**實作／依賴安裝另授**；≠ V02 PASS）
- 對應需求：FR-02/03/04
- 前置依賴：T02（CLOSED）
- 驗收矩陣：V02（圖表工廠；瀏覽器行為屬 T13-A／V14）
- 契約：SPEC §8.1（D08-T08）；Base master：`af1e29ce9743a72cf45ebd4ae5868e814a08dfd0`
- 決策：圖層＝ZZ AUTO＋ZZ Effective＋LE 唯讀；樣式區分 AUTO／MANUAL／AUTO_FILL／PROVISIONAL；真實 OHLC 價；Click Customdata 最小欄位已凍結

## 輸入格式
`MarketSnapshot`、ZZ Effective（`pivots`）、可選 ZZ AUTO／LE overlay、可選 `indicators`、可選 `click_context`。欄位定義以 `../spec/SPEC.md` §8.1 為準，缺欄或未核准的政策不得自行補造。

## 輸出格式
Plotly `Figure`；成功與錯誤採明確契約，保留可追溯版本及必要欄位；可點擊 trace 嵌入 Frozen customdata。

## 實作範圍
製作 K 線、必要圖層、真實價格 hover、交易日軸、紅漲綠跌、點擊識別 customdata 及 uirevision。公開介面維持 `build_kline_figure(snapshot, pivots, indicators=None)`；允許最小 keyword-only overlay／context 參數。

## 驗收條件
trace OHLC 和 snapshot 一致；ZZ AUTO／Effective／LE 可區分；AUTO／MANUAL／AUTO_FILL／PROVISIONAL 樣式可辨；點位價不使用偏移值當資料；customdata 含 target／session_id／revision／snapshot_id／date／bar_idx 及適用時 series_id／pivot_id／pivot_type；空態、縮放 identity 正確。

## 依賴及禁止事項
先核對前置任務實際證據與授權；不讀網路、不在圖內計算點位／不呼叫 `apply_edit`；不重開 T06／T07；不提前 T13／T10–T12／P1；**不得**在未授權時新增 Plotly 依賴。實際瀏覽器行為於 T13-A。

## 品質及交接
- 開工：讀 AGENTS.md、PRD、SPEC、Workflow、Coding Standards、TDD、Integrity、Pending 及相關任務；核對 repo、branch、HEAD、工作樹及 Owner 授權，不擴大範圍。
- TDD：依核准契約記錄 RED → GREEN → REFACTOR → REGRESSION；既有原型特徵化不是當次 RED。測試預期獨立於 SUT；合成資料清楚標記、不得冒充真實 UAT。
- 正式工具：依 [VALIDATION_PLAN](../test/VALIDATION_PLAN.md) 逐項執行 locked Ruff lint、format check、strict Mypy、pytest＋80% app branch coverage；記錄實際命令、exit code、摘要、證據與工程四態。
- 初始驗收：PENDING（Frozen ≠ PASS）。缺條件登記 [VERIFICATION_PENDING](../VERIFICATION_PENDING.md)，寫明 Reason、Evidence、Next Action；已證實 FAIL 保留。更新 TDD_STATUS 及交接；自檢非 Independent CR。
- Commit／Push／PR／Merge／Tag 各自授權；禁止 Force Push、擅自啟動 DEFERRED、降低品質門檻、讀寫正式資料或建 Overall 聚合器。
