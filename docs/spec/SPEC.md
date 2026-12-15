# SPEC｜股票分析技術規格（v0.2.0-draft）

## 1. 架構選擇

保留原型的 Python、pandas、NumPy、SciPy、yfinance、Plotly、Dash。採分層架構 + 小型 provider 介面 + 純函式；不引入微服務或正式資料庫。Python 3.11、uv、hatchling；沿用母版 `src/app` 可安裝套件及 `import app`。業務依賴由 T01 實測並經授權更新 pyproject.toml／uv.lock；不預填未核實版本。Ruff、Mypy strict、pytest 及 branch coverage 80% 為正式基準。單一 `create_app()`，啟動與 import 分離。

```text
stock_analysis/
├── pyproject.toml
├── src/app/
│   ├── domain/       # models.py, errors.py, contracts.py
│   ├── market/       # provider.py, yahoo.py, normalize.py
│   ├── analytics/    # indicators.py, extrema.py, zigzag.py, waves.py
│   ├── editing/      # commands.py, reconcile.py, session.py
│   ├── portfolio/    # trades.py, cost_policy.py, unrealized.py
│   ├── visualization/ # kline.py, pnl.py, scatter.py
│   ├── exporting/    # pivots_csv.py, waves_csv.py
│   ├── application/  # services.py, view_model.py
│   ├── ui/           # layout.py, callbacks.py, assets/hotkeys.js
│   └── __main__.py
├── tests/           # test_*.py；support/ 嚴格型別；分層子目錄按需求建立
├── hooks/           # 母版 L3 輔助，不新增框架
├── docs/{prd,spec,test,audit,tasks}/
├── input/           # 私有來源原型保留於 gitignore 範圍，不執行
├── data/            # 資料；UAT 使用 data/uat/<主題>/
└── output/          # 匯出；UAT 使用 output/uat_<主題>/
```

## 2. 資料契約（草案）

資料表可用 DataFrame，邊界使用 dataclass/typed model 驗證，轉 JSON 時將 NaN 轉 null。日期用 ISO YYYY-MM-DD（交易所本地日），價格欄原始值不可乘圖形偏移。空表亦保留固定 schema。

| 型別 | 欄位與限制 |
|---|---|
| MarketQuery | ticker, period, interval=1d, auto_adjust=false |
| MarketSnapshot | snapshot_id, ticker, exchange_tz, currency, provider, fetched_at(UTC), actual_start/end, adjustment_mode, bars, quality_flags；ID 由行情內容與查詢口徑識別 |
| Bar | date, bar_idx(0起連續**有效交易 K 棒**列序；休市／週末不佔索引), open, high, low, close, volume?(原型部分省略)；OHLC 有限正值且 low<=open/close<=high |
| AnalysisConfig | method=LOCAL_EXTREMA/ZIGZAG/HYBRID, window 或 threshold(內部 0.05，UI 5%), override_ranges, algorithm_version |
| Pivot | pivot_id, ticker, snapshot_id, series_id, date, bar_idx, type=HIGH/LOW, price, source=AUTO/MANUAL/AUTO_FILL/LOCAL_OVERRIDE, status=CONFIRMED/PROVISIONAL/MANUAL, confirmed_at_date(nullable), window(nullable), threshold(nullable), algorithm_version |
| EditCommand | command_id, expected_revision, series_id, operation=ADD/REMOVE/PAIR_ADD/LOCK/UNLOCK/DEMOTE/UNDO/RESET/RECONFIGURE, date 或 pivot_id, type(ADD), timestamp；可含 pair／allow_fill 等已核准欄位；不得自行傳成交價 |
| Session | session_id, active_query, snapshot_id, config, auto_pivots, edit_events/tombstones, effective_pivots, unlocked_keys/locked_keys/fill_eligibility, history（見 §6.4；**不得**巢狀 undo 堆疊）, revision（單調遞增）, optional trade_batch_id；互不共享使用者可變狀態；換股／換區間／重載＝新 session_id |
| Trade | trade_id, ticker, trade_date, sequence 或可信成交時間, side=BUY/SELL, shares(正整數股), price(正 Decimal), fee?(Decimal), tax?(Decimal), currency=TWD, source_row_id |
| OpeningPosition | ticker, as_of(首根交易日前的持倉截止), shares>=0, total_cost>=0, cost_method, provenance；零持倉也須明確聲明或由完整流水證明 |
| CostPolicy | policy_id, method, fee_mode, corporate_action_policy, currency, rounding_display；未核准不可標示正式損益 |
| PnlRow | date, ticker, shares, average_cost(nullable 若無持股), remaining_cost, close, market_value, unrealized_pnl, policy_id, calculation_status |
| WaveRow | series_id, start/end pivot_id, start/end date, prices, direction, price_change, change_pct, bars, retrace_pct(nullable), status |

序列 ID 包含股票、分析方法及參數設定；單次 snapshot/revision 內 pivot_id 唯一。跨重抓不盲目沿用 bar_idx 或 ID；人工覆寫以股票、方法／序列、日期與類型的語意鍵匹配，須檢查新資料是否有效。

## 3. 建議服務介面（示意，非已實作）

```python
fetch_snapshot(query, provider) -> MarketSnapshot
detect_local_extrema(snapshot, window) -> PivotSet
detect_zigzag(snapshot, threshold) -> PivotSet
apply_edit(session, command, snapshot) -> EditResult
build_waves(pivots) -> WaveTable
validate_trades(rows, snapshot, opening) -> TradeBatch
calculate_unrealized(snapshot, trade_batch, opening, policy) -> PnlSeries
build_kline_figure(snapshot, pivots, indicators=None) -> Figure
build_pnl_figure(snapshot, pnl) -> Figure
export_pivots_csv(committed_session) -> ExportResult  # 契約見 §8.2（D08-T09 Frozen）
```

失敗回傳結構化錯誤（code、message、affected rows、是否可重試）；不以全零或空白假裝成功。舊 committed session 在查詢失敗時保留，畫面顯示載入失敗及目前股票；只以 active_query 標記圖表與匯出。

## 4. 行情與指標

- provider adapter 使用 `auto_adjust=False` 與指定 interval；處理單層與 MultiIndex 欄位、正確選取 ticker，不盲目丟棄層級。檢查欄位、日期、排序、重複及 OHLC 範圍。資料不完整不自行填造 K 棒。
- **有效交易 K 棒（D08）**：僅納入經可信交易日來源確認可交易之日；週末、國定假日、補假、颱風臨時休市及其他正式休市不得形成有效 Bars。排除須可追溯（quality flag 如 `NON_TRADING_BAR_EXCLUDED` + 排除報告），不得靜默刪除。不得只以星期幾、Volume=0 或 OHLC 相同作為唯一排除依據。個股停牌／零成交 ≠ 市場休市。
- **分析就緒入口**：`MarketDataProvider.fetch_snapshot(..., purpose="analysis")`（預設）**必須**注入可信 `session_calendar`；成功後標記 `SESSION_VALIDATED`。無 calendar／涵蓋不足／日期 UNKNOWN 時不得回傳可被誤認為分析就緒的行情。`purpose="diagnostic"` 可保留未驗證原始 bars，但必須標記 `DIAGNOSTIC_ONLY`／`SESSION_UNVALIDATED`，下游應呼叫 `require_analysis_ready_snapshot` 拒絕誤用。`GAP_UNKNOWN` 在未證明日曆完整前仍可保留。長期交易所日曆自動更新屬 VP-028；本輪以可注入之官方交易日集合（`CoveredTradingDaysCalendar`／`calendar_from_official_trading_days`）作為分析就緒最小可用來源。
- `bar_idx`：僅對最終有效 Bars 自 0 連續編號；波段索引距離使用 `end_bar_idx - start_bar_idx`（若需含端點總數須另於欄位 SPEC 定義）。
- MA5/MA20 為收盤簡單移動平均（以**有效 K 棒序列**計數）；Log_Return=ln(Close_t/Close_t-1)，HV20=最近20筆 log return 的樣本標準差（ddof=1）×sqrt(252)。預熱不足保留 null。黃金／死亡交叉沿用原型，但只是訊號。
- ^TWII 顯示其真實 OHLC，以個股交易日對齊，無資料位置留空。禁止以 ffill 合成大盤 K 棒（原型 L135）。

## 5. 局部極值與 ZigZag

- Local Extrema：完整左右各 n 根才可確認；High >= 全視窗 High 或 Low <= 全視窗 Low（來源使用 >=/<=），等價平台如何呈現列 D02；建議保留所有等值候選並標示，不強制交替。尾端可選不顯示或暫定；首端無完整左窗不標為已確認。確認日為右側第 n 根交易日。
- ZigZag：上升趨勢追蹤最高 High，跌至 peak*(1-p) 確認高點；下降趨勢追蹤最低 Low，升至 trough*(1+p) 確認低點。維護分離 high_idx/low_idx 避免初始化錯配。空資料與單根回傳明確空／未確認結果。
- 同 K 棒同時創新極值及觸發反轉：OHLC 無法知道先後；建議延續原型分支優先採創新極值、記錄 ambiguity flag，不宣稱日內順序；此規則需核准（D02）。確認點不回填為當時已知交易訊號。末點若無反轉確認，status=PROVISIONAL。
- HYBRID：主幹及區間局部門檻分離；區間採含起迄、依交易日切片，維持原始 bar_idx。建議重疊區間拒絕、少於三根拒絕、不無聲刪主幹；合併後執行一致性檢核。屬 P1。

### 5.1 D02-T04 Local Extrema 核准附記（2026-11-30；不改寫上列歷史草案原文）

Owner 核准固定視窗局部極值（T04／FR-03／V03）行為如下；**不以**原型 `scipy.signal.argrelextrema` 為正式契約或唯一 Oracle（Preflight 對 scipy 預設 `mode='clip'` 邊界描述有誤，正式邊界以本節為準）：

1. **Window（D02-T04-1）**：API 接受任意合法正整數 `window=n`；UI 預設選項 5／10／20／60。`n`＝左右各 n 根**有效 K 棒**；完整比較跨度 `2n+1`。不同 window 獨立計算，不得合併。沿用 D08 analysis-ready Snapshot。
2. **比較與同價（D02-T04-2／3）**：HIGH 用 `Bar.high` 且 `>=`；LOW 用 `Bar.low` 且 `<=`。連續平台與非連續同價凡符合視窗條件皆保留；不強制 HIGH／LOW 交替；不套用 ZigZag 篩選。
3. **邊界與狀態（D02-T04-4／5）**：左側不足 n → 不產候選。左側完整、右側不足 n → 若對**目前可取得**之左右鄰居皆符合比較，則 `PROVISIONAL` 且 `confirmed_at_date=null`。左右皆完整且符合 → `CONFIRMED`，`confirmed_at_date=bars[i+n].date`（有效棒日期，非執行日）。新 Snapshot 重算：可維持暫定／轉確認／消失；本階段不建跨 Snapshot 狀態機。
4. **空／短序列（D02-T04-6）**：合法 Snapshot 若無候選 → 空 PivotSet（`tuple[Pivot, ...]`）。`len < 2n+1` 仍可能有 PROVISIONAL（左窗完整即可）。無效／未驗證 Snapshot 與非法 AnalysisConfig 依既有錯誤契約；不放寬 D08。
5. **ID／排序／去重（D02-T04-7／8）**：同 Snapshot＋Config＋algorithm_version 重跑結果與 ID／排序必須一致。同棒可同時 HIGH＋LOW（兩筆）；同棒同型不重複；不同 window 獨立。排序鍵：`(bar_idx asc, type HIGH before LOW)`。
6. **ID 最小設計（T04）**：`series_id = {ticker}|LOCAL_EXTREMA|w{window}|{algorithm_version}`；`pivot_id = {snapshot_id}|{series_id}|{bar_idx}|{HIGH|LOW}`；實作常數 `ALGORITHM_VERSION = local-extrema-v1`。跨 Snapshot 延續／人工編輯／Undo 識別留待後續任務。
7. **algorithm_version 一致性（OR-T04-N3）**：`detect_local_extrema` **必須**要求 `config.algorithm_version == ALGORITHM_VERSION`；不符則 `DomainError(code=INVALID_VALUE, affected=("algorithm_version",))`，不得以錯誤版本字串標記 v1 輸出。`AnalysisConfig.algorithm_version` 仍為非空字串契約；版本語意由各演算法入口核對，不另建通用版本框架。
8. **實作約束**：純 Python 序列比較；不新增 scipy／其他第三方依賴；公開介面 `detect_local_extrema(snapshot, config) -> PivotSet`（`PivotSet = tuple[Pivot, ...]`）。`local_extrema_pivot_id` 為模組內部／測試輔助，**不**納入 `app.analytics` 套件 `__all__`（OR-T04-N2）。

### 5.2 D02-T05 ZigZag 核准附記（2026-11-30；不改寫上列歷史草案原文）

Owner 核准 ZigZag（T05／FR-04／V04）行為如下；**不以**原型 `calculate_zigzag` 為正式契約或唯一 Oracle。與 Local Extrema 為**獨立**分析序列，不得以 T04 輸出作為必要前置篩選。公開介面以本節為準：`detect_zigzag(snapshot, config) -> PivotSet`（§3 歷史示意之 `threshold` 參數形式不再生效）。

1. **門檻與精度（D02-T05-1）**：沿用 `AnalysisConfig.threshold` 內部 `Decimal` 比例（0.005–0.30；0.05＝5%；**未**另設有效位數上限）。比較優先 `Decimal(str(price))` 與既有 `Decimal` threshold；運算採**足以保留運算元差異**之 local Decimal precision（隨運算元位數成長，非單靠固定 prec 捨入）；**不**使用任意 epsilon；**不**修改 Bar／Pivot 的 float 儲存契約。`series_id` threshold token 以係數尾零剝除做數值等價正規化（`0.05`≡`0.0500`），**不得**因固定 normalize 精度使**不相等**之合法 Decimal 撞名。`Bar` 既有契約已要求 OHLC 為有限**正**值，足以支援百分比門檻；零價／負價不得進入合法 Bar（不放寬）。**用語（OR-T05-N2；不改行為）**須區分：
   - **中立態向上方向成立**：`High >= trough × (1 ＋ threshold)` → 確認先前候選 LOW，進入 `UP`。
   - **中立態向下方向成立**：`Low <= peak × (1 − threshold)` → 確認先前候選 HIGH，進入 `DOWN`。
   - **`UP` 之向下反轉（結束上升波段）**：`Low <= peak × (1 − threshold)` → 確認候選 HIGH，進入 `DOWN`。
   - **`DOWN` 之向上反轉（結束下降波段）**：`High >= trough × (1 ＋ threshold)` → 確認候選 LOW，進入 `UP`。
   - 恰好等於門檻即成立。避免「上升反轉」等易混淆用語。
2. **狀態機與分離索引（D02-T05-2／3）**：狀態 `NEUTRAL`／`UP`／`DOWN`。第 0 根有效棒只初始化分離的 `high_idx`／`low_idx` 與候選價，不直接確認方向。價格、日期、`bar_idx` 必須來自同一根棒。中立態依上列方向成立條件建方向；未達則更新候選並保持 `NEUTRAL`。第一個 Pivot **可以**位於 bar0。單調行情若已建立方向：須同時有初始 `CONFIRMED` 與末端 `PROVISIONAL`。全程未建立方向→空 `PivotSet`。
3. **同價（D02-T05-4）**：僅嚴格創新高（`>`）／創新低（`<`）才移動候選端點；同價保留最早位置。**不得**沿用 T04 等價平台全保留政策。
4. **同棒歧義（D02-T05-5）**：已定方向採 **S1 極值優先**：`UP` 若創新高則只更新候選 HIGH，同棒不再判向下反轉；未創新高才查向下反轉。`DOWN` 完全對稱（創新低則不同棒判向上反轉）。每根有效棒至多一次狀態轉移。中立態歧義：（a）同棒同時符合向上／向下方向成立→暫不建方向，只更新中立候選；（b）方向成立之同棒亦創出該方向起始端新極值（例：達向上方向成立但同時創新低）→暫緩建方向；（c）其餘單一且無上述歧義之方向成立→確認先前候選為第一個 `CONFIRMED`，並以當前棒建立新方向候選。不宣稱日內 High／Low 順序；不用未來棒推定當日路徑。單一 ZigZag 序列須高低交替、`bar_idx` 嚴格遞增；同棒不得同時輸出 HIGH 與 LOW。
5. **確認與暫定（D02-T05-6）**：`CONFIRMED.confirmed_at_date`＝方向成立或反轉條件成立之**有效棒日期**（非極值日、非執行日）。方向建立後，序列結束之當前候選端點為 `PROVISIONAL`（`confirmed_at_date=null`）。新 Snapshot **整段重算**；在原行情未修訂之前綴下，已確認點之位置／價格／類型／確認日應一致，末端暫定可更新或轉確認。本輪不建跨 Snapshot 狀態機；不要求跨 Snapshot `pivot_id` 相同。
6. **Ambiguity（D02-T05-7）**：§5 歷史草案「記錄 ambiguity flag」為**建議性**設計用語，**不是** Pivot 必要輸出欄位契約。P0 **不**擴充 Pivot schema；歧義處理以本節演算法契約為準。不得將演算法歧義冒充行情 `quality_flags`。
7. **API／ID／版本（D02-T05-8／OR-T05-N3）**：`detect_zigzag(snapshot, config) -> PivotSet`。ZigZag 模組常數 `ALGORITHM_VERSION = "zigzag-v1"`（套件公開別名 `ZIGZAG_ALGORITHM_VERSION`）；`config.algorithm_version` 必須相符否則 `DomainError(INVALID_VALUE)`。套件層既有 `ALGORITHM_VERSION` **維持** T04 相容語意（＝`local-extrema-v1`／`LOCAL_EXTREMA_ALGORITHM_VERSION`），**不得**解讀為通用／ZigZag 版本；各演算法自其模組或明確別名取得版本，不另建通用版本框架。`series_id = {ticker}|ZIGZAG|t{normalized_threshold}|{algorithm_version}`；數值等價 threshold（如 `Decimal("0.05")` 與 `Decimal("0.0500")`）須同一識別；相異合法 threshold 不得撞名。`pivot_id = {snapshot_id}|{series_id}|{bar_idx}|{HIGH|LOW}`。輸出依狀態機產生之 `bar_idx` 遞增順序；不得事後排序掩蓋非法波段順序。
8. **空資料與錯誤（D02-T05-9）**：合法空 Snapshot、單棒、全程未建方向→空 `PivotSet`。非 analysis-ready、非法 method／threshold／`algorithm_version`→既有 `DomainError`＋D08 防護。不修改已結案行情清理規則。
9. **實作約束**：純 Python O(n) 狀態機；不新增第三方依賴；不呼叫 Local Extrema 作為前置。

## 6. 點位編輯、衝突與復原

1. UI 明確選擇序列及模式；點擊日期從該 snapshot 讀 High/Low。點擊感應 trace 只傳識別資訊，不當成價格來源。
2. 以 immutable auto set + manual event log + tombstone 派生有效點位；删除僅作用目標序列與點位，禁止同一語意鍵於自動補點時復活。Local Extrema 可同日 HIGH/LOW；ZigZag 單序列一日最多一點（同日衝突須明示替換）。
3. ZigZag 必須高低交替；兩相鄰同型點之間可從嚴格中間交易日取反向極值（同價建議取最早交易日），補點標記 AUTO_FILL；不得取已刪點。無合法中間點、兩個手動點衝突、或相反型點價格方向不合理時，拒絕或提示使用者確認調整，保留原 committed state。不得靜默丟棄人工點。這是擬議的安全改進，非原型現有行為（D03）。
4. 調整門檻時重新生成 auto set；對既有手動事件提供保留／重設選擇（建議保留並檢核；無法匹配列衝突）；不可靜默清空。更換股票／區間先提示未匯出變更。undo 恢復整個 revision（含 config、事件與補點），不只 pivot list。
5. 使用 expected_revision 防止過期 click 重覆套用；變更成功後 graph/table/export 一律使用新 revision；無效操作不推入歷史。P0 使用本機單頁 session；重新整理可能丟失，須提示並提供匯出；長期保存列 P2。

### 6.1 D03-T06-A Core Pivot Editing 核准附記（2026-12-01；不改寫上列歷史草案原文）

Owner 核准 T06-A（FR-05 子集／V05a）如下；**D03 整體尚未完成**（B／C 子集另授）。不以原型 Dash 點擊／補點為唯一 Oracle。公開介面：`apply_edit(session, command, snapshot) -> EditResult`。

1. **主輔（R1 方案 B）**：ZigZag＝主波段分析＋人工編輯序列；Local Extrema＝唯讀輔助參考。對 LE `series_id` 的編輯命令 → 明確 `ERROR`／不可改狀態。採納 LE 候選＝對 ZigZag 主序列的 ADD（價取真實 H/L）；不改 LE 原始 AUTO 集合。不合併兩套 AUTO；不建兩套編輯引擎。T06-A **不做** UI／點擊／一鍵採用。
2. **EditResult（最小）**：`status ∈ {SUCCESS, NO_OP, CONFLICT, ERROR}`；欄位對齊 `DomainError`（`code`／`message`／`affected`）；`SUCCESS` 回傳不可變候選 `Session`（`revision+1`）；失敗／NO_OP 不回傳可提交候選、不推進 revision。正式 history 提交屬 T07。
3. **支援 operation**：僅 `ADD`／`REMOVE`。`UNDO`／`RESET`／`RECONFIGURE` → `ERROR`（交 T07）。驗證 `expected_revision`；重複成功之 `command_id` → `NO_OP`。
4. **ADD**：價＝該日真實 High／Low；新建點 `source=MANUAL`、`status=MANUAL`、`confirmed_at_date=None`；同日同型既有 `AUTO` → 升級為 MANUAL（其餘 AUTO 欄位語意改寫為上列 MANUAL 規則）；同日同型已是 MANUAL → `NO_OP`。需智慧補點才能維持交替 → `CONFLICT`（`NEEDS_SMART_FILL`；實作屬 T06-B）。同棒已有異型 → `CONFLICT`（實作屬 T06-C）。價向非法或零振幅 → `CONFLICT`。無部分成功。
5. **REMOVE（R5-A；不可整包延後到 B）**：（1）必指定有效 `pivot_id`；（2）刪首／末端且剩餘仍合法 → 允許；（3）刪後同型相鄰／價向非法 → 整次 `CONFLICT`；（4）不靜默淘汰其他點、不找次極值；（5）無目標／錯序列／過期 → 明確結果、不改狀態；（6）合法刪保留事件＋抑制；失敗無成功事件／無 revision／無 tombstone；（7）原始 `auto_pivots` 不變；（8）`AUTO_FILL` 重派／校正／衍生刪 → T06-B。
6. **Tombstone（R6）**：Session-Scoped Deletion Suppression（非永久黑名單）。鍵：`series_id|YYYY-MM-DD|HIGH|LOW`。REMOVE 必帶有效 `pivot_id` 再解析；禁止只刪日期整日。**Edit Events＝主事實**；Tombstones＝由合法 REMOVE 派生之抑制集；Effective＝AUTO＋事件＋抑制派生（T06-A **無**補點）。成功 REMOVE 才寫 tombstone；非法不改；重 ADD 整次成功才解抑制；同輪不得無聲復活。新一輪分析不繼承 MANUAL／FILL／tombstone（T07）。
7. **Effective 順序**：分析有序 `tuple[Pivot, …]`；沿用既有 `pivot_id` 模式。**禁止**以 T04 `(bar_idx, HIGH before LOW)` 重排 effective（同棒雙型結構序預留 T06-C）。
8. **Source／Status**：未編輯 AUTO 保留原 `CONFIRMED`／`PROVISIONAL` 與 `confirmed_at_date`。MANUAL 如上。`AUTO_FILL`（T06-B）：`source=AUTO_FILL`、`status=MANUAL`、`confirmed_at_date=None`。
9. **隔離／不變性**：series／ticker／snapshot／date；stale revision／不支援 op → 明確結果。不修改 `auto_pivots`、OHLC、`MarketSnapshot`。失敗前後 events／tombstones／revision／effective 一致。
10. **實作約束**：`src/app/editing/`（`commands.py`／`reconcile.py`）；不新增第三方依賴；不修改 T04／T05 演算法。

### 6.2 D03-T06-B Smart Pivot Reconciliation 核准附記（2026-12-01；Feature Branch 凍結；≠ 已合併 master 規格發布）

Owner 核准 T06-B（FR-05 子集／V05b）。延續 §6.1 公開介面 `apply_edit`；**不以**原型 Dash 補點為唯一 Oracle。**D03 整體仍未完成**（T06-C 另授）。下列為對 §6.1 **Authorized Contract Evolution**（非靜默放寬）：合法需補點之 ADD／統一 REMOVE 重派可由 CONFLICT 演進為 SUCCESS＋`AUTO_FILL`；直接 REMOVE `AUTO_FILL`、canonical 遭 tombstone、同棒異型等仍 CONFLICT。

1. **Unified Reconciliation**：`Immutable Auto + Candidate Edit Events + Active Tombstones → Base（僅 AUTO／直接 MANUAL；不繼承歷史 AUTO_FILL）→ Smart Fill → 完整序列驗證 → Effective`。ADD／REMOVE 共用同一引擎。
2. **Smart Fill（D03-B02／B06）**：同型相鄰且有嚴格中間棒時，HIGH／HIGH 取真正最低 Low、LOW／LOW 取真正最高 High；同價取最早棒。**先**定 canonical extremum，**再**查有效 Tombstone；遭抑制 → `CONFLICT`／`TOMBSTONE_BLOCKS_FILL`（不改次極值／次同價棒）。不強制原 ZZ threshold。每缺口恰補一點；棒序確定性；一次 derive 全重建；任一缺口失敗 → 整次拒絕（無部分成功）。
3. **AUTO_FILL 欄位**：`source=AUTO_FILL`、`status=MANUAL`、`confirmed_at_date=None`；`pivot_id`＝既有 `{snapshot}|{series}|{bar_idx}|{TYPE}`。每次重派；不進下一次 Base；不自產事件。
4. **Lock 與 REMOVE（D03-B01 Authorized Evolution；2026-12-02）**：Source 與 Lock 分離。預設：`AUTO`／`AUTO_FILL`＝LOCKED；新直接 `MANUAL` 與 Promotion 後 `MANUAL`＝UNLOCKED。`LOCK`／`UNLOCK` 只控制直接 REMOVE 權限，不改 Source／Status／價／日／型／`pivot_id`／Base 身分，不觸發 Smart Fill。LOCKED → `CONFLICT`／`PIVOT_LOCKED`。UNLOCKED 可提出 REMOVE，仍須完整重派驗證。不再依 `AUTO_FILL` Source 一律拒絕所有 REMOVE（歷史碼 `DERIVED_PIVOT_NOT_REMOVABLE` 退役於此閘道）。點位消失後不記憶舊 Lock；同語意鍵再生依來源預設；失敗 REMOVE 保留操作前 Lock；新 Session 不繼承 Lock。
5. **Unified REMOVE（D03-B03）**：對有效（已解鎖）AUTO／AUTO_FILL／MANUAL：候選 REMOVE Event＋Tombstone → 重建 Base → 重派 FILL → 全合法才 SUCCESS。真正極值即被刪點語意鍵 → `CONFLICT`／`REMOVE_REQUIRES_SAME_PIVOT`（≠ 其他歷史 tombstone）。其他位置為 canonical 且無 tombstone 衝突 → 可 SUCCESS；可自然消失之 LOCKED `AUTO_FILL` 不阻止合法重派。首尾合法 REMOVE 維持。不修補異型價向。不因 source 分兩套補點政策。
6. **REMOVE vs Undo（D03-B04）**：成功 REMOVE 留 Tombstone；失敗不提交。不新增 UNDO／DEMOTE 等；正式提交／History／Undo＝T07。
7. **Promotion（D03-B05）**：對有效 AUTO／AUTO_FILL 同鍵 ADD → SUCCESS、`source=MANUAL`、`status=MANUAL`、`confirmed_at_date=None`、ID／價／日／型不變、記 ADD Event、**預設 UNLOCKED**。已直接 MANUAL → `NO_OP`（不改使用者既有 Lock）。Promotion 用途是指定直接人工錨點，**不是**取得 REMOVE 權限；不新增 Promotion 專用 operation／按鈕。
8. **同棒異型前置（OR-N3）**：在候選事件／解 tombstone／重派**前**，若當前 Effective（含 AUTO_FILL）同日已有相反型別 → `CONFLICT`／`SAME_BAR_OPPOSITE_TYPE`。不實作 T06-C。（**Authorized Evolution**：D03-T06-C Frozen 後見 §6.3；實作落地前執行期仍依本項。）
9. **局部子波段／校正（N4）**：保留錨點之 HL／LH 內 ADD＋Fill 可增子波段（四對稱）。端點為 FILL 時可重派為子波段或人工校正（舊 FILL 消失）。不定義「區間內 ADD 必增兩點」；無獨立 Sub-swing Engine。
10. **歷史意圖／Fill Permission（方案 B；Authorized Evolution；2026-12-02）**：Historical Edit Events ≠ Base Suppression ≠ Fill Eligibility。舊 Tombstone 阻擋 ADD 所需 canonical extremum 時 → `CONFLICT`／`TOMBSTONE_BLOCKS_FILL` 並回傳確切被擋極值；未確認保持原狀。Owner 確認後，**同一筆 ADD** 附帶指定 `allow_fill_keys`（語意鍵，非無限制布林）原子執行；成功後該許可在本 Session 可供後續合法重派，但不恢復舊原始 AUTO／已刪直接 MANUAL，不清空無關 Tombstone。新成功 REMOVE 意圖覆寫對應鍵之舊許可。Revision 不一致不得套用舊確認。本輪許可流程僅針對 ADD。
11. **Operation Feedback**：`EditResult` 須含穩定 `status`／`code`／人類可讀 `message`（失敗須明示未生效、原狀不變；成功可含新增／移除／補點數量摘要且依實際前後計算）。建議碼：`PIVOT_LOCKED`、`REMOVE_REQUIRES_SAME_PIVOT`、`TOMBSTONE_BLOCKS_FILL`；其餘既有碼保留。
12. **範圍（D03-B07）**：不新增 MOVE／REPLACE／**通用**批量 API；不立 T06-D；雙直接 MANUAL 極值原子替換限制僅文件化。不改 T04／T05；不提前 T06-C／T07／T16。不修改 Smart Fill 核心選極（維持方案 A／Base Anchor Re-derivation）。
13. **§6.1 追溯**：T06-A 階段性 `NEEDS_SMART_FILL` 拒補點 → B 於合法時 SUCCESS＋FILL；pe08 類「刪除即擋 canonical」仍 CONFLICT（碼演進為 `REMOVE_REQUIRES_SAME_PIVOT`），**不得**改 SUCCESS。
14. **Demotion／Adjacent Manual Pair REMOVE（Authorized Evolution；2026-12-02 R5）**：當兩個相鄰 `source=MANUAL` 因真正極值規則形成單點刪除死結時：（a）`DEMOTE` 僅適用具可核對 Promotion 歷史且 UNLOCKED 的 MANUAL；解除人工錨點後完整重派（可能再生 `AUTO_FILL` 或自然消失）；不寫假 REMOVE tombstone；直接 ADD 的 MANUAL 不可冒充 Demotion。（b）**有限**相鄰兩點 MANUAL 原子 Pair REMOVE（≠ 通用批量）：恰好兩個、Effective 順序相鄰、Source 皆 MANUAL、型別相反、皆 UNLOCKED；僅在單點 `REMOVE_REQUIRES_SAME_PIVOT` 後經確認執行；一次 Base 重派＋Smart Fill；兩目標皆不得重現；失敗全回滾。合法時其他非必要 `AUTO_FILL` 可自然消失。Engine 提供 `preview_remove_alternatives`；GUI 不得自行發明方案。`allow_fill_keys` 僅接受本次必要 blocked keys（OR-R4-01）。

### 6.3 D03-T06-C Exceptional Volatility & Same-Bar（**Frozen** 2026-12-04）

Owner 核准 T06-C（FR-05 子集／V05c）。**D03-T06-C＝Frozen**。不以原型為唯一 Oracle。延續 `apply_edit`；重用 Unified Reconciliation／帝王條款／T06-B **有嚴格中間棒** Smart Fill；**不**新增獨立雙型生命週期管理器。不修改 T04／T05 演算法、原始 AUTO PivotSet、OHLC、`MarketSnapshot`。現行 T05 ZigZag **同棒單型**維持不變。

對 §6.1／§6.2 之 **Authorized Contract Evolution**（實作落地後生效；本節 Frozen ≠ 實作授權 ≠ V05c／VP-005c PASS）：合法人工新建同棒雙型（單點異型 ADD 或 Explicit Same-Bar Pair ADD）於通過 EV 與完整驗證時可 SUCCESS；§6.2 項 8「同棒異型一律 CONFLICT／不實作 T06-C」由本節取代。非例外路徑、無中間棒同型衝突、禁同棒 AUTO_FILL、T06-B 中間棒選極等維持。

#### 6.3.1 產品規則（已核准）

1. **EV 定位**：Exceptional Volatility（EV）**僅**為「人工建立**新**同棒雙型」的資格門檻，抑制隨意新增；**不是**極點偵測或演算法反轉條件。達門檻 **≠** 必須產生同棒雙極。未達門檻 **不得**否決演算法原生同棒雙極。**禁止**將 EV 作為全域序列合法性驗證條件。
2. **R2 恢復原始 AUTO**：重 ADD 解抑制、恢復**曾屬原始 AUTO** 之同型語意鍵 → **免 EV**，即使同棒另一極為 MANUAL。**不**新增反規避機制。從未屬於原始 AUTO 的人工異型再 ADD → **仍適用 EV**。
3. **C05 — 禁止同棒 AUTO_FILL**：即使符合 EV，**不得**自動建立同棒 `AUTO_FILL`（含任何人工操作觸發之自動補點）。無嚴格中間棒之同型相鄰 → `CONFLICT`。有嚴格中間棒之 Smart Fill **完全沿用** §6.2。
4. **C06 — 結構排序**：同棒同時具 HIGH 與 LOW 時，分析序依前一有效錨點：前 HIGH → 當日 LOW、HIGH；前 LOW → 當日 HIGH、LOW（分析結構序，非盤中時間序）。無前點之**人工**同棒雙型 → 拒絕。演算法原生雙型尊重原始順序。前錨變更後完整重派與驗證；非法 → 原子拒絕。**禁止**以 T04 `(bar_idx, HIGH before LOW)` 重排 effective。
5. **Explicit Same-Bar Pair ADD**：恰好同棒一 HIGH＋一 LOW；須使用者明確指定並確認；禁止單點 ADD／Smart Fill／重派／任何自動路徑觸發。價＝真實 High／Low；兩點 `source=MANUAL`、`status=MANUAL`、`confirmed_at_date=None`、預設 UNLOCKED。須通過 EV、帝王條款與完整序列驗證。不靜默淘汰其他必要人工錨點；原子成功或失敗。不擴跨棒／任意多點批次。Schema：`EditCommand`／`EditOperation` **最小必要**擴充（對齊 Pair REMOVE）；不得預建通用批量／T06-D。
6. **LE 採納**：對 ZZ 主序列 ADD（含異型／Pair）適用本節與 §6.1／§6.2；不改 LE 原始 AUTO。
7. **Reason Code**：優先沿用既有碼；非必要不新發明碼族。
8. **C07**：本節為對 §6.1／§6.2 同棒異型階段性 CONFLICT 之 **Authorized Evolution**；須保留非例外回歸（pe05／SF-17 族等）。

#### 6.3.2 EV 判定常數與公式（C01–C04／C08；已核准）

量綱為 **Intraday Range**（日內振幅比），不得與報酬率波動率或 ATR 混用。

- `daily_range(bar) = (High − Low) / previous_close`，其中 `previous_close`＝目標日前一根**有效**交易棒 Close。
- `normal_range`＝目標日**之前**至多 `N` 筆有效歷史 `daily_range` 的中位數；**排除目標日及未來**資料。
- **C01**：`ev_qualified = absolute_ok OR relative_ok`。
- **C02／C03**（SPEC 固定常數；**不**擴 `AnalysisConfig`）：`N = 20`；`k = 2`；`abs_thr = 0.08`。
- **C08**：`absolute_ok ⇔ daily_range ≥ abs_thr`；`relative_ok ⇔ daily_range ≥ k × normal_range`（在相對條件啟用時）。
- **C04**：
  - 無有效 `previous_close` → **不具 EV 資格**（整筆不合格）。
  - 有效歷史振幅筆數 `< N`（不足 20）**或** `normal_range = 0` → **停用相對條件**（`relative_ok` 永不成立）；仍可僅依絕對條件合格。
  - 相對與絕對皆不成立 → 不合格。

#### 6.3.3 Owner 死結案例（契約示意；合成；非正式 UAT）

| Bar | Open | High | Low | Close |
|---|---:|---:|---:|---:|
| D1 | 110 | 120 | 105 | 115 |
| D2 | 115 | 130 | 90 | 120 |
| D3 | 120 | 125 | 95 | 100 |

既有必要人工錨點：`HIGH@D1(120) → LOW@D3(95)`。

| 操作 | 預期 |
|---|---|
| 單獨 `ADD LOW@D2` 或 `ADD HIGH@D2` | **CONFLICT**（無中間棒同型衝突；**不得**自動同棒 FILL；**不得**暗轉 Pair ADD） |
| 明確人工 **Pair ADD** `HIGH@D2`＋`LOW@D2`（EV 及其他條件合格） | **SUCCESS**；`H@D1(120) → L@D2(90) → H@D2(130) → L@D3(95)` |
| 失敗路徑 | 整次拒絕；狀態不變 |

#### 6.3.4 實作邊界（Frozen；實作另授）

- 落點：`src/app/editing/`＋必要 domain 命令欄位；不改 T04／T05。
- Frozen ≠ Feature Branch／Implementation／TDD／V05c PASS；各需另授。

### 6.4 D03-T07 Session、Commit 與 Undo（**Frozen** 2026-12-04）

Owner 核准 T07（FR-06／V06）。**D03-T07＝Frozen**。不以原型 Dash 為唯一 Oracle。延續 §6.1–§6.3 之 `apply_edit` 候選語意；本節定義**正式提交**、**UNDO／RESET／RECONFIGURE**、Session 識別與有界 Undo。不新增 Redo、資料庫或通用歷史框架。不重開 T06-A／B／C；不改 T04／T05。

對 §6 歷史草案第 4 點「調整門檻時…建議保留並檢核」之 **Authorized Evolution**：**RECONFIGURE 一律清除人工態並依新參數重新分析**（見下）；不以「保留／重匹配既有人工事件」為 P0 行為。

#### 6.4.1 名詞與公開形狀（最小）

1. **Committed Session**：目前生效、可供圖／表／匯出讀取的不可變 `Session`。
2. **Candidate**：`apply_edit`（§6.1–§6.3）於 `SUCCESS` 回傳之候選 `Session`（`revision+1`）；**尚未**正式提交、**不**推入 Undo 歷史。
3. **Undo Stack**：本機記憶體內、最多 **30** 筆之**先前 committed 分析快照**堆疊；由 Application／Session 服務持有，**外置於**當前 `Session` 本體。
4. **歷史快照內容**：每一筆堆疊項目＝提交前那一份 committed 分析狀態（query／snapshot_id／config／auto／events／tombstones／effective／locks／fill_eligibility／revision 等）。快照之 `history` **必須為空**（`()`）；**禁止**快照再嵌入 Undo Stack（不得遞迴巢狀）。
5. **`Session.history` 欄位**：結構上仍受 `len<=30` 約束（既有模型）；Frozen 後**不**再承載可還原堆疊。實作可固定為 `()`，或以非巢狀標記僅供診斷；**還原唯一權威＝外置 Undo Stack**。
6. **`session_id`**（最小 schema 演化）：每個分析工作階段唯一識別。換股／換區間／重新載入行情並經確認後＝**新** `session_id`＋空 Undo Stack；不繼承舊編輯與歷史。命令／提交必須綁定預期 `session_id`（或等價閘道），防止舊 Session 操作誤作用於新 Session。
7. **GUI 最小狀態**（可派生、不強制獨立持久欄）：`session_id`、`revision`、`undo_depth`、`can_undo`、`has_user_edits`（是否存在人工事件／tombstone／lock override／fill_eligibility／非純 AUTO effective 等足以提示「有未匯出／可丟失修改」）。確認對話框屬 UI；領域層假設呼叫端已確認。

#### 6.4.2 提交（Commit）

1. 僅當編輯結果為 **`SUCCESS` 且相對當前 committed 有實質狀態變更** 時，才可正式提交。
2. 提交步驟（原子）：（a）將**當前** committed Session（`history=()` 之快照形）壓入 Undo Stack；（b）若 stack 長度將超過 30，丟棄**最舊**；（c）啟用候選為新 committed；（d）新 committed 之 `revision`＝候選之遞增 revision。
3. **`ERROR`／`CONFLICT`／`NO_OP`／`STALE_REVISION`（及跨 Session 拒絕）**：不提交、不壓栈、不改 committed。
4. 一次成功提交＝**一步** Undo，含 Pair ADD／Pair REMOVE、Smart Fill 與當次全部派生欄位變更；**禁止**以反向重播單一 `edit_events` 充當 Undo。

#### 6.4.3 UNDO

1. `operation=UNDO`（或等價服務 API）：`expected_revision` 須匹配當前 committed；`session_id` 須匹配。
2. Stack 空 → 明確 `ERROR`（建議碼 `UNDO_EMPTY`），狀態不變。
3. 成功 Undo：（a）自 stack **弹出**一筆快照；（b）以該快照之分析內容恢復 committed（config／auto／events／tombstones／effective／locks／fill_eligibility 等）；（c）**新** committed 之 `revision = 舊 revision + 1`（**單調遞增**；**禁止**重用快照內舊 revision 數字）；（d）**不**將被撤銷狀態再壓回 stack（無 Redo）；（e）保留同一 `session_id`。
4. Undo 本身成功且造成實質恢復＝消耗一步歷史；連續 Undo 直至 stack 空。

#### 6.4.4 RESET

1. 同一行情（同一 `snapshot_id`／`session_id`）、**同一** `AnalysisConfig`；經確認後執行。
2. 行為：清除 `edit_events`、`tombstones`、`unlocked_keys`、`locked_keys`、`fill_eligibility`；`effective_pivots` 恢復為依現有 `auto_pivots` 之純 AUTO 預設派生（含預設 Lock 語意）；**不**重跑偵測（auto 集合不變）。
3. 相對提交前若無實質變更 → `NO_OP`，不壓栈。
4. 有實質變更之成功 RESET＝提交一步（壓入舊 committed）；**不清空**既有 Undo Stack 中更早紀錄。
5. RESET **可被 Undo**：Undo 一步即可完整恢復 RESET 前之人工編輯狀態。

#### 6.4.5 RECONFIGURE

1. 變更分析參數（如 threshold／method／window／algorithm_version 等）須經使用者確認；領域層收到命令即視為已確認。
2. 行為（成功路徑）：**一律重新分析**——清除全部人工編輯、Tombstone、Lock overrides、Fill Permission 與 AUTO_FILL；以新參數重算 `auto_pivots` 並建立預設 effective／Lock；更新 `config`；**不**保留、**不**重匹配舊人工事件。
3. 成功且實質變更＝提交一步；Undo 一步須**完整**恢復舊參數、舊 AUTO 與舊人工編輯狀態（整包快照）。
4. 取消確認（UI 未發命令）或分析失敗（偵測／驗證失敗）→ **不**改 committed、不壓栈。
5. `RECONFIGURE` 須帶新 `AnalysisConfig`（建議獨立參數或最小命令附帶；不得靜默沿用舊 config 冒充已變更）。

#### 6.4.6 換股／換區間／重新載入

1. 經必要確認後建立**新** Session：新 `session_id`、新 query／snapshot、空編輯態、**空** Undo Stack。
2. 舊 Session 之命令（含舊 `session_id` 或舊 revision 語境）作用於新 Session → 明確拒絕（建議碼 `SESSION_MISMATCH`／既有 stale 族），不改新 committed。
3. 不繼承舊 MANUAL／FILL／tombstone／lock／fill_eligibility／history。

#### 6.4.7 錯誤與不變式

| 情況 | 結果 |
|---|---|
| 空 Undo Stack 上 UNDO | `ERROR`；不變更 |
| `expected_revision` 不符 | `STALE_REVISION`；不提交 |
| `session_id` 不符 | `SESSION_MISMATCH`（或等價）；不提交 |
| 編輯 CONFLICT／ERROR／NO_OP | 不提交、不壓栈 |
| 快照巢狀含 Undo Stack | **禁止**（結構非法） |
| Revision | 每次成功提交與成功 Undo 後嚴格遞增 |

#### 6.4.8 實作邊界（Frozen；實作另授）

- 落點建議：`src/app/editing/` 或薄 Session 服務＋既有 `Session`／`EditResult`；最小增加 `session_id`；Undo Stack 外置。
- P0（T07 範圍）：本機單使用者、記憶體；不建 DB；不做 Redo。
- **Authorized Evolution（D05-T13A；2026-12-05）**：跨工作階段 Session Persistence（關閉瀏覽器／Python 後恢復 committed＋完整 Undo≤30）納入 **T13-A** 正式交付，契約見 **§9.2**。不重開 T07；不另建第二套 Session／Undo 引擎；不以點位 CSV 充完整 Session 備份。部署／效能門檻等 D05 其餘項仍另裁。
- Frozen ≠ Implementation／TDD／V06 PASS／母 V05／VP-005 PASS；各需另授。
- **澄清（對齊 §6.4.5／§6.4.6）**：`RECONFIGURE`＝**同一** `session_id` 內提交一步（可 Undo，不清空 stack）；**僅**換股／換區間／重新載入行情並確認後才建立新 `session_id`＋空 Undo Stack。GUI／Application **不得**以「新 Session」實作 RECONFIGURE。

## 7. 未實現損益引擎

資料來自交易紀錄與期初持倉，不得從 ZigZag、MA 交叉或範例交易推導。暫定原型的移動加權平均（毛額、不含費稅，待 D01 核准）；若需 FIFO，另設 CostPolicy 實作，不暗中替換。

以 Decimal 保存股數對應的成交價與剩餘成本 C，逐日先依明確順序套用當日成交，再以收盤價評價：

- BUY q：Q'=Q+q，C'=C+q×price（毛額模式）。
- SELL q：若 q>Q，拒絕；若 q=Q，Q'=C'=0；否則 Q'=Q-q，C'=C×(Q-q)/Q（保留高精度，剩餘成本為主，不反覆用展示均價計算）。
- average_cost=C/Q（Q>0），market_value=Q×Close，unrealized_pnl=market_value-C；Q=0 則市值/損益為0、平均成本=null。
- 當日有多筆交易必須有可信順序。非交易日交易、跨 ticker、重複 ID、超賣、缺期初、缺收盤或未處理公司行動須列出問題並阻擋受影響範圍正式結果；不可跳過交易、假填 0 或直接 `max(0,shares-sell)`。
- 計算不得自動納入已實現損益、股利或費稅；毛額模式明顯標籤；正式精度及成本政策由使用者核准。區間前交易可用完整歷史回放或可信期初部位解決。若資料不足，行情與點位仍可獨立使用。

## 8. 圖表與匯出

K 線使用 Plotly，交易日 category 軸；可顯示兩種自動點位、編輯序列、買賣訊號或真實交易（樣式區分）。PnL 使用共享日期的下方圖、零線、紅正綠負；不得將 missing 填成 0。波段圖/表共用同一 WaveTable；暫定星號僅由 status 決定。回檔/反彈分母為前一段絕對價差，為零時 null；下跌幅度保留有號數值並明確軸標，與原型一致。

點位 CSV 固定欄序：`ticker,snapshot_id,revision,series_id,method,date,bar_idx,type,price,source,status,confirmed_at_date,window,threshold,algorithm_version`。**列序／匯出範圍／檔名／ExportResult／精度**以 §8.2（D08-T09 Frozen）為準。歷史草案「按 series/date/type 排序」「選定有效序列／顯示範圍／圖例隱藏」由 §8.2 **Authorized Evolution 明確覆蓋**，不再作為 P0 契約。波段 CSV 另有獨立欄位，不混用（T14）。

### 8.1 D08-T08 K 線圖層與 Click Customdata（**Frozen** 2026-12-04）

Owner 核准 T08（FR-02 圖層／點擊識別子集）如下。**D08-T08＝Frozen**。不以原型 Dash 為唯一 Oracle。公開介面維持 §3 之 `build_kline_figure(snapshot, pivots, indicators=None) -> Figure`；**不**擴張編輯引擎責任（visualization **不得**呼叫 `detect_*`／`apply_edit`／Commit／Undo）。瀏覽器 callbacks／捷鍵屬 T13-A；PnL／交易圖層屬 T12／T13-B；P1 指標 overlay 屬 T15。

#### 8.1.1 必要圖層（有資料時須可區分）

| 圖層 | 資料來源（由 Application 供給） | 角色 |
|---|---|---|
| K 線 OHLC | `MarketSnapshot.bars` | 主圖；紅漲綠跌；交易日 category 軸；不插假休市棒 |
| ZZ 原始 AUTO | 該 Session 之 ZigZag `auto_pivots` | 不可變自動序列參考；非編輯提交目標 |
| ZZ Effective | 該 Session 之 `effective_pivots`（ZZ 主序列） | **主要編輯序列**；與表／CSV 同源 revision |
| LE 唯讀 overlay | Local Extrema `PivotSet` | 輔助參考；**不可**作為編輯 `series_id` 目標 |

1. **位置參數語意**：`pivots`＝ZZ Effective（可空）。`snapshot`＝分析就緒行情。`indicators`＝可選；P0 T08 **不要求**實作 MA／HV（T15）。
2. **可選 overlay 承載**：實作授權時允許**最小** keyword-only 參數（例如 `auto_pivots`／`reference_pivots`／`click_context`）承載 ZZ AUTO、LE 與點擊語境；**不得**改變既有三位置參數語意或回傳型別。
3. **樣式區別（P0）**：同一 Effective 圖層內，須能以可辨識樣式區分 `source∈{AUTO, MANUAL, AUTO_FILL}` 與 `status=PROVISIONAL`（與 CONFIRMED／MANUAL 狀態可區分）。LE overlay 與 ZZ 圖層須可區分。具體色碼／符號得於實作選定，但驗收須證明可區分。
4. **真實價格**：所有點位／hover／trace 之價格欄＝對應 High／Low／Close 等**真實 OHLC**；**禁止**將圖形垂直偏移、jitter 或顯示位移寫入資料欄或 customdata 價格語意。
5. **uirevision／view identity**：同股票同區間同 session 保留縮放；換股／換區間／新 `session_id` 使用新 view identity（對齊 NFR-07）。
6. **空態**：無 bars／無點位時回傳可辨識空圖或空 trace，不虛構 OHLC／點位。

#### 8.1.2 Click Customdata（最小凍結）

可點擊 trace（K 棒感應及點位標記）之 `customdata`（或等價 per-point payload）必須為結構化物件，供 T13-A 組 `EditCommand`；**不當價格來源**（價仍自 snapshot 依 date／type 讀取）。

| 欄位 | 必要 | 說明 |
|---|---|---|
| `target` | 是 | 點擊目標辨識；建議值 `bar`｜`pivot`（實作可擴有限枚舉，不得省略） |
| `session_id` | 是 | 當前分析工作階段；防跨 Session 誤用 |
| `revision` | 是 | 繪圖所依據之 committed `revision`（整數） |
| `snapshot_id` | 是 | 繪圖所依據之行情快照 |
| `date` | 是 | ISO `YYYY-MM-DD`（交易所本地日） |
| `bar_idx` | 是 | 有效交易 K 棒索引（整數） |
| `series_id` | 適用時 | 點位／序列點擊時必填；純 bar 點擊可省略 |
| `pivot_id` | 適用時 | 既有點位點擊時必填；純 bar／無點可省略 |
| `pivot_type` | 適用時 | `HIGH`｜`LOW`；點位點擊或已決意型別時必填 |

1. **`click_context`**：Application 於 render 時注入 `session_id`／`revision`／`snapshot_id`；figure 工廠只嵌入、不自行推導編輯結果。
2. **過期點擊**：T13-A 必須以 customdata 之 `revision`／`session_id` 對應當前 committed；不符 → 拒絕（對齊 `STALE_REVISION`／`SESSION_MISMATCH`），不改狀態。
3. **禁止**：以 customdata 攜帶成交價或「顯示用偏移價」；於 M08 內執行 Smart Fill／Lock／Commit。

#### 8.1.3 驗收責任分界

- **T08／V02（圖表工廠）**：合成 snapshot／PivotSet 下 OHLC 與點位價一致、無假休市棒、圖層可區分、customdata 欄位契約、空態；**不**要求真實瀏覽器。
- **T09／V07**：CSV 與 Effective／revision 一致（單元／整合；契約見 §8.2）。
- **T13-A／V14（UI 子集）**：真實瀏覽器點擊、工具模式／捷鍵（§9.1）、縮放保留、焦點；圖／表／CSV 同 revision 下載（A-3）；Session Persistence（§9.2／A-2）。
- **T13-B**：交易匯入與 PnL view；點位編輯不改損益。

#### 8.1.4 實作邊界（Frozen；實作另授）

- 落點建議：`src/app/visualization/kline.py`（M08）；依賴 Plotly 須另授 `pyproject`／`uv.lock`。
- Frozen ≠ Implementation／TDD／V02 PASS／依賴安裝授權。
- 不重開 T06／T07；不提前 T13／T10–T12／P1 實作。

### 8.2 D08-T09 點位 CSV 匯出（**Frozen** 2026-12-05）

Owner 核准 T09（FR-07／V07 工廠子集）如下。**D08-T09＝Frozen**。不以原型 Dash 波段 CSV 為唯一 Oracle。公開介面維持 §3 之 `export_pivots_csv(committed_session) -> ExportResult`。匯出工廠**不得**呼叫 `detect_*`／`apply_edit`／Commit／Undo；不重新下載行情。瀏覽器下載與畫面同 revision 整合屬 **T13-A**；波段 CSV 屬 **T14**。不重開 T06／T07／T08。

對 §8 歷史草案「有效點位按 series/date/type 排序」及「選定有效序列／顯示範圍／避免圖例隱藏」之 **Authorized Evolution**（本節 Frozen 後生效）：

#### 8.2.1 匯出範圍與列序

1. **資料來源**：Application 提供之當前 **committed** `Session`；工廠只讀、不新增 Commit 驗證框架。
2. **P0 僅匯出完整 ZZ Effective**：列集合＝`session.effective_pivots` 之完整有序序列。**不**另匯出原始 `auto_pivots`、LE、Tombstone 或 `edit_events`。
3. **列序**：忠實保留 committed `effective_pivots` 之**既有結構序**（含 T06-C C06 同棒雙極兩種合法序）；**禁止**重新排序、禁止以 T04 `(bar_idx, HIGH before LOW)` 或舊「series/date/type」規則派生新序。
4. **刪除點**：已 tombstone／不在 Effective 者不得出現於 CSV；事件歷史仍只留在 Session。
5. **可見範圍**：匯出**不受**圖表縮放、圖例隱藏或 UI 可見篩選影響；該類篩選**不納入** P0。

#### 8.2.2 欄位、編碼與精度

1. **固定 15 欄**（順序不可改）：`ticker,snapshot_id,revision,series_id,method,date,bar_idx,type,price,source,status,confirmed_at_date,window,threshold,algorithm_version`。
2. **注入欄**：`revision`＝`session.revision`；`method`＝`session.config.method` 之字串值；其餘列值取自各 `Pivot`（`window`／`threshold` 可空）。
3. **編碼**：UTF-8 **BOM**；日期 ISO `YYYY-MM-DD`；空值＝空欄；空 Effective 仍成功輸出**僅標頭**（`row_count=0`）。
4. **數值**：
   - `price`（及同屬 float 之點位價欄）：採**可 round-trip** 字串表示；**不做**展示用四捨五入或千分位。
   - `threshold`（Decimal）：沿用既有 `domain_to_json` 之 **`format(..., "f")`**；保留**內部比例**（例如 `0.05`＝5%），不得改寫成百分數字面。
5. **CSV 內 `ticker`**：寫入真實 ticker；**不**因檔名安全化而改寫內容。

#### 8.2.3 檔名

1. 模板：`{safe_ticker}_pivots_r{revision}.csv`。
2. `safe_ticker`：以 `session.active_query.ticker` 為來源；僅保留 ASCII 英數、`.`、`-`、`_`；其餘字元替換為 `_`；結果須為安全 basename（不得含路徑分隔）。
3. `revision`：整數，與 `ExportResult.revision`／Session 一致。

#### 8.2.4 ExportResult（最小不可變）

| 欄位 | 型別語意 | 說明 |
|---|---|---|
| `csv_bytes` | `bytes` | 含 UTF-8 BOM 之完整 CSV |
| `filename` | `str` | §8.2.3 檔名 |
| `session_id` | `str` | 來源 Session |
| `revision` | `int` | 來源 committed revision |
| `row_count` | `int` | 資料列數（不含標頭；空表＝0） |

1. 非法／非契約輸入：沿用既有 `DomainError`（或等價結構化錯誤）；不以空 CSV 假裝成功掩蓋非法輸入。
2. 合法空 Effective：成功回傳標頭＋上列表位（`row_count=0`）。

#### 8.2.5 必要測試（契約；非可選）

- BOM、固定 15 欄、空表標頭、單列匯出。
- 列序＝Effective 結構序；**同棒雙極兩種合法結構序**（前錨 HIGH→LOW,HIGH；前錨 LOW→HIGH,LOW）均須覆蓋。
- Tombstone／已刪點不出現；`source`／`status`／日期／精度 round-trip；`revision`／`session_id`／檔名與 Session 一致。
- 不因「圖例隱藏／縮放」參數改變列集合（P0 無此參數）。

#### 8.2.6 驗收責任分界

- **T09／V07（匯出工廠）**：合成／固定行情 committed Session 下單元與整合證明 §8.2；**不**要求真實瀏覽器下載。
- **T13-A**：瀏覽器觸發下載；圖／表／CSV **同 revision**。
- **T14**：波段 CSV（不得與點位 CSV 混欄）。

#### 8.2.7 實作邊界（Frozen；實作另授）

- 落點建議：`src/app/exporting/pivots_csv.py`（M09）；優先 stdlib `csv`；**不**新增第三方依賴。
- Frozen ≠ Implementation／TDD／V07 PASS。
- 不重開 T06～T08；不提前 T13-A／T10–T12／T14／P1。

## 9. 整合與安全

單一 Dash layout / callback registration（**T13-A 建立**；T13-B 於同一 `create_app()` 擴充交易／PnL，**禁止**第二套 app／第二編輯引擎）。Application service 集中提交 session，render 僅讀 committed state。可將 `dcc.Store` 用作單使用者 session 容器，但所有輸入重新驗證，不信任 client state 作正式金融紀錄。捷鍵避免輸入框、contenteditable、修飾鍵衝突；不預設公開 server 或 debug。測試採注入 provider，實際行情與實際對帳另列 UAT。新增檔案前檢查 repo/治理；不得操作正式 DB。

### 9.1 D09-T13A 極點 GUI 操作契約（**Frozen** 2026-12-05）

Owner 於 T13-A Final Contract Freeze 核准下列操作契約。**D09-T13A＝Frozen**。**≠** Implementation／A-1 開工授權／`uv.lock` 已更新／V14 PASS。不修改 §6.1–§6.3 T06 核心編輯語意；不重開 T06／T07／T08／T09。實作對象＝**T13-A**（非 T13-B）。母 T06 仍 **IN_PROGRESS**（子項 CLOSED；母整合待 A-3 V07-UI／同 revision）。

#### 9.1.1 工具模式

1. **持續工具模式**：進入某編輯模式後，成功、`NO_OP` 或一般 `CONFLICT` **不**自動退出該模式。
2. **模式切換**僅由使用者快捷鍵／模式列／Esc（關閉 Modal 或回 NAVIGATE 等已定義行為）觸發。
3. **ADD HIGH／ADD LOW**：模式已明確指定型別；點 K 棒後**禁止**再次詢問 HIGH／LOW。
4. **Explicit Pair ADD**：維持 §6.3 明確指定及確認契約（不得以單點 ADD 暗轉）。
5. **`RECONFIGURE`**：對齊 §6.4.5——同一 `session_id`、可 Undo；**禁止**為 RECONFIGURE 建立新 Session 或清空 Undo Stack。
6. **拖曳模式與編輯模式分離（R2）**：`PAN`／`ZOOM` 為獨立拖曳／縮放狀態；切換 `F` **不**退出當前編輯模式記憶。**實際**拖曳、框選縮放及其衍生手勢**不得**誤觸編輯提交；但 **`PAN`／`ZOOM` 模式本身不得阻擋**目前編輯工具之**正常單擊**（ADD／REMOVE／`LOCK_TOGGLE` 等仍須執行）。禁止以「拖曳工具開啟」為由略過單擊編輯。
7. **版面（R5）**：最小**單頁**正式 GUI；**圖表優先**、點位表輔助；非契約性版面細節（色碼密度、間距等）由實作決定，UAT 須證明圖層／狀態可辨。
8. **`LOCK_TOGGLE`（持續工具模式）**：進入後點擊合法 ZZ Effective 極點，依該點目前鎖定狀態呼叫既有 `LOCK` 或 `UNLOCK`（不新增引擎 operation）；成功／`NO_OP`／一般 `CONFLICT` **不**自動退出。再按 `S` 或 `Esc` 回 `NAVIGATE`。

#### 9.1.2 快捷鍵

| 鍵 | 行為 |
|---|---|
| `A` | 循環：`ADD HIGH` → `ADD LOW` → `NAVIGATE` →（回到 `ADD HIGH`） |
| `D` | 切換：`REMOVE` ↔ `NAVIGATE`（持續工具模式）。由 **ADD** 模式可**直接**切入 `REMOVE`（R1） |
| `S` | 切換：`LOCK_TOGGLE` ↔ `NAVIGATE`（持續工具模式）。可由其他編輯模式直接切入 |
| `Ctrl+Z` | Undo（對齊 FR-06；正式 GUI 以此為準） |
| `F` | 切換：`PAN` ↔ `ZOOM`（R2；與編輯模式分離，見 §9.1.1 項 6） |
| `Esc` | 關閉 Modal 或回 `NAVIGATE`（並清除拖曳工具狀態，維持既有行為） |

設計原則：左手操作便利；避免常用鍵分散；輸入框／contenteditable／純修飾鍵衝突時不觸發編輯捷鍵。

#### 9.1.3 選取與同棒雙極（承接 ICR-T08-N4／N5）

1. **圖層身分（N4；A-1 核准修訂）**：
   - **ADD HIGH／ADD LOW**：可由 K 線 OHLC、LE 唯讀 overlay、ZZ AUTO 唯讀 overlay、或 ZZ Effective 命中，辨識**合法交易棒**（date／bar_idx）；價格自 `MarketSnapshot` 依型別取真實 High／Low，交由**既有 ZZ 主序列**編輯引擎裁決。**禁止**將 LE／AUTO overlay 的 `series_id`／`pivot_id` 冒充 Effective 編輯目標提交。
   - **REMOVE／`LOCK`／`UNLOCK`／`LOCK_TOGGLE`**：須辨識合法 **ZZ Effective** 極點；AUTO／LE overlay 點擊不得冒充 Effective 目標。
   - 不得只依任意 `series_id` 或未驗證圖層之 `target=pivot` customdata 直接提交。
2. **同棒雙極（N5）**：對既有點位操作，**能精確辨識**目標時直接選取；**真正存在歧義**時才要求使用者選擇。**禁止**以圖形垂直偏移／jitter 寫入價格資料解決歧義。
3. 價仍自 `MarketSnapshot` 依 date／type 讀取（§8.1.2）。
4. Modal／提交須重驗 `session_id`／`revision`；不符 → `STALE_REVISION`／`SESSION_MISMATCH`，不改狀態。

#### 9.1.4 GUI 框架與依賴（R4）

1. **正式核准 Dash** 作為 T13-A GUI 框架。
2. **安裝及 `uv.lock` 更新**留待 **T13-A-1** 實作授權時執行；本 Freeze **不**等同已安裝或已 lock。
3. **不**連帶授權其他非必要第三方依賴；僅在 A-1 授權範圍內為使 Dash 可解之最小必要 companion 得另列證據。
4. 維持 `import app` 無副作用、不預設載入 Dash／不啟動 server（NFR-01／§9 前文）。

#### 9.1.5 實作邊界（Frozen；實作另授）

- 落點：`src/app/ui/`（layout／callbacks／assets）＋ Application 配線；單一 `create_app()`。
- **T13-A-1** 須具備點位 CSV **下載功能**（呼叫 §8.2 工廠）；**正式 V07-UI／同 revision 整合驗收**＠**T13-A-3**。
- Frozen ≠ A-1／A-2／A-3 Implementation PASS／母 V05／VP-005／VP-011 PASS。

### 9.2 D05-T13A Session Persistence（**Frozen** 2026-12-05）

Owner 核准納入 **T13-A** 正式交付（**T13-A-2** 實作／驗收；**不**延至 T13-B）。**D05-T13A＝Frozen**。**≠** Implementation PASS。

#### 9.2.1 產品要求

1. 關閉瀏覽器與／或 Python 行程後重新啟動，可恢復**上次完整編輯結果**。
2. 必須保存**完整**既有 Undo 歷史，維持最多 **30** 步（對齊 §6.4）。
3. Checkpoint 須能還原：原始分析用 `MarketSnapshot`（或等價可重載之完整 bars＋snapshot 身分欄位）、`AnalysisConfig`、完整 **committed** `Session`（含 events／tombstones／locks／fill_eligibility／effective／auto／revision／`session_id`／query 等）、以及**外置 Undo Stack** 全部快照。
4. 恢復後仍須符合既有 Session／Revision／Undo 契約（§6.4）：含 `expected_revision`／`session_id` 閘道、單調 revision、RECONFIGURE／RESET／換股語意不變。
5. **禁止**：重開 T07 改寫記憶體 Undo 引擎；建立第二套 Session／Undo 引擎；以點位 CSV（§8.2）作為完整 Session 備份；引入 DB／多檔分散真相來源。

#### 9.2.2 最小設計約束

1. **單一本機 Checkpoint**：單一 canonical 檔（加原子寫入用暫時檔）；不建 DB。
2. **原子寫入**：寫入暫存 → fsync（若平台允許）→ replace／rename 覆蓋 canonical；讀取端不得看見半寫入內容。
3. **格式版本**：檔頭含 `format_version`／寫入時間／`session_id`／`revision`／應用契約版本標記；不相容版本不得靜默載入。
4. **完整 Undo**：序列化外置 Undo Stack（每筆＝§6.4 歷史快照；`history=()`；禁止巢狀 stack）。
5. **安全恢復**：載入時驗證結構／必要欄位／stack 邊界≤30；失敗則拒絕載入並保留原檔供檢查，提示後允許開始新分析，**不**崩潰、**不**部分套用（P4）。
6. **權威**：執行期仍以記憶體 `SessionWorkspace` 為權威；Checkpoint 為跨行程恢復用。Application 負責序列化／反序列化；不在 M08／M09 內實作。
7. 路徑由本機設定／約定相對專案或 user-data 決定；**不得**把私人絕對路徑硬編碼進通用文件或程式預設字串（對齊 Backup Policy）。

#### 9.2.3 操作策略（P1–P4；Frozen）

| ID | 裁示 |
|---|---|
| **P1** | **所有**成功且**實質變更**的 committed 狀態均自動暫存，**包含建立新 Session**。Modal 取消／無實質變更之 `NO_OP`／拒絕提交**不**寫入。僅沿用既有 Commit lifecycle 成功路徑觸發；**禁止**以較舊 revision／過期狀態覆寫磁碟上較新的有效 Checkpoint。 |
| **P2** | 啟動時**自動恢復**完整 Session、原始 Snapshot、Session ID、Revision、分析及編輯狀態、以及既有最多 30 步 Undo 與其歷史依賴；**不**重新分析、**不**新增 Undo 步；編輯模式回到 **NAVIGATE**；狀態列須可辨識已恢復。 |
| **P3** | 暫存失敗時**不**回滾記憶體 committed、**不**破壞最後有效 Checkpoint；明確顯示**未儲存**；提供**重新儲存**（重存**最新** committed）；重試**不**增加 Revision 或 Undo。 |
| **P4** | 損毀或不相容 Checkpoint：**不**載入、**不**部分恢復；保留原檔供檢查。若之後寫入新的有效 Checkpoint，寫入前須**完整保留**異常原檔；保留失敗則警示未儲存，仍允許記憶體操作。提示後允許開始新分析。 |

#### 9.2.4 Owner 實作細節 Freeze（OD-A2；2026-12-07）

| ID | 裁示 |
|---|---|
| **OD-A2-01** | 預設沿用既有私人資料目錄約定（專案 `data/`，已 gitignore）；支援環境變數 `STOCK_ANALYSIS_CHECKPOINT_PATH` 覆寫。Checkpoint **非** Temp（不得置於 `tmp/`／Owner Temp Root 例行清理路徑）。 |
| **OD-A2-02** | Checkpoint **嵌入完整** `MarketSnapshot` bars；離線可恢復；不依賴啟動時重抓 Yahoo。 |
| **OD-A2-03** | 序列化＝**JSON UTF-8**（Decimal／date 明確編碼）；**禁止** pickle 作為正式格式。 |
| **OD-A2-04** | P3：持續繁中「未儲存」警示＋工具列「重新儲存」按鈕；**不**採阻斷式 Modal。 |
| **OD-A2-05** | 無 Checkpoint／首次啟動＝**靜默空白**（非錯誤）。 |
| **OD-A2-06** | `format_version=1`；不相容版本拒載；**不**提前實作遷移框架。 |
| **測試隔離** | 測試／驗收必須使用**隔離** Checkpoint 路徑，**不得**讀寫 Owner 正式使用中的資料。 |

契約標記字串：`D05-T13A`。Application 層 Checkpoint 服務；重用 §6.4 `SessionWorkspace`；不建 DB、不重開 T07、不以 CSV 充 Session 備份。

#### 9.2.5 驗收責任

- 單元／整合（V06p／VP-005e＠T13-A-2）：Checkpoint round-trip；新 Session 亦暫存；RECONFIGURE／RESET 後 Undo 與 Persistence 一致；寫入失敗／重試不增 revision；損毀／不相容拒絕；隔離路徑。
- 真實瀏覽器／行程：編輯 → 關瀏覽器與 Python → 重啟 → 自動恢復且模式＝NAVIGATE（Formal UAT 另授）。
- N4／N5／UAT-14＠T13-A-1；CSV 下載功能＠A-1；正式 V07-UI／同 revision＠T13-A-3。

#### 9.2.6 實作邊界

- 落點：Application 層 Checkpoint 服務；重用 §6.4 `SessionWorkspace`。
- OD-A2 Freeze ≠ Formal UAT／母 T13-A／T06／VP PASS。

## 10. 工程環境及驗證矩陣
- [PRD](../prd/PRD.md) 管產品範圍；本 SPEC 管契約；[MODULE_DECOMPOSITION](MODULE_DECOMPOSITION.md) 管模組責任；[VALIDATION_PLAN](../test/VALIDATION_PLAN.md) 管 V01–V14 計畫；不得複製第二份規格。
- Python 3.11、PEP 8/257、100 字元、Google Style 公開 docstring、型別標註。Mypy strict 適用 src、hooks、tests/support；第三方型別缺口採精準處理，未決記 PENDING，不用全域 ignore。
- 保留母版 Ruff 選規、pytest branch coverage 80%（app）、CI jobs；只增加實際業務依賴。禁止 pip、poetry、conda、requirements.txt；禁止新增品質聚合器。
- 目錄為目標草案：依功能逐步建立，不預建空套件或多餘抽象；單元測試置 tests/test_*.py 為預設，若分層子目錄需確認現有 Ruff 豁免的適用範圍。
- 原型是輸入參考，不納入正式 import、lint 或 coverage 逃避；T01 確認 input/ 受 gitignore 及工具掃描隔離。若工具掃描到原型，移至 Owner 核准的唯讀參考位置，不改品質門檻。
- [待決策](DECISIONS_AND_HANDOFF.md) 尚未核准；[待驗證登記](../VERIFICATION_PENDING.md) 是唯一正式列管處。日常 TDD 可用 tmp_path；真實交易 UAT 僅經授權的隔離副本，禁止正式 DB 讀寫。
- 實際 CI 行為以 .github/workflows/pytest.yml 為準；本機工具、Independent CR、UAT 與 Merge 授權分開。

## 11. T02 Owner 裁示附記（2026-11-29；不改寫上表歷史草案）

下列為 Owner 針對 T02 的範圍與單位裁示，實作見 `src/app/domain/`：

1. **AnalysisConfig／EditCommand** 納入 M01 資料契約；不包含編輯／undo／補點引擎。
2. **WaveRow** 納入結構契約；不等於 T14 波段功能開工。
3. **ZigZag `threshold`**：內部小數比例（0.5%→`0.005` … 30%→`0.30`）；不得與百分數字面混用。
4. **`change_pct`／`retrace_pct`**：單位詞彙尚未鎖定；不得自動套用 threshold 規則（見 `VERIFICATION_PENDING` VP-017）。
5. **空 `MarketSnapshot.bars`**：不得虛構 OHLC；本輪契約要求 `actual_start`／`actual_end` 為 `null`，並以 `quality_flags` 標記（行情成功語意仍屬 T03／VP-018）。
6. **`snapshot_id`**：T02 僅接受不透明字串；不發明內容雜湊協定（生成屬 T03）。
7. **CostPolicy**：可表示 SPEC 討論之 method 標籤；`owner_approved` 區分「資料可表示」與「正式損益核准」；D01／D04 仍未核准。

## 12. T03 Owner 裁示落地附記（2026-11-29）

1. **D07 查詢口徑（核准）**：P0 僅 `yfinance`；市場 `.TW/.TWO/^TWII`；`period` 僅 `6mo/1y/2y/3y`；`interval="1d"`；`auto_adjust=False`；`adjustment_mode="raw"`；`exchange_tz="Asia/Taipei"`；`fetched_at` 為 timezone-aware UTC。
2. **VP-018 分流**：空回應僅在具備明確證據時可回 `SUCCESS_NO_DATA`（空 bars + `NO_DATA`）；空回應原因不明不得冒充成功，應回可辨識 provider 錯誤。
3. **VP-022 分層責任 C（核准）**：
   - M02 Normalizer：日期標準化、排序、重複日期拒絕、`bar_idx` 0..n-1 連續生成。
   - M01 Domain（本輪強化）：非空 bars 必須日期嚴格遞增且唯一、`bar_idx` 0 起連續、`actual_start/end` 分別對齊第一/最後一根 Bar 日期。
4. **Snapshot ID（核准）**：以 canonical payload（schema version、provider/query scope、adjustment、exchange/currency、排序後 bars、必要品質語意）做 UTF-8 JSON（sorted keys）後 SHA-256；不納入 `fetched_at`。
5. **本輪邊界**：不納入真實行情下載、start/end 正式查詢介面、交易日曆套件、公司行動/成本/損益政策。

## 13. D08 有效交易 K 棒契約附記（2026-11-29）

Owner 核准：所有依賴 K 棒天數之分析（局部高低、ZigZag、波段、均線等）以有效交易 K 棒序列為基礎，不以日曆日差計算。T03 落地最小可注入 `TradingSessionCalendar`；未授權不得新增第三方日曆套件或大型通用日曆框架。後續模組契約：

- T04：固定視窗以有效 K 棒數計算。
- T05：ZigZag 使用有效 K 棒序列。
- T06／T07：人工編輯及狀態使用有效 `bar_idx`。
- T08：K 線圖預設不為休市日建立空白 K 棒。
- T14：波段長度依有效 K 棒索引計算。
- T15：均線及波動率使用有效行情序列。

### D08 Owner Notes（Acceptance，2026-11-29）

1. **purpose 與驗證狀態**：`purpose="analysis"` 必須具備可信 Calendar 且通過 session 驗證（`SESSION_VALIDATED`）。`purpose="diagnostic"` 即使注入 Calendar，若實際已完成可信驗證並標記 `SESSION_VALIDATED`，該結果可作為分析就緒；未驗證結果必須保留 `DIAGNOSTIC_ONLY`／`SESSION_UNVALIDATED` 且不得冒充就緒。
2. **空 NO_DATA**：合法空 Snapshot（`NO_DATA`）可接受，但不得解釋為「已有行情」或「已具備執行技術分析的足夠資料」；T04／T05 須各自驗證資料數量。
3. **Calendar 可信性**：僅完整可信的**市場**交易日集合可用於涵蓋期間內判定；不得以個股停牌、缺少成交或不完整官方資料推論市場休市。
4. **VP-028**：長期交易日曆自動更新、預設來源及臨時休市維運繼續 PENDING；本輪不虛構長期維護能力。

## 14. T10／FR-08 交易匯入契約草案（ENG-GOV-DELTA／PR-4；**待 Owner 審定**）

> **狀態：DRAFT。** 本節為契約分析與待裁清單，**不是** T10 實作授權，**不是** D01／D04 已核准。  
> 權威需求仍為 PRD FR-08；實作任務書見 `docs/tasks/T10_trade_import.md`。驗收母項 V08；與 V09／V10 界線見 [`VALIDATION_PLAN.md`](../test/VALIDATION_PLAN.md)。  
> **禁止**：擅自決定 FIFO／移動加權為正式成本法；擅自凍結手續費／交易稅／股利／公司行動／期初成本政策；假設缺資料為零；以示範資料冒充正式資料。

### 14.1 匯入格式、欄位、型別與驗證（草案）

| 主題 | 草案要求 | 待 Owner |
|---|---|---|
| 載體 | 文字 CSV（UTF-8）；欄名穩定；列＝一筆成交或一列期初宣告 | 券商欄位映射表（D04） |
| 必要欄（交易列） | `ticker`、`trade_date`、`side`（BUY／SELL）、`qty`（股，整數＞0）、`price`（成交價）、可追溯 `source_row`／匯入批次 ID | 精確欄名／別名是否允許多券商 |
| 型別 | Decimal／日期／枚舉；禁止靜默型別強制成功 | 精度位數（與 D01 連動） |
| 同日順序 | 必須有可信順序鍵（時間戳或顯式 `seq`）；缺序→拒絕受影響範圍 | 順序鍵來源與衝突規則 |
| 重複 | 同一匯入鍵／邏輯成交重複→明示拒絕，不得覆寫 | 何謂「同一筆」鍵 |
| 跨股票／非交易日 | 跨 ticker 混入單一批次、或成交日落在非有效交易日→拒絕或分拆策略 | 是否允許多 ticker 批次 |
| 完整歷史 vs 期初 | 二選一或並用條件見 §14.2；**不得**自行假設零期初 | D04 |

### 14.2 完整歷史與明示期初（草案）

| 模式 | 適用條件（草案） | 禁止 |
|---|---|---|
| 完整歷史回放 | 區間前至評價日成交齊全且可追溯 | 缺段時假填 |
| 明示期初部位 | Owner／資料提供者明示 `OpeningPosition`（ticker、as_of、qty、成本欄是否具備） | 缺期初時假設 0 股或 0 成本 |

缺漏、格式錯誤、不一致：產出逐列／匯總問題報告；成功與錯誤契約分離；**不得**靜默跳過。

### 14.3 路徑、權限、非信任輸入與隔離（對齊 SECURITY_POLICY）

| 控制 | 適用 | 草案 |
|---|---|---|
| REQ-I1 | 必要 | 匯入來源路徑／批次／提供者可追溯；未信任匯入不得寫正式庫 |
| 路徑 | 必要 | 匯入檔限於授權工作目錄；禁任意路徑寫正式資料 |
| 測試 vs 正式 | 必要 | 合成／示範 CSV 必須標記；不得冒充 UAT 真實成交 |
| COND-S6 | 條件（匯出／再匯出文字欄） | **適用範圍**：不可信**文字**欄之 CSV 公式注入防護；**不得**改變既有數值／財務語意；T09 點位匯出既有行為不因本草案重開為 FAIL |
| REQ-P8／P8a | 政策已生效；技術待驗證 | T10 本機匯入≠高權限正式執行；P8a **技術部署未授權**→標 PENDING／DEFER，不得宣稱安全 PASS |

### 14.4 與 V08／V09／V10 界線

| 驗收 | T10 範圍 | 非 T10 |
|---|---|---|
| **V08** | 匯入／期初驗證與拒絕路徑（缺欄、非法股數、跨股、同日無序、重複、日期不在快照、未知期初） | 成本法正確性、正式對帳 |
| **V09** | — | 未實現損益計算（T11；需 D01） |
| **V10** | — | PnL 圖與系列一致（T12／T13-B） |

### 14.5 安全表面登錄（VERIFY／PENDING／N/A；非已證漏洞）

| 項 | 判定 | 說明 |
|---|---|---|
| COND-S6 匯入文字 | VERIFY／PENDING | 匯入解析以結構化欄為主；若保留自由文字欄須另定逸出；**未**執行正式注入測試→不得標 PASS 或 FAIL（漏洞） |
| Dash 上傳（若未來 UI） | PENDING | T13-B；本草案不預設 |
| SQL | N/A | 現況無 SQL 表面 |
| P8a 技術 | PENDING／DEFER | 政策在；技術部署未授 |

細節待裁問題見 [`DECISIONS_AND_HANDOFF.md`](DECISIONS_AND_HANDOFF.md)「D01／D04 Owner Decision List（PR-4）」。
