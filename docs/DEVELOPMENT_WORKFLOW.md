# Python Engineering Template — 品質開發流程（主文件）

本文件是本專案 **端到端品質開發流程** 的唯一正式來源。
產品／技術契約與測試方法分別以 PRD／SPEC／TDD 為準；誠信以 [`AGENT_INTEGRITY.md`](AGENT_INTEGRITY.md) 為準；待驗證登記以 [`VERIFICATION_PENDING.md`](VERIFICATION_PENDING.md) 為準。技術債見 [`ENGINEERING_BACKLOG.md`](ENGINEERING_BACKLOG.md)。資安共通政策見 [`SECURITY_POLICY.md`](SECURITY_POLICY.md)。

制度繼承自 trading_report SHA `0c0a65d2adc0362ccccf54cf7050750b702d3607`，已去除交易業務耦合。
Phase 3 Independent CR：**FAIL**（自訂 Quality Gate 已移出 v1.0 發布範圍；原報告不改寫）。

| 文件 | 職責 |
|---|---|
| `docs/DEVELOPMENT_WORKFLOW.md`（本檔） | PRD→TDD→Commit→Push→PR→CI→Review→UAT→Merge；風險導向隔離驗收；正式角色與 Closeout／封存分界 |
| `docs/SECURITY_POLICY.md` | 共通資安政策（機密／憑證／威脅類別／P8a／事件） |
| `docs/CODING_STANDARDS.md` | Python 風格、Docstring、Type Hints、Ruff／Mypy／Coverage |
| `docs/AGENT_INTEGRITY.md` | 驗收誠信、四態、anti-gaming、反過度工程 |
| `docs/VERIFICATION_PENDING.md` | 持久化待驗證事項與後續增補／重驗條件 |
| `docs/ENGINEERING_BACKLOG.md` | DEFERRED／EXPERIMENTAL 技術債 |
| `docs/KNOWN_LIMITATIONS.md` | 已知限制 |
| `docs/BACKUP_AND_ARTIFACT_POLICY.md` | 永久備份／暫存產物分類與 INDEX；**Temp 命名／導覽（§3）**；**Temp Lifecycle 方案 B（§7 唯一權威）** |
| `docs/prd/PRD.md` | 產品需求（專案填寫） |
| `docs/spec/SPEC.md` | 技術規格（專案填寫） |
| `docs/test/TDD.md` | TDD 方法 |
| `docs/test/TDD_STATUS.md` | **實際**測試結果 |
| `AGENTS.md` | 跨 Agent 入口 |
| `.github/workflows/pytest.yml` | GitHub Actions CI |
| `.cursor/rules/*.mdc` | Agent 精簡規則 |

若本檔與 Cursor Rule 衝突，以本檔為準並回報不一致處（工程驗收層標 `PENDING`，不得靜默採寬鬆解釋）。

---

## 1. 核心流程

```text
PRD / SPEC
    → TDD（RED → GREEN → REFACTOR → REGRESSION）
    → Git Commit
    → Git Push
    → Pull Request
    → GitHub Actions CI
    → Independent Code Review（契約要求時＝強制；見 §2.9／§2.12）
    → UAT／治理情境驗證（依任務契約；條件適用）
    → Owner Final Acceptance（契約／Merge 前要求時＝強制）
    → Merge（須明確授權；見 §2.9）
    → master CI
    → Closeout 文件
    → 永久證據封存及 BACKUP_INDEX 核對（可集中／可提前；非每個 PR 強制前置）
    → Temp 清理（僅 Owner 或 Owner Archive Agent；對象與條件見 Backup Policy §7）
    → 清理紀錄保存
```

- **本機 pytest 通過 ≠ GitHub CI Success ≠ 人工 UAT 通過 ≠ Independent CR ≠ Owner Final Acceptance**。
- 本機正式驗收＝成熟工具**逐項**通過（各記 exit code 與工程四態），**無**自訂 Overall PASS 聚合器。
- 工程驗收四態：`PASS`｜`FAIL`｜`PENDING`｜`N/A`（定義見 Integrity）。
- **任務契約（N-R1-01；Owner 2026-12-15 裁決，立即適用）：** 「任務契約」包含**既有正式權威文件**、**適用工程規範**及**當次 Owner 指令**，**不限於**當次 Prompt 所重述之內容。原有強制 Independent CR、必要 Owner Final Acceptance 及明確 Merge 授權要求，**不得**因 Prompt 未重述而免除；亦不得互相取代。本句僅釐清契約範圍，**不**新增第二套 CR 流程。
- **「適用時」邊界（N-05）：** 用語僅指**任務契約未要求**之條件項（例如部分文件-only 變更之產品 UAT）。**禁止** Agent 以「適用時」或「Prompt 未提及」自行略過契約已要求之 Independent CR、Owner Final Acceptance，或 Merge 授權。CI 綠燈**不得**推論可自行 Merge。
- **Merge 完成 ≠ Closeout 文件完成 ≠ 永久封存與清理責任全部完成**；三者分列，不得混用。已完成技術驗收（含 PR Merge／master CI）**不等於**永久封存或完整 Delta Adoption CLOSED。
- 永久證據封存**不是**所有 PR Merge 的強制前置條件。封存未完成時：如實記錄待辦；保留必要 Temp；不得宣稱封存完成；不得清理相關 Temp；**不**因此否定已完成之 Independent CR、CI 或 Owner Final Acceptance。
- 允許 Owner 於方便時集中封存及清理多個已完成任務。
- 正式角色見 **§1.1**；Temp 任務目錄／產物命名權威見 [`BACKUP_AND_ARTIFACT_POLICY.md`](BACKUP_AND_ARTIFACT_POLICY.md) **§3**；Temp 清理執行者見同檔 **§7**。

### 1.1 正式角色與責任

本節定義跨專案通用之工程角色。不另建第二套驗收制度；四態、Independent CR、Owner Acceptance、SHA 追溯仍以既有權威為準。

#### Implementation Agent（實作角色）

**負責：** 需求與規格分析；文件／程式實作；TDD、Regression 與必要品質檢查；經授權之 Commit、Push、PR；經 Owner 正式授權之 Merge；Merge 後 master CI 核對；Closeout 文件及工程狀態更新（含永久封存與暫存清理狀態欄，見 §2.12）；將必要工程證據輸出至**授權 Temp 工作區**；提出待清理目錄清單與封存需求說明。

**不得：** 以自我檢查冒充 Independent CR；擅自更新私人 `BACKUP_INDEX` 或寫入私人 Backup Root；執行正式結案後之例行 Temp 清理（移交 Owner／Owner Archive Agent）。

#### Independent CR Agent（獨立審查角色）

**負責：** 獨立 Code Review；依風險選擇隔離環境；必要獨立 Regression；治理情境及適用驗收條件核對；Findings、Notes、剩餘風險及審查結論；完整審查報告與執行證據；Evidence Index、受驗 SHA、環境資訊、必要檔案及 SHA-256 清單；將審查證據輸出至授權 Temp 供移交。

**不得：** 擅自修復 Findings；修改受審 Repository；代替 Owner 作正式驗收裁決；因審查而取得私人 Backup 存取權；執行結案 Temp 清理。

#### Owner Archive Agent（Owner 授權封存與清理角色）

於 Owner 指定之**可信執行環境**啟用，屬既有 Owner 授權下之**執行角色**，**不是**新的工程驗收或決策角色。沿用 Owner 可信執行環境及既有 Backup 權限，不另建立憑證或存取制度。

**負責：** 接收 Implementation／Independent CR 產出之工程證據；核對報告、索引、受驗版本及完整性；使用 Owner 指定之唯一 Backup Root；依 SHA-256 去重與 Canonical Evidence 完成永久封存；逐檔核對來源與目的地 SHA-256；追加／更新私人 `BACKUP_INDEX`；保存 Merge、master CI、Final Acceptance、Closeout 等必要證據；依 Backup Policy §7 核對清理條件並執行符合條件之可重建 Temp 清理；保存清理紀錄及容量觀察。

**不得：** 代替 Owner 作 Final Acceptance、風險接受、正式發布或其他授權裁決；因具較高技術權限即推論已取得所有操作授權；直接執行低權限開發身分可任意修改之未受信任程式、Hooks 或 venv 作為正式封存／清理依據（對齊 [`SECURITY_POLICY.md`](SECURITY_POLICY.md) REQ-P8／P8a）。

#### Owner 本人

**負責：** 工程契約與規格裁決；Final Acceptance；Findings 與剩餘風險裁決；Git 與各階段授權；指定可信執行環境；指定唯一 Temp Root 與 Backup Root；核准延後項目、正式 Release 及下游 Adoption。

**最終決策權不得由任何 Agent 代行。**

#### 執行帳號與 Git 操作分工（精簡）

1. **開發帳號**（Owner 指定之日常開發身分）：在任務授權下執行一般開發、本機 Commit、Push、遠端分支、PR、CI 觀察、Independent CR，以及經 Owner 明確授權之 Merge。
2. **不得**僅因變更 `.github/workflows` 或其他 CI／Hook 設定檔，就要求切換至 Owner 管理帳號或改由管理帳號代為 Push／開 PR。
3. **Owner 管理帳號**主要用於：永久封存、私人 `BACKUP_INDEX`、復原驗證、Temp 清理，以及確實需要較高 NTFS／系統權限之操作（可由 Owner 本人或 Owner Archive Agent 於可信環境執行）。
4. **憑證分界**：允許使用 **Owner 核發、限定於指定開發身分與授權 Git 操作**之開發憑證（[`SECURITY_POLICY.md`](SECURITY_POLICY.md) §3.3；本案 OD-01／2026-12-15 沿用母版 2026-12-14 窄範圍裁決）；**禁止** Agent 擅自取得、自製或擴大個人／高權限 Token（REQ-C2）；COND-C5 廣域／第二套制度仍 DEFERRED（同節第 2 點）。

---

## 2. 各階段要求

### 2.1 PRD / SPEC

增量修改；未決決策不得由 Agent 自行假定。

### 2.2 TDD

見 [`docs/test/TDD.md`](test/TDD.md)。不得虛構歷史；不得用正式／敏感生產資料做自動化測試。

### 2.3–2.5 Git Commit / Push / PR

- Commit：`add|fix|restruct|test|doc`＋繁中（`commit-rule.mdc`）。
- Agent 僅在明確授權時 Commit；不得自行 Push／PR／Merge。
- **禁止 Force Push（無例外）**。
- 不得擅自使用**個人** Token，或擅自擴大寫入權限。Owner 核發之開發憑證、於指定開發帳號執行已授權之 Push／PR／Merge，**不**視為「擅自使用個人 Token」。
- Workflow／CI YAML 變更之 Push／PR：仍由**開發帳號**在授權下執行；**不**因此改走 Owner 管理帳號。
- 於授權之 Commit／Push／PR／Merge 階段，同步更新任務文件、`TDD_STATUS`／CR／Pending 等**現況摘要**，使其與實際 Git／測試狀態一致（見 §2.11）。

### 2.6 GitHub Actions CI

以 [`.github/workflows/pytest.yml`](../.github/workflows/pytest.yml) 為準。

| 項目 | 內容 |
|---|---|
| 權限 | `contents: read` |
| Jobs | lint（ruff＋format）、mypy、pytest＋coverage（以 YAML 為準） |
| Python | **3.11** |

未實際跑過的遠端 CI：工程驗收層標 **`PENDING`**（Reason 可註原用語 `NOT_RUN`）；不得標 `PASS`。
歷史文件中的 `NOT_RUN` 原文可保留為證據用語。CI ≠ UAT ≠ CR。

### 2.7 Code Review

結論：`PASS`／`PASS WITH NOTES`／`FAIL`。
Finding 欄位：Finding ID、Severity、File、Line、Evidence、Violated Rule、Risk、Required Fix、Verification Method。
Reviewer 未授權不得改碼或 Merge。
實作 Agent **不得**以自我檢查冒充 Independent CR。
涉及 I/O、Web、SQL、匯出、路徑、憑證或部署之變更，Reviewer 應對照 [`SECURITY_POLICY.md`](SECURITY_POLICY.md) §6／§3 列出適用 Finding（引用控制 ID）。

### 2.7.1 Independent CR 證據移交

Independent CR 完成後，審查方應於授權 Temp 工作區交付至少：

1. 審查報告（結論、Findings、Notes、剩餘風險）。
2. Evidence Index（含受驗 SHA、環境、命令摘要）。
3. 必要原始執行紀錄或可追溯引用。
4. 檔案清單與各檔 SHA-256。
5. 待 Owner／Owner Archive Agent 封存之說明（含是否可重建環境）。

移交後，**不得**由 Implementation／Independent CR Agent 自行刪除該 Temp 中待封存證據。封存與清理見 [`BACKUP_AND_ARTIFACT_POLICY.md`](BACKUP_AND_ARTIFACT_POLICY.md)。

### 2.8 UAT

pytest 全綠不能取代 UAT。隔離：`output/uat_<主題>/`、`data/uat/<主題>/`；禁止寫正式資料路徑。
UAT 個別項目結果使用工程四態；整體結論欄位語意見 UAT 範本（不得與工程四態混用為 Overall 聚合器）。
凡涉及資料、登入、匯入匯出、本機／遠端服務者，UAT 清單應對照 [`SECURITY_POLICY.md`](SECURITY_POLICY.md) 含適用資安列（見 `test/templates/UAT_TEMPLATE.md`）。
**本案固定行情／真實資料 UAT** 之隔離與證據要求見 §2.10「真實／固定行情 UAT」列及產品驗收文件；不得因本節資安增補而削弱既有固定行情契約。

### 2.9 Merge

規格＋TDD／本機成熟工具＋CI＋**Independent CR（任務契約要求時＝強制；契約範圍見 §1 N-R1-01，Agent 不得自行略過）**＋UAT（依任務契約；條件適用）＋**Owner Final Acceptance／使用者明確授權（不得自行略過，亦不得以 CR 取代）**。合併後核對 SHA／PR／master／CI。

**禁止：** 僅因 CI SUCCESS、PR 表面清潔、文件標「適用時」，或**當次 Prompt 未重述**既有強制驗收要求，即自行 Merge；未完成契約要求之 Independent CR 或 Owner Acceptance／Merge 授權時，工程層不得宣稱可合併。Independent CR 與 Owner Final Acceptance／Merge 授權**不得**互相取代。

### 2.10 風險導向獨立驗收環境（Isolated Verification）

依**風險**選擇隔離程度；**不**預設一律 Full Clean Clone。  
UAT 路徑見 §2.8 與 [`test/templates/UAT_TEMPLATE.md`](test/templates/UAT_TEMPLATE.md)；TDD 見 [`test/TDD.md`](test/TDD.md)；Temp／Backup／清理權威見 [`BACKUP_AND_ARTIFACT_POLICY.md`](BACKUP_AND_ARTIFACT_POLICY.md)（含 §7 例行 Temp 清理；執行者＝Owner／Owner Archive Agent）。

| 驗證目的 | 建議隔離 | 必要內容 | 明確限制 |
|---|---|---|---|
| 日常 TDD／局部 RED–GREEN | 開發工作區＋`tmp_path`／合成測資 | 受測程式＋測試 | ≠ Independent CR／正式 UAT |
| 單一 Runner／固定資料重播 | Targeted Copy、Git Archive、Sparse，或 Backup runners＋獨立 install | runner／oracle／輸入契約資料；受驗 SHA 可追溯 | 無完整範圍時不得宣稱 Full Regression／Full CR |
| 局部缺失診斷 | 輕量抽出相關檔 | 相關路徑＋鎖定依賴版本 | 不可冒充完整正式驗收 |
| 本機完整工具回歸（非 CR） | Worktree 或 clone；獨立 `.venv`；**可**共用 uv Cache | 全樹必要原始碼＋`uv.lock`＋成熟工具 | 須記錄 SHA；≠ 遠端 CI |
| **Final Independent CR** | **優先 Clean Clone**（允許 **shallow** @ Candidate）；獨立 `.venv`；共用 uv Cache 可接受 | 完整必要程式／測試／文件／鎖定依賴；Base→Candidate 比對；與 CI Head 核對 | **局部抽樣 ≠ Full CR**；不得與正式專案共用正在使用的 venv |
| 真實／固定行情 UAT | 隔離環境＋授權測資；產出進 Backup | 受驗 SHA、獨立預期／oracle、報告、Manifest | 不寫正式資料；不把真實行情提交 PUBLIC repo |
| CI | 遠端 Job 各自環境 | 以 YAML 為準 | **不代表**本機已完成安全隔離 |
| 平行開發 | Git Worktree | 共享 `.git` 物件 | ≠ OS 沙箱；正式 CR 仍宜另建 Clean Clone |
| Database Migration／高風險 | 獨立 DB／Container／VM 等 | 經授權之隔離目標 | 禁未授權碰正式 DB |

共通強制：

- Worktree／Clean Clone／Temp **≠** OS 安全沙箱。  
- **禁止**未授權讀寫正式／敏感生產資料庫或正式資料路徑；**禁止**未授權對正式 DB 執行 Migration。  
- 驗收前檢查：外部路徑、環境變數、私人測資、獨立 venv、DB／產出路徑是否隔離。  
- 空間成本主要常在 `.venv`：優先用共用 uv Cache＋驗後依 Backup Policy §7 清理 Temp；**不得**為省少量原始碼而降低正式 CR／UAT 範圍或獨立性，或增加無益複雜度。  
- 邏輯目錄大小加總（尤 hardlink）**≠** 可釋放實際磁碟空間（見 Backup Policy §7.4）。  
- 缺環境或權限 → 相關項 **`PENDING`**（[`VERIFICATION_PENDING.md`](VERIFICATION_PENDING.md)）；不停止其他可完成工作。  
- 局部驗證 **不得**冒充完整 Regression、Independent CR 或正式 UAT。

### 2.11 任務現況摘要、版本識別與文件同步

跨任務共通規則（由 OR-T04-N4 暴露之落差補齊；不寫入任務特有業務內容）：

1. **現況摘要一致性**：任務／TDD／CR 現況摘要須反映**最新已驗證**之工程狀態（含通過數、覆蓋率、任務狀態、是否已 Commit／Push／PR）。過時摘要不得假裝為當前狀態。
2. **歷史證據保留**：RED／FAIL／CR／UAT／修復紀錄採**追加**；不得以最新 PASS 覆寫或刪除歷史 FAIL／證據列。
3. **階段同步**：授權完成 Commit、Push、PR、Merge 時，應同步相關任務與驗收文件；缺同步則文件層標不一致並於報告中明示。
4. **版本識別（用語）**｜適用時點：
   - **Implementation SHA**：實作（含必要修復）已落地之 Commit。
   - **Reviewed SHA**：Independent CR／Owner 明確指定之受審 Commit。
   - **Candidate HEAD**／**Candidate SHA**：準備送審／開 PR／正式驗收之分支 tip（可含後續文件 Closeout tip；須與受驗產品 Candidate 區分）。
   - **CI Head SHA**：遠端 CI 實際建置之 `headSha`（須與 Candidate／PR Head 核對）。
   - **Merge SHA**：合併進預設分支後之 Merge Commit。
   - **Final master／Closeout SHA**（適用時）：Closeout 文件同步後之 master tip（≠ 自動等於受驗產品 Candidate）。
5. **正式驗收追溯**：Independent CR／UAT／產品驗收證據須能指向實際受驗版本（通常為 Candidate／Reviewed／CI Head）；本機通過或 Development CR **≠** 上述正式驗收完成。不得將不同 Candidate 的驗證結果混用。
6. **避免自指循環**：文件**不得**要求在「即將建立的同一 Commit」內容中預填該 Commit 自身 SHA。可先記錄既有 Implementation／Reviewed SHA，Candidate／Closeout SHA 於 Commit 完成後以 PR、後續附記或報告登錄（同類原則見 T01 對 content-hash 循環之處理）。
7. **文件-only tip**：相對已受驗產品 Candidate 之 diff 應可證明僅含授權文件／追溯差異；不得夾帶未審查產品變更。

任務規劃宜以**具獨立交付價值、可獨立驗收**的範圍拆分；完成必要驗收後**適時 Closeout**，再依 Backup Policy 辦理證據封存與（由 Owner／Owner Archive Agent 執行之）§7 Temp 清理。  
**禁止**為釋放硬碟而提前宣告 CLOSED；**不**強制固定每日／每週 Closeout 次數。  
Temp 任務目錄／工程產物命名與導覽權威見 [`BACKUP_AND_ARTIFACT_POLICY.md`](BACKUP_AND_ARTIFACT_POLICY.md) **§3**（ENG-GOV-DELTA／PR-3 導入後）；本檔**不**另立第二命名權威。歷史證據路徑與既有目錄名稱**不**因本引用而改寫。

### 2.12 Owner Final Acceptance、Merge、Closeout 與封存分界

| 階段 | 完成意義 | 不代表 |
|---|---|---|
| Owner Final Acceptance | Owner 接受候選進入合併／發布路徑（依**任務契約**—含權威文件／工程規範／當次 Owner 指令，見 §1 N-R1-01；契約要求時 Agent **不得**自行略過） | 不代表已封存或已清 Temp；不代表可自行 Merge；不以 CR 取代 FA |
| Merge | 變更進入預設分支（須明確授權；見 §2.9） | 不代表 Closeout 文件或封存完成；不以 FA 自動等同 Merge 授權（仍須明示） |
| Closeout 文件 | 工程狀態／文件已同步到結案點 | 不代表永久封存或 Temp 已清 |
| 永久封存＋INDEX 核對 | 必要證據在唯一 Backup Root 且 INDEX 一致 | 不代表 Temp 已清；完整性核對 ≠ 復原驗證 |
| Temp 清理 | 對象符合 Backup §7「自行建立＋已移交」且 §7.3 全滿足後，由 Owner／Owner Archive Agent 清理 | 不代表歷史 Temp 已授權清理；方案 B ≠ 可刪 Backup／Project／Cache／他專案 |

Closeout **必須**明確記錄永久封存及暫存清理狀態。尚未完成者應標工程四態之 **`PENDING`**（或等價待辦記述），**不得**以 `PASS` 或 `N/A` 掩蓋待辦。
根目錄 README 導覽宜於適當時機與實際進度／待辦／基準一致（含封存與 Temp 清理後避免明顯過時狀態）；細節見 [`AGENTS.md`](../AGENTS.md)（**不**另建 README 專用流程，**不**為個別狀態變更反覆開 Closeout PR）。

封存可提前或 Merge 後集中。未完成封存時相關 Temp **禁止**清理。

---

## 3. Agent 權限邊界（強制）

| 動作 | 預設 | 例外 |
|---|---|---|
| 讀取規格／程式／測試 | 允許 | — |
| 修改程式／測試 | 任務授權範圍內 | 不得放寬門檻或契約 |
| 本機 Commit | **禁止** | 使用者明確要求 |
| Push | **禁止** | 使用者明確要求（仍不得 Force） |
| Force Push／改寫遠端 Git 歷史 | **禁止** | **無例外** |
| PR／Merge | **禁止** | 使用者明確要求 |
| 擅自使用個人 Token／擅自擴大寫入 | **禁止** | 無例外（≠ 禁止使用 Owner 核發之開發憑證於已授權 Git 操作） |
| 啟動 DEFERRED Backlog | **禁止** | Owner 明確授權 |
| 讀寫正式／敏感生產資料 | **禁止** | 使用者明確本機驗收指示 |
| 自行建立 Git Tag／冒充 Independent CR | **禁止** | Owner 明確授權（CR 另指派） |
| **刪除／搬移 Backup、Project Root、共用 uv Cache、他專案** | **禁止** | **僅** Owner 明示授權（**無**方案 B 預授權；Archive 角色／一般任務授權／CI 綠燈 **不得**解讀為解除本禁） |
| 例行清理可重建 Temp（結案／方案 B） | **禁止**（Implementation／Independent CR Agent） | 僅 **Owner** 或 Owner 明確指定之 **Owner Archive Agent**；且對象符合 Backup §7「自行建立＋已移交」並 §7.3 **全部**滿足 |
| 清理 Backup／歷史 Temp／他專案 | **禁止** | Owner 明示授權（歷史 Temp 須 §7.5 清單授權；≠ 方案 B） |
| 寫入私人 Backup Root／更新私人 BACKUP_INDEX | **禁止**（Implementation／Independent CR） | Owner 或 Owner Archive Agent（任務授權範圍內） |

### 3.1 資安政策

共通資安要求（資料分類、機密與憑證、安全程式設計、可信正式執行、事件處理）見 [`SECURITY_POLICY.md`](SECURITY_POLICY.md)。

本節「擅自使用個人 Token／擅自擴大寫入｜禁止｜無例外」維持有效。Owner 核發開發憑證於開發帳號執行已授權 Git，依 [`SECURITY_POLICY.md`](SECURITY_POLICY.md) §3.3（本案 OD-01／2026-12-15 沿用）第 1 點；COND-C5 **其餘廣域／第二套制度**仍 **DEFERRED**（同節第 2 點）。不得以更名規避 DEFERRED；不得將 DEFERRED 解釋為禁止已核發開發憑證之授權 Push／PR／Merge。

技術能力（環境上做得到）**不等於**任務授權；禁止繞過權限（含未授權切換管理帳號、另開高權限 Token）。正式／準正式執行須同時具備適用驗收，以及防止未授權修改之凍結／隔離條件（見該政策 REQ-P8／P8a）。**不得**將已受驗 Git SHA 單獨視為可信正式執行完成。資安事件**不得**擴大 Agent 權限。

---

## 4. 三種「通過」的定義

| 名稱 | 意義 | 不代表 |
|---|---|---|
| 本機成熟工具通過 | 上列 ruff／format／mypy／pytest 各 exit 0，且各項工程狀態可標 `PASS` | 不代表 CI；不代表 UAT；不是 Overall 聚合 |
| GitHub CI Success | YAML 必要 Job 皆過 | 不代表 UAT；不代表可自動 Merge |
| 人工 UAT | 使用者驗收並留證據 | 不因工具全綠自動成立 |

---

## 5. 本機最小檢查表

1. [ ] 已讀 PRD／SPEC／TDD／Integrity／Pending／Backlog／Security Policy（若相關）
2. [ ] RED／GREEN／REFACTOR（適用時）真實紀錄
3. [ ] `uv run --locked ruff check .` exit 0
4. [ ] `uv run --locked ruff format --check .` exit 0
5. [ ] `uv run --locked mypy` exit 0
6. [ ] `uv run --locked pytest` exit 0
7. [ ] `TDD_STATUS.md` 已更新真實結果
8. [ ] 無法完成的驗證已寫入 `VERIFICATION_PENDING.md`
9. [ ] 使用者授權後才 Commit／Push／PR／Merge
10. [ ] **證據移交／清理清單**（Closeout 適用時）：已將必要證據輸出至授權 Temp；已列出待清理路徑、用途、可否重建、對應 SHA 與尚未完成事項；Closeout 已記錄永久封存與暫存清理狀態（未完成者不得以 `PASS`／`N/A` 掩蓋）；**未**自行執行結案 Temp 清理（清理由 Owner／Owner Archive Agent 依 Backup Policy §7 辦理）
11. [ ] 已對照 [`SECURITY_POLICY.md`](SECURITY_POLICY.md)：無機密入庫；適用威脅面已在測試或 Code Review 覆蓋，或已依四態如實記錄（未授權掃描不得充當通過）

---

## 6. 文件維護

權威不雙重維護。表格與 YAML 衝突時以 YAML 為準並修正本檔。Class C 證據不覆寫史實，僅追加後補。
工程驗收狀態模型以 [`AGENT_INTEGRITY.md`](AGENT_INTEGRITY.md) 為準；待驗證清單以 [`VERIFICATION_PENDING.md`](VERIFICATION_PENDING.md) 為準；資安政策以 [`SECURITY_POLICY.md`](SECURITY_POLICY.md) 為準。
