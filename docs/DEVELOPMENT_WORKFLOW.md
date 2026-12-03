# Python Engineering Template — 品質開發流程（主文件）

本文件是本專案 **端到端品質開發流程** 的唯一正式來源。
產品／技術契約與測試方法分別以 PRD／SPEC／TDD 為準；誠信以 [`AGENT_INTEGRITY.md`](AGENT_INTEGRITY.md) 為準；待驗證登記以 [`VERIFICATION_PENDING.md`](VERIFICATION_PENDING.md) 為準。技術債見 [`ENGINEERING_BACKLOG.md`](ENGINEERING_BACKLOG.md)。

制度繼承自 trading_report SHA `0c0a65d2adc0362ccccf54cf7050750b702d3607`，已去除交易業務耦合。
Phase 3 Independent CR：**FAIL**（自訂 Quality Gate 已移出 v1.0 發布範圍；原報告不改寫）。

| 文件 | 職責 |
|---|---|
| `docs/DEVELOPMENT_WORKFLOW.md`（本檔） | PRD→TDD→Commit→Push→PR→CI→Review→UAT→Merge；風險導向隔離驗收 |
| `docs/CODING_STANDARDS.md` | Python 風格、Docstring、Type Hints、Ruff／Mypy／Coverage |
| `docs/AGENT_INTEGRITY.md` | 驗收誠信、四態、anti-gaming、反過度工程 |
| `docs/VERIFICATION_PENDING.md` | 持久化待驗證事項與後續增補／重驗條件 |
| `docs/ENGINEERING_BACKLOG.md` | DEFERRED／EXPERIMENTAL 技術債 |
| `docs/KNOWN_LIMITATIONS.md` | 已知限制 |
| `docs/BACKUP_AND_ARTIFACT_POLICY.md` | 永久備份／暫存產物分類與 INDEX |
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
    → Code Review
    → UAT
    → Merge
```

- **本機 pytest 通過 ≠ GitHub CI Success ≠ 人工 UAT 通過**。
- 本機正式驗收＝成熟工具**逐項**通過（各記 exit code 與工程四態），**無**自訂 Overall PASS 聚合器。
- 工程驗收四態：`PASS`｜`FAIL`｜`PENDING`｜`N/A`（定義見 Integrity）。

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
- 不得擅自使用個人 Token 或擴大寫入權限。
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

### 2.8 UAT

pytest 全綠不能取代 UAT。隔離：`output/uat_<主題>/`、`data/uat/<主題>/`；禁止寫正式資料路徑。
UAT 個別項目結果使用工程四態；整體結論欄位語意見 UAT 範本（不得與工程四態混用為 Overall 聚合器）。

### 2.9 Merge

規格＋TDD／本機成熟工具＋CI＋CR＋UAT（適用時）＋**使用者明確授權**。合併後核對 SHA／PR／master／CI。

### 2.10 風險導向獨立驗收環境（Isolated Verification）

依**風險**選擇隔離程度；**不**預設一律 Full Clean Clone。  
UAT 路徑見 §2.8 與 [`test/templates/UAT_TEMPLATE.md`](test/templates/UAT_TEMPLATE.md)；TDD 見 [`test/TDD.md`](test/TDD.md)；Temp／Backup／清理權威見 [`BACKUP_AND_ARTIFACT_POLICY.md`](BACKUP_AND_ARTIFACT_POLICY.md)（含 §7 例行 Temp 清理預授權）。

| 驗證目的 | 建議隔離 | 必要內容 | 明確限制 |
|---|---|---|---|
| 日常 TDD／局部 RED–GREEN | 開發工作區＋`tmp_path`／合成測資 | 受測程式＋測試 | ≠ Independent CR／正式 UAT |
| 單一 Runner／固定資料重播 | Targeted Copy、Git Archive、Sparse，或 Backup runners＋獨立 install | runner／oracle／輸入契約資料；受驗 SHA 可追溯 | 無完整範圍時不得宣稱 Full Regression／Full CR |
| 局部缺失診斷 | 輕量抽出相關檔 | 相關路徑＋鎖定依賴版本 | 不可冒充完整正式驗收 |
| 本機完整工具回歸（非 CR） | Worktree 或 clone；獨立 `.venv`；**可**共用 uv Cache | 全樹必要原始碼＋`uv.lock`＋成熟工具 | 須記錄 SHA；≠ 遠端 CI |
| **Final Independent CR** | **優先 Clean Clone**（允許 **shallow** @ Candidate）；獨立 `.venv`；共用 uv Cache 可接受 | 完整必要程式／測試／文件／鎖定依賴；Base→Candidate 比對；與 CI Head 核對 | **局部抽樣 ≠ Full CR**；不得與正式專案共用正在使用的 venv |
| 真實／固定行情 UAT | 隔離環境＋授權測資；產出進 Backup | 受驗 SHA、獨立預期／oracle、報告、Manifest | 不寫正式資料；不把真實行情提交 PUBLIC repo |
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

任務規劃宜以**具獨立交付價值、可獨立驗收**的範圍拆分；完成必要驗收後**適時 Closeout**，再依 Backup Policy §7 清理可重建 Temp。  
**禁止**為釋放硬碟而提前宣告 CLOSED；**不**強制固定每日／每週 Closeout 次數。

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
| 個人 Token／擴大寫入 | **禁止** | 無例外 |
| 啟動 DEFERRED Backlog | **禁止** | Owner 明確授權 |
| 讀寫正式／敏感生產資料 | **禁止** | 使用者明確本機驗收指示 |
| 自行建立 Git Tag／冒充 Independent CR | **禁止** | Owner 明確授權（CR 另指派） |
| 刪除 Backup／Project／uv Cache／他專案 | **禁止** | Owner 明示授權（無預授權） |
| 例行清理可重建 Temp | **禁止**（預設） | 僅當 [`BACKUP_AND_ARTIFACT_POLICY.md`](BACKUP_AND_ARTIFACT_POLICY.md) §7 條件**全部**滿足（方案 B 預授權） |
| 清理 Backup／歷史 Temp／他專案 | **禁止** | Owner 明示授權（歷史 Temp 須清單授權） |

---

## 4. 三種「通過」的定義

| 名稱 | 意義 | 不代表 |
|---|---|---|
| 本機成熟工具通過 | 上列 ruff／format／mypy／pytest 各 exit 0，且各項工程狀態可標 `PASS` | 不代表 CI；不代表 UAT；不是 Overall 聚合 |
| GitHub CI Success | YAML 必要 Job 皆過 | 不代表 UAT；不代表可自動 Merge |
| 人工 UAT | 使用者驗收並留證據 | 不因工具全綠自動成立 |

---

## 5. 本機最小檢查表

1. [ ] 已讀 PRD／SPEC／TDD／Integrity／Pending／Backlog（若相關）
2. [ ] RED／GREEN／REFACTOR（適用時）真實紀錄
3. [ ] `uv run --locked ruff check .` exit 0
4. [ ] `uv run --locked ruff format --check .` exit 0
5. [ ] `uv run --locked mypy` exit 0
6. [ ] `uv run --locked pytest` exit 0
7. [ ] `TDD_STATUS.md` 已更新真實結果
8. [ ] 無法完成的驗證已寫入 `VERIFICATION_PENDING.md`
9. [ ] 使用者授權後才 Commit／Push／PR／Merge
10. [ ] **Temp Cleanup**（Closeout／Completion 適用時）：已依 Backup Policy §7 完成例行清理，或標 **`N/A`** 並說明原因（例如任務未 CLOSED、證據未封存、非本輪自建 Temp）

---

## 6. 文件維護

權威不雙重維護。表格與 YAML 衝突時以 YAML 為準並修正本檔。Class C 證據不覆寫史實，僅追加後補。
工程驗收狀態模型以 [`AGENT_INTEGRITY.md`](AGENT_INTEGRITY.md) 為準；待驗證清單以 [`VERIFICATION_PENDING.md`](VERIFICATION_PENDING.md) 為準。
