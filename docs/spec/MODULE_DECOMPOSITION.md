# 02｜模組拆解（Module Decomposition）

依 [PRD](../prd/PRD.md) 需求與使用流程拆解；每個模組都有可獨立檢查的輸入輸出。模組名稱是建議，尚未建立程式檔。

## 1. 樹狀結構

```text
Stock Analysis Application
├── M01 共用資料契約與設定
├── M02 行情服務
│   ├── Provider (yfinance adapter)
│   └── Normalizer / Validator / Snapshot
├── M03 指標與自動高低點
│   ├── Indicators (MA/HV/Signals)
│   ├── Local Extrema (window)
│   └── ZigZag (reversal threshold)
├── M04 點位編輯與狀態
│   ├── Manual commands (add/remove)
│   ├── Alternation / smart fill / hybrid override
│   └── Session / revision / undo
├── M05 波段統計
├── M06 交易與期初持倉
├── M07 未實現損益引擎
├── M08 圖表工廠
│   ├── Candlestick / pivots / indicators
│   ├── PnL chart / benchmark
│   └── Wave scatter
├── M09 匯出 (pivots / waves)
└── M10 Dash 應用與整合
    ├── Layout / callbacks / hotkeys
    └── Application service / error feedback
```

## 2. 模組責任、契約與獨立驗證

| 模組 | 輸入 | 輸出 | 上游依賴 | 獨立驗證 |
|---|---|---|---|---|
| M01 | 外部參數、欄位值 | Query、Bar、Pivot、Trade、Session、錯誤型別 | 無 | schema、型別、界線、空集合 |
| M02 | Query、行情 provider、可注入交易日驗證 | MarketSnapshot、標準 OHLC、有效交易 Bars | M01 | 單/多層欄位、重複日期、無效 OHLC、網路失敗、已確認非交易日排除 |
| M03a | snapshot、MA/HV 參數 | Indicators | M01 | rolling 視窗、NaN、公式、交叉 |
| M03b | snapshot、window | PivotSet | M01 | 確認日、等值、短資料、邊界 |
| M03c | snapshot、threshold | PivotSet | M01 | 反轉、初始化索引、暫定、日內不確定性 |
| M04 | snapshot、PivotSet、EditCommand、Session | EditResult、候選／committed Session 或 Conflict／Error | M01、M03 | 新增、刪除、補點、禁止復活、undo、拒絕原子性；**T06-A** 核心增刪＋tombstone；**T06-B** Unified Smart Fill／AUTO_FILL（SPEC §6.2）；**T06-C** EV／結構序／禁同棒 AUTO_FILL／Pair ADD（SPEC §6.3；CLOSED／V05c PASS）；**T07** Commit／UNDO／RESET／RECONFIGURE／session_id／≤30（SPEC §6.4；CLOSED／V06 PASS；Merge `8de6fcb…`）；ZigZag 主編、LE 唯讀 |
| M05 | 有效且交替的 ZigZag PivotSet | WaveTable | M01 | 價差、方向、K棒數、比例、空表 |
| M06 | 交易 CSV、期初持倉、snapshot 日期 | TradeBatch、OpeningPosition、錯誤報告 | M01 | 股數、缺欄、日期、順序、重複與跨股票 |
| M07 | snapshot、TradeBatch、OpeningPosition、CostPolicy | PnlSeries 或未可計算原因 | M01、M06 契約 | 部分賣出、清倉、超賣、期初缺漏、精度 |
| M08 | snapshot、有效點位、Indicators/Waves/PnlSeries | Plotly Figure | M01（消費輸出契約） | trace 值、日期、顏色、空態、revision；**T08／SPEC §8.1**：ZZ AUTO／Effective／LE 圖層、source／status 樣式、真實價、Click Customdata（不呼叫編輯引擎） |
| M09 | committed Session（ZZ Effective） | `ExportResult`（csv_bytes／filename／session_id／revision／row_count） | M01（消費輸出契約） | 固定 15 欄、BOM、結構序保留（禁重排）、空表標頭；**T09／SPEC §8.2／V07** 工廠；波段 CSV＠T14；瀏覽器下載同 revision＠T13-A |
| M10 | UI event、session、各 service | Dash layout、view model、狀態／下載；**Checkpoint**（D05-T13A／SPEC §9.2） | M01–M09 對應功能 | 事件序列、快捷鍵（§9.1）、股票切換、錯誤、下載；**T13-A** 建立單一 `create_app` 極點路徑（A-1 Core／A-2 Persistence／A-3 整合）；**T13-B** 同 app 擴充交易／PnL；Persistence 由 Application 協調、重用 M04／§6.4 workspace，不第二引擎、不以 CSV 充 Session 備份 |

M05、M07、M08、M09 不必依賴實際下載器；以明確契約輸入即可測試，避免把網路連線作為核心測試前提。

## 3. 依賴圖（資料流，而非 Python import 圖）

```mermaid
flowchart TD
    A[行情查詢] --> B[行情標準化與快照]
    B --> C[局部極值 / ZigZag]
    B --> D[技術指標]
    C --> E[點位編輯 / Session]
    B --> E
    E --> F[波段統計]
    E --> G[點位 CSV]
    F --> H[波段 CSV]
    I[交易 CSV / 期初持倉] --> J[交易驗證]
    B --> K[未實現損益]
    J --> K
    B --> L[圖表工廠]
    E --> L
    D --> L
    F --> L
    K --> L
    L --> M[Dash UI]
    G --> M
    H --> M
```

禁止逆向依賴：domain 不 import Dash/yfinance/Plotly；演算法不讀寫瀏覽器狀態；圖表不自行計算財務；匯出不重新向網路抓價；點位資料流不得寫入交易資料流。只有 application 層協調工作流程。

實作依 SPEC 及實際需求逐項建立於 `src/app`；本表不是預建框架的授權。
