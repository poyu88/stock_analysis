# stock_analysis

台股技術分析與未實現損益系統（**獨立專案**）。本 README 同時作為**使用手冊**、**架構導覽**與**工程交接入口**；細節仍以 [`AGENTS.md`](AGENTS.md)、[`docs/prd/PRD.md`](docs/prd/PRD.md)、[`docs/spec/SPEC.md`](docs/spec/SPEC.md)、[`docs/tasks/TASK_PLAN.md`](docs/tasks/TASK_PLAN.md) 等權威文件為準。

本專案採用 [Python Engineering Governance Template](https://github.com/poyu88/python-engineering-template) 作為工程治理母版（Template Inheritance），並以專案業務文件 Overlay。**不是** `trading_report` 的延伸功能。

| 項目 | 值 |
|---|---|
| Project | `stock_analysis` |
| Package version | `0.1.0.dev0` |
| 正式產品基準 | **G2.5 Final Parent Closeout** |
| G2.5 正式產品 Closeout SHA | `76ca68b56a03deab8e8c4a672028c0b3cf94cd41`（PR [#16](https://github.com/poyu88/stock_analysis/pull/16) **MERGED**） |
| master CI（Closeout Merge） | [Run `48088876269`](https://github.com/poyu88/stock_analysis/actions/runs/48088876269) **SUCCESS** |
| G2.5 文件登錄 tip | `ebae96616ab07833c1dff65e1ebf328c54878b59`（文件登錄用；其後由 PR #16 合併；**≠** 後續文件／開發提交之最新 `HEAD`） |
| Governance | [`STANDARDS_VERSION.md`](STANDARDS_VERSION.md) → `1.2.0-template`（v1.2.0 Adoption **CLOSED**；ENG-GOV-DELTA **技術導入完成／整體尚未 CLOSED**） |
| Template Commit（peeled） | `0d854731875fd058874e884b0bc94b7561ef0fcb`（tag `v1.2.0`；不變） |
| Delta Upstream pin | `8d69dfaaa9cb22542f019293714e2997134ddea8`（Post-v1.2.0；見 Adoption 段） |
| ENG-GOV-DELTA tip／master CI | `72f893062f8f84c7e0a8bd1b7ce38bb179b34168`；[Run `49483928326`](https://github.com/poyu88/stock_analysis/actions/runs/49483928326) **SUCCESS**（PR-1～PR-4 技術合併後） |
| Python | **3.11**（已驗證基準） |
| Package manager | **uv** |

> **正式版本與 Git 狀態**：G2.5 **正式產品** Closeout 以 Merge SHA `76ca68b…` 為準（上表 CI SUCCESS）。`ebae966…` 僅為 Closeout 前文件登錄 tip。README 等**後續文件修改**可能使工作樹或 `HEAD` 與該 Closeout SHA 暫時不同——**不得**把歷史 tip、未提交修改或後續 Commit 誤認為正式產品基準。開工前請執行 `git rev-parse HEAD` 與 `git status` 核對。

---

## 目錄

1. [使用手冊](#1-使用手冊)
2. [架構導覽](#2-架構導覽)
3. [工程進度及交接](#3-工程進度及交接)
4. [長期開發品質與 README 維護](#4-長期開發品質與-readme-維護)
5. [權威文件索引](#5-權威文件索引)

---

## 1. 使用手冊

### 1.1 專案目的

協助您對**單一檔台股現貨**（上市 `.TW`、上櫃 `.TWO`；大盤指數 `^TWII` 僅作比較基準）進行：

1. 查詢日線行情並檢視 K 線
2. 以固定視窗找出局部高低點（Local Extrema），或以 ZigZag 標出自動轉折
3. 在 **ZigZag 主序列**上手動新增／刪除極點、智慧補點、鎖定／解鎖與復原
4. 關閉程式後，仍可從本機暫存恢復上次工作階段
5. 匯出目前有效極點為 CSV

**G2.5 已交付範圍不含**：交易匯入、未實現損益計算與圖表、波段統計（P1）、均線／波動度（P1）、混合 ZigZag（P1）。上述能力對應 T10–T12、T13-B、T14–T16，需 Owner 另行授權後才開始。

### 1.2 技術棧

| 層面 | 技術 |
|---|---|
| 語言 | Python **3.11** |
| 依賴管理 | **uv**（`pyproject.toml`／`uv.lock`） |
| GUI | Dash ≥ 4.5.2（本機 `127.0.0.1`，非 debug） |
| 圖表 | Plotly ≥ 7.2.0 |
| 行情 | yfinance（D07：`auto_adjust=False`、`adjustment_mode=raw`、`Asia/Taipei`） |
| 資料處理 | pandas |
| 品質工具 | Ruff、Mypy（strict）、pytest＋branch coverage ≥ 80%（`src/app`） |

### 1.3 已交付功能與限制（摘要）

**已交付（G2.5）**

- 查價、K 線、ZigZag／局部高低點（Local Extrema）圖層
- 極點編輯（新增／刪除／同棒雙極新增、智慧補點 Smart Fill、鎖定、確認視窗）
- 復原（Undo）最多 30 步、重設（RESET）、重新分析（RECONFIGURE）
- 本機工作階段暫存與重啟恢復（Session Persistence／Checkpoint）
- 點位 CSV 下載（圖、表與 CSV 對應同一 revision；V07-UI **PASS**）

**明確限制（請勿當成已完成）**

- 尚無交易／損益畫面與正式成本計算口徑（D01／D04 未核准；VP-006／VP-011 **PENDING**）
- 成交量與 TWSE/TPEx 精確對帳尚未通過（VP-027）
- 長期交易所交易日曆自動維運尚未完成（VP-028）
- 完整產品業務驗收（VP-011）、完整瀏覽器 V02／VP-003、部署／效能門檻仍 **PENDING**
- 無重做（Redo）；無多裝置同步；無正式資料庫；點位 CSV **不能**當作完整工作階段備份
- 僅驗證 Python 3.11；預設本機單人使用，非公開部署

### 1.4 安裝與環境（Windows 首次設定）

以下以 **PowerShell**、專案根目錄為準。尚未安裝過本系統時，請依序完成。

#### 步驟 A：安裝 uv（僅首次）

若尚未安裝 [uv](https://docs.astral.sh/uv/)：

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

安裝完成後**重新開啟** PowerShell，確認：

```powershell
uv --version
```

（若提示找不到指令，請確認安裝程式寫入的 PATH 已生效，或依 Astral 官方文件排查。）

#### 步驟 B：取得專案並安裝依賴

進入本專案根目錄（內含 `pyproject.toml`、`uv.lock`）後執行：

```powershell
uv sync --locked --dev
```

此指令會依 lockfile 建立／同步虛擬環境與開發依賴。Python 基準為 **3.11**（見 `.python-version`）。

Windows 繁中環境預設主控台編碼可能是 CP950；若中文輸出亂碼，可改用 UTF-8 主控台，或將結果導向檔案再檢視。

#### 步驟 C（開發者選用）：正式品質檢查

逐項執行成熟工具；**不**聚合 Overall PASS：

```powershell
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked mypy
uv run --locked pytest
```

每項須獨立記錄 Command、Exit Code、輸出摘要，以及測試與驗收結果狀態（`PASS`｜`FAIL`｜`PENDING`｜`N/A`；說明見 §2.5）。

### 1.5 啟動與關閉

**正式 GUI 唯一啟動指令**（請一律使用完整形式）：

```powershell
uv run --locked python -m app.ui
```

瀏覽器開啟：`http://127.0.0.1:8055/`（綁定本機、`debug=False`）。

| 指令 | 行為 |
|---|---|
| `import app`（於 Python 內） | **不會**下載行情、啟動 Dash、讀寫正式資料 |
| `uv run --locked python -m app` | 僅輸出 bootstrap 狀態；**不**啟動業務 UI |
| `uv run --locked python -m app.ui` | 啟動正式 GUI（如上） |

**關閉**：在執行上述 GUI 指令的終端機按 `Ctrl+C` 結束程式；瀏覽器分頁可直接關閉。成功且有實質變更的編輯會依契約自動寫入本機暫存檔（Checkpoint；見 §1.13）。

可選環境變數：

| 變數 | 用途 |
|---|---|
| `STOCK_ANALYSIS_CHECKPOINT_PATH` | 覆寫本機暫存檔路徑；預設為工作目錄下 `data/session_checkpoint.json`（gitignore） |

自動化測試／驗收必須使用**隔離**的 Checkpoint 路徑，不得讀寫 Owner 日常使用中的檔案。

### 1.6 畫面與基本操作

啟動後為**單頁、圖表優先**介面：

1. **查詢列**：股票代號（預設 `2330.TW`）、期間（6M／1Y／2Y／3Y）、ZigZag 門檻 `%ZZ`（0.5–30，畫面上以百分數顯示）、局部高低點窗寬 `LE`、`載入`
2. **動作列**：`復原`、`重設`、`重新分析`、`匯出 CSV`、`重新儲存`
3. **模式列／操作提示**：目前工具模式與快捷鍵摘要
4. **回饋列／狀態列**：操作結果、工作階段編號（`session_id`）、修訂號（`revision`）、可復原步數等
5. **K 線圖**：日線 OHLC、ZigZag 自動點／有效點、局部高低點參考；並顯示目前可視區間的最高／最低
6. **右側**：有效極點表、鎖定／解鎖、雙極新增（日期與按鈕）
7. **確認視窗**：換股或重載、重設、補點許可、刪除替代方案等需要您確認的操作

**建議第一次流程**

1. 確認代號與期間 → 按 `載入`
2. 觀察 K 線與自動極點；若要改 `%ZZ` 或 `LE`，按 `重新分析`（仍在同一工作階段，且可復原）
3. 用快捷鍵進入新增／刪除／鎖定模式，在圖上單擊操作
4. 需要時按 `匯出 CSV`；離開前請確認狀態列沒有「未儲存」警示

### 1.7 快捷鍵

游標在輸入框時，編輯用快捷鍵不會觸發。

| 鍵 | 行為 |
|---|---|
| `A` | 循環切換：新增高點 → 新增低點 → 一般瀏覽（`NAVIGATE`） |
| `D` | 刪除模式 ↔ 一般；也可從新增模式直接切到刪除 |
| `S` | 鎖定切換（`LOCK_TOGGLE`）↔ 一般 |
| `F` | 平移（`PAN`）↔ 縮放（`ZOOM`）；**不會**退出目前的編輯模式 |
| `Ctrl+Z` | 復原（Undo；最多 30 步） |
| `Esc` | 關閉確認視窗，或回到一般模式並清除平移／縮放工具狀態 |

**同根 K 棒同時新增一高一低（雙極新增）**只能用右側「雙極新增」按鈕，**沒有快捷鍵**。

### 1.8 極點編輯

- **可編輯對象**：只有 ZigZag **有效極點**可以編輯；局部高低點（Local Extrema）僅供參考。新增時可點 K 線、局部高低點、ZigZag 自動點或有效極點來指定交易日，價格一律取當日真實最高價／最低價。
- **新增高／低點**：進入對應模式後點選交易日即可；不會再詢問要高點還是低點。
- **刪除**：必須點擊 ZigZag **有效極點**。若該點仍是區間真正極值，系統可能拒絕並維持原狀，或經確認改走替代方案（解除人工錨點 Demotion、或一次刪除相鄰一對人工點；方案由引擎預覽，畫面不會自行發明規則）。
- **鎖定／解鎖**：避免誤刪；也可在選定極點後用側欄按鈕。預設上，自動點與智慧補點為鎖定；新的人工點為未鎖定。
- **升為人工錨點（Promotion）**：對已存在的自動點／補點，在同一位置再執行「新增」→ 會轉成直接人工點（`MANUAL`），不是另開按鈕。

操作失敗時，已確認的資料（committed）不會被改寫；回饋列會以繁中說明原因（例如已鎖定、高低交替不合規、畫面已過期）。

### 1.9 智慧補點（Smart Fill）

當編輯後出現「相鄰兩個極點同為高點或低點」時，系統會在兩個極點之間的交易日中，補上一個反向極點（來源標記為 `AUTO_FILL`）。若該補點位置先前曾被刪除紀錄（Tombstone）擋住，會先跳出**補點許可**確認視窗：按確認後，新增與補點必須**同時成功，否則兩者都不變更（Atomic Operation）**；按取消則完全維持現狀。

適用情境：整理主波段轉折、刪除後仍要維持高低交替。注意：補點不一定沿用原本的 ZigZag 門檻；同一根 K 棒要同時有高點與低點時，不能靠智慧補點自動產生，必須用明確的「雙極新增」。

### 1.10 確認視窗

下列操作會先請您確認；按取消則不改狀態：

- **換股、換期間或重新載入行情**：會開啟**新的**工作階段（新的 `session_id`），舊的復原歷史不會帶過去。若目前工作階段已有人工編輯、刪除紀錄、鎖定變更、補點許可，或有效極點已非純自動狀態（`has_user_edits`），畫面會先提示「放棄目前編輯？」；若沒有這類可丟失的修改，則可直接載入而不跳出該提示。
- `重設`：同一行情、同一參數，回到純自動極點；可復原。
- **重新分析（RECONFIGURE）**：變更分析參數後，經確認重新計算自動極點，並清除原有人工編輯狀態。仍使用同一工作階段（`session_id`），且可以透過復原（Undo）恢復重新分析前的完整狀態。取消確認則維持原狀。

- 補點許可（Fill Permission）
- 刪除陷入死結時的替代方案確認
- 明確的雙極新增確認

確認視窗開啟時，其他會改動資料的操作會被暫時擋住，避免舊的確認結果被誤套用到新畫面。

### 1.11 復原、重設與重新分析

| 操作 | 意義 |
|---|---|
| 復原／`Ctrl+Z` | 還原上一次成功的實質變更（含設定、增刪、補點等整包狀態）；最多 30 步；**沒有重做（Redo）** |
| 重設 | 同一行情、同一參數、回到純自動極點；可復原；復原堆疊語意見 SPEC §6.4 |
| 重新分析 | 經確認後依新參數重算並清除人工編輯；**同一**工作階段；可 Undo 整包恢復；**不是**新工作階段 |

只有換股、換期間或重新載入行情並確認後，才會開啟新工作階段。網路異常時應保留上一份有效畫面並清楚標示，不得把舊股票誤標成新股票。

### 1.12 Y 軸自動縮放（AutoScale）

平移或縮放可視區間時，縱軸會依畫面上可見的最高／最低價自動調整，並在圖上方顯示「可視最高／最低」及日期。這只影響顯示，不會增加修訂號（`revision`），也不會寫入復原紀錄。

### 1.13 自動暫存與恢復

- 每次成功且有實質變更的已確認狀態，會**自動寫入**單一暫存檔 Checkpoint（建立新工作階段時也會寫）。
- 確認視窗取消、無變更（`NO_OP`）、或操作被拒絕時，**不會**寫入暫存。
- 重新執行 `uv run --locked python -m app.ui` 時，會嘗試自動恢復完整工作階段、行情快照與最多 30 步復原紀錄；模式回到一般瀏覽；**不會**重新抓價分析，也**不會**多出一步復原。
- 寫入失敗時：記憶體中的編輯仍保留，畫面顯示未儲存，可用「重新儲存」再試（不會增加修訂號或復原步數）。
- 暫存檔損毀或版本不相容：不載入、不部分恢復；須先保留異常原檔，才可寫入新的有效暫存。

Checkpoint **不是**可例行刪除的暫存目錄產物，請勿放在 Temp 例行清理路徑。

### 1.14 CSV 匯出

按「匯出 CSV」可下載目前**已確認工作階段**中的 ZigZag **有效極點**：UTF-8 BOM、**固定 15 欄**、列序保留結構順序、無資料時仍輸出表頭；價格為真實行情價，不是圖上為了好點而偏移的座標。

圖、表與這份 CSV 來自**同一個** committed Session／同一 `revision`（V07-UI 已驗）。CSV 欄位含 `ticker`、`snapshot_id`、`revision` 等（見 SPEC §8.2），但**固定 15 欄並不包含 `session_id`**；工作階段身分請以畫面狀態列為準。此 CSV **不能**當作完整工作階段備份。

### 1.15 常見問題

| 現象 | 處理方向 |
|---|---|
| `import app` 後沒有畫面 | 正常。請用 `uv run --locked python -m app.ui` 啟動 |
| 快捷鍵沒反應 | 確認游標不在輸入框；可先按 `Esc` 回到一般模式 |
| 點局部高低點／自動點無法刪除 | 刪除與鎖定只能針對 ZigZag **有效**極點；其餘圖層僅供辨識日期或參考 |
| 「此轉折已鎖定」 | 先解鎖（按 `S` 或側欄），再刪除 |
| 「需要補回先前刪除的轉折」 | 閱讀確認視窗內容後選擇確認或取消；取消則維持原狀 |
| 「畫面資料已過期」 | 請重新操作；不要沿用舊的確認視窗 |
| 重啟後沒有恢復 | 檢查 `data/session_checkpoint.json` 或環境變數路徑；檔案損毀時會拒絕載入並提示 |
| 顯示未儲存 | 按「重新儲存」，並確認資料已成功儲存至本機 |
| 查無資料／網路錯誤 | 檢查代號（需 `.TW`／`.TWO`）與網路；錯誤應可辨識，不得默默沿用錯誤的股票標籤 |
| 成交量與交易所對不上 | 已知限制（VP-027）；請勿宣稱成交量已驗收 |
| 想做損益／匯入交易 | 尚未交付；需等待 T10–T12／T13-B 授權 |

---

## 2. 架構導覽

### 2.1 整體型態：Modular Monolith

單一可部署應用、依責任切模組；**禁止**第二套 UI 或第二套編輯引擎。領域層不依賴 Dash／yfinance／Plotly；Application 層協調工作流程；圖表與匯出只消費契約輸出，不重算財務、不回抓行情。

```mermaid
flowchart TD
    UI[Dash UI M10] --> APP[Application Controller]
    APP --> MKT[Market M02]
    APP --> AN[Analytics M03]
    APP --> ED[Editing / Session M04]
    APP --> VIS[Chart Factory M08]
    APP --> EXP[Export M09]
    APP --> CP[Checkpoint §9.2]
    MKT --> DOM[Domain Contracts M01]
    AN --> DOM
    ED --> DOM
    VIS --> DOM
    EXP --> DOM
```

### 2.2 實際目錄結構（摘要）

```text
stock_analysis/
├── src/app/
│   ├── domain/          # M01 資料契約、錯誤型別
│   ├── market/          # M02 行情 provider／normalize／session calendar
│   ├── analytics/       # M03 Local Extrema、ZigZag
│   ├── editing/         # M04 命令、workspace、reconcile、EV
│   ├── visualization/   # M08 K 線圖工廠
│   ├── exporting/       # M09 點位 CSV
│   ├── application/     # 控制器、模式、click、checkpoint、使用者訊息
│   └── ui/              # M10 create_app、layout、callbacks
├── tests/               # pytest；support 同受 Mypy strict
├── hooks/               # Cursor L3 輔助（非正式唯一安全依據）
├── docs/                # PRD／SPEC／任務／流程／驗收
├── data/                # 本機私人資料（gitignore；含 Checkpoint 預設位置）
└── pyproject.toml／uv.lock
```

### 2.3 模組職責與資料流

```mermaid
flowchart LR
    Q[查詢參數] --> SNAP[MarketSnapshot]
    SNAP --> ZZ[ZigZag PivotSet]
    SNAP --> LE[Local Extrema]
    ZZ --> EDIT[EditCommand / Session]
    SNAP --> EDIT
    EDIT --> FIG[K 線 Figure]
    LE --> FIG
    EDIT --> CSV[ExportResult]
    EDIT --> CK[Checkpoint JSON]
    FIG --> UI[Dash]
    CSV --> UI
```

| 模組 | 程式落點 | 職責 |
|---|---|---|
| M01 | `domain/` | Bar、Pivot、Session、EditCommand、錯誤契約 |
| M02 | `market/` | yfinance adapter、標準化、有效交易日、Snapshot |
| M03 | `analytics/` | 固定窗極值、ZigZag（主編輯序列） |
| M04 | `editing/` | 增刪、Smart Fill、EV／同棒、Lock、Undo workspace |
| M08 | `visualization/` | K 線／點位圖層、Click customdata、Y AutoScale |
| M09 | `exporting/` | 點位 CSV 工廠 |
| M10 | `ui/`＋`application/` | 單一 `create_app()`、捷鍵、Modal、Persistence |

交易（M06）、損益（M07）、波段統計（M05）等**尚未實作**於正式產品路徑。

### 2.4 核心演算法與資料契約摘要

- **有效交易 K 棒（D08）**：技術分析以有效交易日序列為準，不以日曆日連續；經確認之非交易日不得進 Bars。
- **Local Extrema**：左右各 n 根有效棒比較 High／Low；未滿右窗不得稱已確認。
- **ZigZag**：依反轉門檻（內部比例 0.005–0.30，對應 UI 0.5%–30%）標記高低；末端可為 `PROVISIONAL`；價格取真實 High／Low。
- **編輯主軸**：只編 ZigZag Effective；人工點優先、Tombstone、失敗原子拒絕；Smart Fill／Fill Permission／Lock／Pair ADD 見 SPEC §6.1–§6.3。
- **Session／Undo**：`session_id`＋單調 `revision`；Undo≤30；RECONFIGURE≠新 Session；換股＝新 Session（SPEC §6.4）。
- **Persistence**：單一 JSON Checkpoint、`format_version=1`、嵌入完整 bars（SPEC §9.2）。
- **匯出**：僅完整 ZZ Effective；固定欄位與結構序（SPEC §8.2）。

完整欄位與狀態機以 [`docs/spec/SPEC.md`](docs/spec/SPEC.md) 為唯一技術契約。

### 2.5 開發環境、測試與工程工具

```powershell
uv sync --locked --dev
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked mypy
uv run --locked pytest
```

- TDD：[`docs/test/TDD.md`](docs/test/TDD.md)（RED → GREEN → REFACTOR → REGRESSION）
- 測試與驗收結果的記錄原則（Agent Integrity）：[`docs/AGENT_INTEGRITY.md`](docs/AGENT_INTEGRITY.md)
- CI：[`.github/workflows/pytest.yml`](.github/workflows/pytest.yml)（ruff／mypy／pytest 分項）
- 風格：[`docs/CODING_STANDARDS.md`](docs/CODING_STANDARDS.md)
- 原型參考（gitignore）：`input/reference/…`；不得納入 `app` import／Coverage，不得執行 Colab magic

**測試與驗收結果的記錄原則（Agent Integrity）摘要**

每項工程驗收結果分為四種狀態：

- `PASS`：已驗證且通過。
- `FAIL`：已驗證但未通過。
- `PENDING`：尚未完成驗證，或缺乏足夠的驗證條件。
- `N/A`：確定不適用，須說明理由。

所有測試及驗收結果必須依實際執行證據如實記錄，不得將未測試的功能宣告為通過，也不得為了通過驗收而降低測試標準。完整規範見 [`docs/AGENT_INTEGRITY.md`](docs/AGENT_INTEGRITY.md)。

---

## 3. 工程進度及交接

### 3.1 正式產品版本與驗收狀態

| 項目 | 狀態 |
|---|---|
| 里程碑 | **G2.5**（極點編輯 GUI＋Session Persistence；**不含**交易損益） |
| G2.5 正式產品 Closeout SHA | `76ca68b56a03deab8e8c4a672028c0b3cf94cd41`（PR #16 **MERGED**） |
| master CI（Closeout Merge） | [Run `48088876269`](https://github.com/poyu88/stock_analysis/actions/runs/48088876269) **SUCCESS** |
| 歷史核對（2026-12-12，README 文件修正**之前**） | 當時 `HEAD`＝上述 Closeout SHA、工作樹 clean、與 `origin/master` 同步。**之後**若僅有 README 等文件修改，工作樹／`HEAD` 可能與該紀錄不同；正式產品基準仍以 Closeout SHA 為準，不以未提交修改或後續文件 Commit 覆寫產品基準語意 |
| G2.5 文件登錄 tip | `ebae966…`（CI Run [`48085711109`](https://github.com/poyu88/stock_analysis/actions/runs/48085711109) SUCCESS；≠ 正式產品 Closeout Merge SHA） |
| T13-A-3 Accepted Candidate | `5412438…`；Merge `3c29e47…`（PR #15）；V07-UI **PASS** |
| 母 T13-A | **CLOSED WITH NOTES** |
| 母 T06 | **CLOSED** |
| 母 V05／VP-005 | **PASS**（≠ VP-011） |
| Package | `0.1.0.dev0`（開發版號；非語意化正式發行宣告） |

### 3.2 已完成任務與功能摘要

| ID | 結果 | 重點 |
|---|---|---|
| T01 | CLOSED | 專案骨架、原型隔離、治理導入 |
| T02 | CLOSED | 共用資料契約 |
| T03 | CLOSED | 行情 provider／有效交易日（D07／D08） |
| T04 | CLOSED | 固定窗局部極值 |
| T05 | CLOSED | ZigZag 引擎 |
| T06-A／B／C | CLOSED | 核心編輯、Smart Fill、EV／同棒 |
| T06（母） | CLOSED＠G2.5 | V05／VP-005 **PASS** |
| T07 | CLOSED | Session／Undo／RESET／RECONFIGURE |
| T08 | CLOSED | K 線與點位圖工廠（≠ 完整 V02／VP-003） |
| T09 | CLOSED | 點位 CSV 工廠 |
| T13-A-1 | CLOSED | Core GUI、捷鍵、Modal、CSV 下載功能 |
| T13-A-2 | CLOSED | Checkpoint Persistence（V06p／VP-005e **PASS**） |
| T13-A-3 | CLOSED | V07-UI 同 revision；PR #15 |
| T13-A（母） | CLOSED WITH NOTES＠G2.5 | A-1＋A-2＋A-3 |
| Template v1.2.0 Adoption | CLOSED | Isolation Lifecycle／Policy B 收斂 |
| ENG-GOV-DELTA／PR-1 | 技術驗收 PASS；永久封存 **已完成**（私人 Backup／INDEX） | PR [#17](https://github.com/poyu88/stock_analysis/pull/17) **MERGED** `35be9ac…` |
| ENG-GOV-DELTA／PR-2 | 技術驗收 PASS；永久封存 **已完成**（歷史 FAIL 保留） | PR [#18](https://github.com/poyu88/stock_analysis/pull/18) **MERGED** `6ffb3db…`；SECURITY_POLICY 已生效 |
| ENG-GOV-DELTA／PR-3 | 技術驗收 PASS；永久封存 **已完成** | PR [#19](https://github.com/poyu88/stock_analysis/pull/19) **MERGED** `6b2dd1d…`；N-R1-01 RESOLVED |
| ENG-GOV-DELTA／PR-4 | 技術驗收 PASS；永久封存 **已完成** | PR [#20](https://github.com/poyu88/stock_analysis/pull/20) **MERGED** `72f8930…`；D-01～D-21 矩陣＋T10 契約草案已入 master；**非** T10 產品實作 |
| ENG-GOV-DELTA tip | `72f893062f8f84c7e0a8bd1b7ce38bb179b34168` | master CI [Run `49483928326`](https://github.com/poyu88/stock_analysis/actions/runs/49483928326) **SUCCESS** |
| 專案 Workspace | **已建立並保留** | Owner 核准專案 Workspace（絕對路徑僅記本機設定／私人 INDEX；**不**入本 README） |
| 正式證據移交 | **已搬移至專案 Workspace** | 私人 Agent Store **不作**正式唯一交付位置；歷史 FAIL／R1／Acceptance 已納入移交包 |
| 永久封存／INDEX／復原 | Owner **ACCEPT**（PASS WITH NOTES） | 母體勿混用：Inventory **256** 列；unique SHA 實體 **206**；Archive COPIED／DEDUPED 見私人封存 log；Destination Manifest **274**；全量復原 **274／274**；Key ICR **6／6**；Manifest SHA-256 `B42D5E8B…` |
| OD-04（範圍限定） | Owner **ACCEPT** | 僅就已驗證之專案 Workspace 存取與跨角色證據移交；**不**推論其他未驗證隔離控制已通過 |
| ENG-GOV-DELTA 整體 | **未 CLOSED** | 見 §3.6；本 Closeout PR 待 Independent CR／Owner Merge；**不**預填 Merge 結果 |

### 3.3 未完成任務（依 TASK_PLAN）

下列均為 **NOT_STARTED**，**未經 Owner 授權不得開工**（尤其不可自行啟動 T10）。

#### T10｜交易匯入與期初持倉

| 欄位 | 內容 |
|---|---|
| 目的 | 匯入實際交易或經確認期初持倉（FR-08） |
| 預計交付 | `TradeBatch`／`OpeningPosition` 或明確錯誤報告 |
| 前置 | T02；正式 UAT 另需 D04 與真實資料 |
| 優先級 | P0 |
| 狀態 | NOT_STARTED |
| 待決 | D04；真實 CSV 映射；不得用範例交易自動代入 |

#### T11｜未實現損益計算

| 欄位 | 內容 |
|---|---|
| 目的 | 逐日未實現損益引擎（FR-09） |
| 預計交付 | `PnlSeries` 或不可計算原因 |
| 前置 | T10 |
| 優先級 | P0 |
| 狀態 | NOT_STARTED |
| 待決 | D01 成本法／費稅；正式對帳資料 |

#### T12｜未實現損益圖

| 欄位 | 內容 |
|---|---|
| 目的 | 與 K 線對齊的損益視覺化（FR-09） |
| 預計交付 | Plotly Figure／subplot |
| 前置 | T02（整合需 T11） |
| 優先級 | P0 |
| 狀態 | NOT_STARTED |
| 待決 | 毛額示範須標示估算；正式口徑未核准不得 PASS |

#### T13-B｜交易與損益整合

| 欄位 | 內容 |
|---|---|
| 目的 | 於**同一** `create_app()` 擴充交易／PnL UI |
| 預計交付 | 匯入 UI、PnL 檢視；缺交易仍可查價編點 |
| 前置 | T13-A、T11、T12 |
| 優先級 | P0 |
| 狀態 | NOT_STARTED |
| 待決 | D01／D04；不重開極點引擎 |

#### T13（母）／T17

| ID | 目的 | 前置 | 優先級 | 狀態 | 待決 |
|---|---|---|---|---|---|
| T13 | Dash 核心整合母項 | T13-A＋T13-B | P0 | 母項未關（A 已關、B 未做） | 不可用 T13-A PASS 宣稱完整 T13 |
| T17 | 整合回歸、UAT、交接 | T13-B（P1 若納入則加 T14–T16） | P0／P1 | NOT_STARTED | 分項 V01–V14；無 Overall 聚合 |

#### T14–T16（P1）

| ID | 目的 | 前置 | 狀態 | 待決 |
|---|---|---|---|---|
| T14 | 波段統計、波段 CSV、散佈圖（FR-10／11） | T05、T06 | NOT_STARTED | D06：是否列入首版 |
| T15 | MA／HV／訊號／^TWII（FR-12） | T03、T08 | NOT_STARTED | 同上 |
| T16 | 混合 ZigZag（FR-13） | T05、T06、T07 | NOT_STARTED | 同上 |

### 3.4 尚待驗證項目（VERIFICATION_PENDING 摘要）

權威全文：[`docs/VERIFICATION_PENDING.md`](docs/VERIFICATION_PENDING.md)。

| 狀態 | 代表項目 |
|---|---|
| **PENDING（產品／業務）** | VP-003 完整 V02；VP-006 交易損益；VP-007 部署／效能／完整 V14；VP-008 P1；VP-011 業務 UAT；VP-015 公司行動財務口徑；VP-017 wave 百分比單位；VP-018 真實 SUCCESS_NO_DATA；VP-019 CostPolicy 詞彙；VP-027 Volume；VP-028 長期日曆 |
| **PENDING（工程輔助）** | VP-012 Hooks Cursor runtime；VP-013 Manifest 外部相容 |
| **PASS（摘錄）** | VP-001b 遠端 CI 能力；VP-004／004a／004b；VP-005 及子項；VP-005e；多數任務 CI／ICR；VP-029 Temp 清理等 |
| **N/A** | VP-009（併入 001b）；VP-023（T02 書面不適用獨立人工 UAT） |

### 3.5 已知限制、Accepted Notes、待改善與未完成工程

**已知限制**：見 [`docs/KNOWN_LIMITATIONS.md`](docs/KNOWN_LIMITATIONS.md)（無 Overall 聚合器、Coverage 僅 `src/app`、Hooks＝L3、僅 Python 3.11、T03 Volume／日曆、完整產品 UAT 等）。

**Accepted／OPEN Notes（非阻擋；≠ RESOLVED）**：各任務 Independent CR Notes（如 CR-T02-N1、ICR-T06B-N1～N5、ICR-T13A3-N1～N3 等）維持追蹤；細節見 [`docs/test/INDEPENDENT_CR.md`](docs/test/INDEPENDENT_CR.md) 與各任務報告。不得在未授權下重開 CLOSED 任務「順便修 Notes」。

**待改善事項（非正式新任務編號）**

- 中文用語與介面文案一致性檢查（GUI、CLI、Modal、手冊、UAT 指南）
- 文件與程式套件內嵌 `STANDARDS_VERSION` 字串若有歷史漂移，以 `STANDARDS_VERSION.md` 為準並另授同步
- Volume 單位對帳、長期交易日曆維運、部署／效能量測

**未完成工程／Backlog**：[`docs/ENGINEERING_BACKLOG.md`](docs/ENGINEERING_BACKLOG.md) 中 ENG-001～004 等為 **DEFERRED／REMOVED FROM RELEASE SCOPE**，**禁止**擅自重啟自訂 Quality Gate。ENG-007 Hooks 進階為 EXPERIMENTAL。ENG-GOV-ISO-LIFECYCLE 本專案 Adoption 已 CLOSED。

### 3.6 下一次工作接續

```text
STOP — ENG-GOV-DELTA FINAL CLOSEOUT PR READY / AWAITING INDEPENDENT CODE REVIEW
```

| 項目 | 內容 |
|---|---|
| 目前工程階段 | G2.5 正式產品基準仍為 `76ca68b…`（PR #16）。ENG-GOV-DELTA **PR-1～PR-4 技術合併完成**（Base／tip `72f8930…`；CI `49483928326` SUCCESS）。Owner 對 B06～B09 裁決 **PASS WITH NOTES**（永久封存／INDEX／復原 ACCEPT；OD-04 範圍限定 ACCEPT）。正式 Closeout **文件-only PR** 已授權送審；**Merge 另授**；**整體尚未 CLOSED** |
| 封存計數（勿混用母體） | Inventory **256** 列；unique SHA 實體 **206**；Destination Manifest **274**；全量復原 **274／274**；Key ICR **6／6**；Manifest `B42D5E8B…`。COPIED／DEDUPED 與 Seed／Supporting／歷史計數見私人封存紀錄 |
| ENG-GOV-DELTA 剩餘待辦 | **Independent CR** → Owner Merge 授權後始得標正式 Closeout 登錄完成；**Workspace Governance**（後續增量待辦；不以未合併上游 PR 阻擋本固定 Upstream Closeout）；歷史 UAT Temp 維持 **PENDING** |
| 下一產品任務 | **T10**／**D01／D04**（產品開發後續；**不**構成本 Delta 結案阻擋；仍須另授權開工） |
| 授權邊界 | 未授權前：**不**實作 T10；**不**啟動 T11–T17／T13-B／P1；**不**自行 Merge／Tag；**不**宣稱 ENG-GOV-DELTA CLOSED |
| 待辦摘要 | Independent CR／Merge；Workspace Governance 後續增量；D01／D04／T10；另見 §3.3～§3.5 |
| 應閱讀 | `AGENTS.md`、`docs/DEVELOPMENT_WORKFLOW.md`、`docs/BACKUP_AND_ARTIFACT_POLICY.md`、`docs/audit/TEMPLATE_ADOPTION.md`、`STANDARDS_VERSION.md`、`docs/prd/PRD.md`、`docs/spec/SPEC.md`、`docs/tasks/TASK_PLAN.md`、`docs/tasks/T10_trade_import.md`、`docs/test/TDD.md`、`docs/AGENT_INTEGRITY.md`、`docs/VERIFICATION_PENDING.md`、`docs/spec/DECISIONS_AND_HANDOFF.md` |
| 禁止事項 | 虛構 PASS；弱化斷言；Force Push；啟動 DEFERRED Backlog；用正式／敏感資料跑自動化測試；第二套 UI／編輯引擎；以 T13-A／G2.5 PASS 宣稱完整 T13／T17／VP-011；以技術 Merge、封存 ACCEPT 或本 PR 開啟宣稱 Delta CLOSED；預填尚未發生之 Merge SHA／CI |

開工 T10 或宣告 Delta CLOSED 前：核對 `git status`、`git rev-parse HEAD`；確認 Independent CR 與 Owner Merge 授權。**不**將未合併 Closeout 寫成已完成。

---

## 4. 長期開發品質與 README 維護

### 4.1 中文品質原則（長期適用）

適用範圍：GUI、CLI、操作提示、確認視窗、使用手冊、工程報告、Owner UAT 指南。

1. 使用自然、流暢、符合台灣用語的**繁體中文**，避免英文逐字直譯。
2. 必要時採「自然中文說明（English Term）」；專有名詞保留英文以便對照。
3. 程式識別名稱、指令、API、狀態碼、正式工程術語（如 `PASS`、`revision`、`Session`）保留原文，不強行翻譯。
4. 用具體句子說明功能與操作，避免只羅列名稱或空表格。
5. **後續改善**：既有中文用語與介面一致性檢查列入待改善事項；**不**重新開啟 CLOSED 任務，**不**擅自新增正式任務編號。

### 4.2 README 持續維護原則

未來發生下列情況時，應核對並更新本檔的功能說明、工程進度、待辦與「下一次工作接續」：

- 重要功能完成或正式 Closeout
- 架構／模組邊界變更
- 階段性交接、STOP 狀態變更
- 正式產品基準 SHA 與 `HEAD` 分離（須明確區分 Closeout SHA 與後續提交）

本 README 是產品與工程**導覽入口**，**不取代** `AGENTS.md`、SPEC、TASK_PLAN、VERIFICATION_PENDING 等權威文件。

若 README 與權威規範不一致，應回報差異，並依權威文件釐清後再更新本檔。未經正式審查及授權，不得自行變更既有驗收狀態。尚未釐清的差異應列為待確認事項，不得靜默採用較寬鬆的解釋。

---

## 5. 權威文件索引

| 文件 | 職責 |
|---|---|
| [`AGENTS.md`](AGENTS.md) | Agent 入口與核心禁令 |
| [`docs/prd/PRD.md`](docs/prd/PRD.md) | 產品需求 |
| [`docs/spec/SPEC.md`](docs/spec/SPEC.md) | 技術契約 |
| [`docs/spec/MODULE_DECOMPOSITION.md`](docs/spec/MODULE_DECOMPOSITION.md) | 模組拆解 |
| [`docs/spec/DECISIONS_AND_HANDOFF.md`](docs/spec/DECISIONS_AND_HANDOFF.md) | 決策與交接紀錄 |
| [`docs/tasks/TASK_PLAN.md`](docs/tasks/TASK_PLAN.md) | 任務拆解 T01–T17 |
| [`docs/DEVELOPMENT_WORKFLOW.md`](docs/DEVELOPMENT_WORKFLOW.md) | 流程／權限／角色／CR／UAT／Merge／Closeout 分界 |
| [`docs/SECURITY_POLICY.md`](docs/SECURITY_POLICY.md) | 共通資安政策（機密／憑證／P8a／威脅類別） |
| [`docs/CODING_STANDARDS.md`](docs/CODING_STANDARDS.md) | 風格／Ruff／Mypy／Coverage |
| [`docs/AGENT_INTEGRITY.md`](docs/AGENT_INTEGRITY.md) | 測試與驗收結果的記錄原則（Agent Integrity） |
| [`docs/VERIFICATION_PENDING.md`](docs/VERIFICATION_PENDING.md) | 待驗證事項（本案 VP 編號；Hooks＝VP-012） |
| [`docs/KNOWN_LIMITATIONS.md`](docs/KNOWN_LIMITATIONS.md) | 已知限制 |
| [`docs/ENGINEERING_BACKLOG.md`](docs/ENGINEERING_BACKLOG.md) | 技術債（含 DEFERRED） |
| [`docs/test/TDD.md`](docs/test/TDD.md)／[`TDD_STATUS.md`](docs/test/TDD_STATUS.md) | TDD 方法與真實執行狀態 |
| [`docs/test/VALIDATION_PLAN.md`](docs/test/VALIDATION_PLAN.md) | 驗收矩陣 |
| [`docs/BACKUP_AND_ARTIFACT_POLICY.md`](docs/BACKUP_AND_ARTIFACT_POLICY.md) | 備份／Temp 命名 §3／Temp Lifecycle §7（清理由 Owner／Archive Agent） |
| [`STANDARDS_VERSION.md`](STANDARDS_VERSION.md) | 規範版本、v1.2.0 Adoption、ENG-GOV-DELTA 追溯 |
| [`docs/audit/TEMPLATE_ADOPTION.md`](docs/audit/TEMPLATE_ADOPTION.md) | 母版導入對照與 Delta 登錄 |
| [`README_ADOPTION.md`](README_ADOPTION.md) | **歷史** v0.2.0-draft Overlay 導入紀錄（指向現行權威；不覆寫本 README） |
| [`.github/workflows/pytest.yml`](.github/workflows/pytest.yml) | CI 實際行為 |

### 原型參考

唯讀副本：`input/reference/stock_python_test_20261125.py`（gitignore；SHA 見 [`docs/audit/SOURCE_AUDIT.md`](docs/audit/SOURCE_AUDIT.md)）。

### 範圍備註

- 首版 P0：T01–T13 與適用之 T17；T14–T16 為 P1。
- D01／D04 等業務政策未核准前，不得假定已生效；D07／D08／D02 子集／D03 分項／D05-T13A 等已核准範圍見 SPEC／DECISIONS。
- 母版歷史 PASS／CI／CR **不是**本專案驗收結果。
