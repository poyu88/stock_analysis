# Backup and Artifact Policy

本檔為**備份與產物分類**及 **Temp 生命週期（方案 B）** 的權威來源（精簡）。  
本機實際絕對路徑僅記載於 Owner 本機設定與私人 `BACKUP_INDEX.md`；**不得**將私人絕對路徑硬編碼進本 Repository 其他通用文件。

流程／權限仍以 [`DEVELOPMENT_WORKFLOW.md`](DEVELOPMENT_WORKFLOW.md) 為準；誠信以 [`AGENT_INTEGRITY.md`](AGENT_INTEGRITY.md) 為準。  
命名與任務目錄權威見本檔 **§3**；清理權威見本檔 **§7**（含 ENG-GOV-DELTA／PR-2 R1 對象／執行者分列）。  
**ENG-GOV-DELTA／PR-3**：§1～§3 對齊上游 `python-engineering-template@8d69dfa…`（ADOPT／ADAPT）；**不得**以 Upstream 整檔覆蓋 §7 之 PR-2 R1 修復。

---

## 1. 唯一根目錄

1. Owner 指定**唯一永久備份根**（Backup Root）。  
2. Owner 指定**唯一暫存根**（Temp Root）。  
3. 各 Repository 使用**專案名稱**作為下一層子目錄。  
4. **禁止** Agent 擅自建立其他永久備份根目錄。  
5. Owner 可於唯一 Temp Root 內配置**長期授權**之開發／審查暫存工作區；各 Repository 使用專案子目錄，再依任務建立工作目錄。  
6. 長期工作區適用：Clean Clone、Worktree、Independent CR、Regression、UAT、獨立 venv、工程報告、證據移交及其他可重建暫存產物。  
7. 不得將長期工作區綁定為僅允許單次 ICR、特定日期或固定任務名稱；在已授權工作區內建立符合任務範圍之子目錄，無須每次重新申請作業系統目錄權限。  
8. 技術寫入能力 **≠** 任務操作授權；不得因此擴大至歷史 Temp、其他專案、私人 Backup、正式營運資料，或未獲授權之 Agent Store／Temp 重新整理。  
9. 不強制每次開發或驗收重建完整環境；維持風險導向隔離及安全環境重用。實際路徑僅記載於 Owner 本機設定與私人 `BACKUP_INDEX.md`；**不得**於通用規範硬編碼私人絕對路徑。  
10. **OD-04／ACL**：本節為**政策導入**。OD-04 仍 **PENDING** 時，不代表實際 ACL 已配置，亦**不得**自行提升權限、寫入尚未授權之 Temp Root，或宣稱長期工作區實體已就緒。

## 2. 永久 vs 可重建

| 永久保存 | 不作為永久備份 |
|---|---|
| Independent CR／RCA／UAT 報告、Owner Acceptance／Final Acceptance 與裁決、Findings 與原始 FAIL／修復歷史、品質工具原始執行紀錄、治理情境與必要測試證據、受驗 SHA／PR／CI／版本追溯、Runner／Oracle／Manifest／環境資訊、Evidence ID／Backup ID／SHA-256、Merge／Closeout 紀錄、清理紀錄、被移出之實驗程式 | Clean Clone、可重建 Worktree、mutation 工作副本、`.venv`、cache、可重生 runners 工作目錄 |

原則：

- **一個專案只有一個永久備份根。**  
- **已有相同 SHA-256 的資料，不重複備份。**  
- **歷史證據永久保留；可重新生成的環境不永久保存。**  
- **Backup／正式 Repository／共用 Cache／他專案之搬移與刪除**，必須有路徑對照及 **Owner 明示授權**（不在例行 Temp 預授權範圍）。  
- **可重建 Temp** 之例行清理依本檔 §7（方案 B）；執行者僅 **Owner** 或 **Owner Archive Agent**；不得以「任務 CLOSED」或目錄名稱單獨推定可刪。  
- 來源與目的地 SHA-256 一致僅代表封存內容**完整性核對**，**不得**直接宣稱已完成實際復原驗證；完整性與復原實測必須分開記錄。

## 3. 命名與索引

本節為**專案 Temp 工作區**之通用任務目錄／工程產物命名與導覽權威（精簡）。  
流程／角色／隔離仍以 [`DEVELOPMENT_WORKFLOW.md`](DEVELOPMENT_WORKFLOW.md) 為準；清理仍以本檔 **§7** 為準。  
**不得**另建第二套永久索引、自動分類服務或自訂管理工具。  
**不得**於通用規範硬編碼個別產品絕對路徑、Windows 帳號、特定 IDE；任務識別沿用本案既有 **TXX**、**ENG** 或已存在之任務 ID。

### 3.1 任務目錄

專案 Temp 工作區下，**後續新增**工程任務目錄統一採用：

```text
YYYYMMDD_任務識別_任務名稱
```

1. **日期**：任務實際開始日期（`YYYYMMDD`）。  
2. **任務識別**：沿用各專案既有制度（本案含 TXX／ENG／既有任務 ID）；**不**新增強制編號制度。  
3. **集中原則**：同一任務之需求、實作、TDD、Regression、Independent CR、UAT、Acceptance、Closeout 及封存移交資料，原則上維持同一任務識別與證據導覽。  
4. **跨日／多階段**：維持原任務識別與目錄；**不得**因日期或工程階段改變而另建平行任務目錄。  
5. **獨立性不削弱**：本命名規範**不得**降低既有 Independent CR 獨立性、環境隔離及角色權限要求；**不得**因此合併實作者與 Independent CR 的隔離工作區。

歷史建議型式 `YYYYMMDD_phase_action` 僅適用既有目錄辨識；**新開任務**改採本節 `YYYYMMDD_任務識別_任務名稱`。

### 3.2 檔案命名與扁平化

任務目錄內原則上採**單層**結構。一般工程產物命名：

```text
YYYYMMDD_序號或階段_文件用途.副檔名
```

1. **日期**：該檔**實際產出日期**（跨日任務仍留在原任務目錄時，新增檔案日期取產出日，**不是**任務開始日）。  
2. **序號或階段**：可用流水號；多階段任務可使用 `S01`、`S02` 等識別，必要時附 PR、Candidate SHA、Reviewed SHA 或版本資訊。  
3. **固定檔名例外**：`README.md`、Manifest、Evidence Index、SHA-256 清單，以及工具契約要求之固定檔名，可維持原始名稱。  
4. **版本保留**：同名或不同版本證據須保留歷史，**禁止覆寫**；不強制固定序號或檔案數量。  
5. **扁平化界限**：單層檔名便於導覽與移交；**不得**因此合併 Independent CR 工作區、削弱隔離，或改變角色權限。

### 3.3 子資料夾使用原則

1. 能以檔名辨識用途者，**不**增加目錄層級。  
2. **不得**為各工程階段強制建立子資料夾。  
3. 僅於實際需要時建立，例如：Git Worktree／Clean Clone、獨立 venv 或隔離執行環境、大量測試產物、必須保留原始結構的證據包，或其他有實際結構需求的工程產物。  
4. **可重用執行環境**與一般工程文件應明確區分。  
5. **不**建立無用途空目錄；**不**迫使重建既有安全且適用的環境。

### 3.4 Temp 根目錄 README 導覽

1. 專案 Temp 工作區根目錄以 `README.md` 提供任務導覽。  
2. 個別任務**有實際需要時**才建立 `README.md`，記錄任務及階段、重要文件、PR／SHA、工程狀態、封存狀態及後續接續位置。  
3. README **僅為導覽**，不取代私人 `BACKUP_INDEX`、Evidence Index 或正式驗收證據。  
4. **不**建立第二套永久索引。  
5. **本輪僅導入文件契約**；OD-04 未完成前，**不要求**實際寫入尚未授權之 Temp Root。

### 3.5 歷史相容性

1. 本節於 Owner 驗收及正式合併後，適用於**後續新增**工程產物。  
2. 既有歷史目錄**不強制**改名、搬移、重新分類或拆散證據包（避免路徑失效）。  
3. 若未來需要整理，須另依 Owner 授權，核對原始路徑、引用、`BACKUP_INDEX`、SHA-256 Manifest、Canonical Evidence、Git Worktree、venv 路徑依賴及重用需求。  
4. **禁止**對 PR-1／PR-2 已獲准 Agent Store 產物進行未授權重新整理。  
5. 既有永久封存、去重、§7.3 清理八項條件、PR-2 R1 清理對象限制及角色權限**維持不變**。

### 3.6 索引（BACKUP_INDEX）

- 既有歷史目錄以私人 `BACKUP_INDEX.md` 記錄別名與對照。  
- 每專案維護唯一 `BACKUP_INDEX.md`（Backup ID、Evidence ID、原路徑、Canonical 路徑、SHA、Retention、清理候選／TMP ID）。  
- Evidence ID／TMP ID／Canonical Evidence／SHA-256／Retention 沿用既有制度；不平行發明第二套。  
- Temp 環境宜在 INDEX 登錄（TMP-*）：用途、對應任務、對應 Backup 證據、Retention=`temp`。  
- 私人 `BACKUP_INDEX` 之追加／更新：僅由 **Owner** 或 Owner 指定之 **Owner Archive Agent** 執行。Implementation／Independent CR Agent **不得**擅自更新私人 INDEX；應在授權 Temp 提供足以登錄之交接／移交資料。

## 4. 複製與完整性

1. 先複製，再逐檔（或逐樹）SHA-256 核對。  
2. 內容完全一致 → INDEX 記錄對應，**不**重複複製。  
3. 內容不同 → **保留各版本**，禁止覆寫。  
4. **禁止**修改已歸檔之原始 CR／證據內容。  
5. **Backup 來源路徑**之刪除須 **Owner 明示授權**；預設只複製、不刪。  
6. **可重建 Temp** 之刪除見 §7；清理紀錄寫入 **Backup**（不得只寫在即將刪除的 Temp 內）。

## 5. Git 與可移植性

- 私人備份與本機 Temp **不得**納入 Git Repository。  
- 正式母版以 Evidence ID／通用說明引用歷史；新專案不繼承母版驗收 Log。  
- **禁止**為備份制度開發未經授權的自訂工具或自動化框架。

## 6. Agent 禁令（摘要）

1. 不得自建第二永久 Backup Root。  
2. 不得未驗證即刪來源；不得刪 Backup／Project Root／uv Cache／他專案。  
3. 不得以整理為由改寫歷史報告結論。  
4. Commit／Push／Merge／Backup 刪除權限仍分別授權。結案後可重建 Temp 之例行清理：僅 **Owner** 或 **Owner Archive Agent**，且 §7.3 **全部**滿足（方案 B）。Implementation／Independent CR Agent **禁止**自行結案清理，應移交清理清單。  
5. 不得因 hardlink／邏輯檔案大小加總而宣稱「已釋放等量磁碟」；空間觀察僅作紀錄。  
6. Owner Archive Agent **不得**直接執行低權限開發身分可任意修改之未受信任程式、Hooks 或 venv，作為正式封存或清理之依據（對齊 [`SECURITY_POLICY.md`](SECURITY_POLICY.md) REQ-P8／P8a）。

## 7. Temp 生命週期與例行清理預授權（方案 B｜Owner 2026-11-30；1.2.0 Adoption 對齊；ENG-GOV-DELTA／PR-2 執行者收斂）

本節為 **Temp／可重建執行環境** 之主要政策（單一權威正文）。  
隔離方式選擇見 [`DEVELOPMENT_WORKFLOW.md`](DEVELOPMENT_WORKFLOW.md) §2.10。  
角色分界見同檔 §1.1。  
其他文件僅得**引用**本節，不得平行重寫第二套清理規範。  
**§7.3 八項安全條件維持等價、未降低**（相對既有已驗收正文與上游 Template v1.2.0）。

### 7.1 生命週期與授權分層

```text
建立（最小必要隔離）→ 使用 → 證據封存至 Backup（報告／Runner／Oracle／Logs／Manifest／環境資訊）
  → INDEX／Manifest 核對 → 標記 cleanup-eligible →（條件滿足）例行清理 → 清理紀錄存 Backup
```

可重建 Temp（Clean Clone、ISO 副本、獨立 `.venv`、tool cache、可重生 runners 工作目錄等）**不是**永久備份。  
正式驗收保存的是**證據與重現能力**（受驗 SHA、`uv.lock`、命令、報告），不是永久保存每次完整執行環境。  
Evidence 正式封存後，**不得**無理由永久保留整套可重建環境。

**清理對象 vs 清理執行者（強制分列；ENG-GOV-DELTA／PR-2 R1／F-01）：**

| 維度 | 規則 |
|---|---|
| **清理對象（例行預授權可涵蓋者）** | 僅限**原已核准任務範圍內**，由獲授權之 **Implementation／Independent CR Agent 自行建立**、對應任務／用途可追溯、已完成證據移交（具實際移交清單）、INDEX 標為可重建，且位於已核准專案 Temp Root／專案子目錄之可重建 Temp；並須 §7.3 **全部**滿足 |
| **清理執行者** | 僅 **Owner** 或 Owner 明確指定之 **Owner Archive Agent** |
| **移交** | 移交清單／證據交接 **≠** 新增清理授權，亦 **不得**將「自行建立」改寫為要求 Archive Agent 親自建立 Temp |
| **不得納入例行預授權** | 來源不明、非原授權任務自行建立、未完成移交、未登錄／INDEX 未標可重建、用途不明、私人／歷史累積、他專案、Incident 相關 |

| 授權類型 | 適用範圍 | 預設 |
|---|---|---|
| **例行暫存清理（方案 B 預授權）** | **獲授權 Impl／ICR Agent 自行建立**、位於已核准專案 Temp Root／專案子目錄、任務／用途可追溯、已完成移交清單、INDEX 標為可重建 Temp，且 §7.3 **全部**滿足 | 由 **Owner** 或 Owner 明確指定之 **Owner Archive Agent**，於任務 Closeout（或 Owner 明示終止用途）且條件滿足時執行；**不必**逐次另請刪除授權。Implementation／Independent CR Agent **不在**此執行者範圍 |
| **歷史／私人／用途不明清理** | 歷史累積 Temp、Owner 歷史備份、用途不明資料、他專案、Incident 相關、來源不明／未移交／未登錄者 | **禁止**擴張例行預授權；須 **Owner 另行明確授權**（見 §7.5） |
| **永久工程備份** | Backup Root Canonical Evidence、`BACKUP_INDEX`、歷史 FAIL | **禁止**刪除；僅可依授權更新 INDEX 狀態欄 |

例行預授權**不得**解讀為通用刪除權，亦不得覆蓋 §2／§4／§6 對 Backup／正式資料／共用 Cache／他專案之限制。不得因角色調整或 INDEX 誤標，將非「授權任務自行建立且已移交」之 Temp 納入方案 B。

### 7.2 例行清理預授權範圍

Owner 預授權：對**獲授權 Implementation／Independent CR Agent 於原核准任務內自行建立**、位於**已核准專案 Temp Root／專案子目錄**、任務／用途可追溯、**已完成證據移交（具實際移交清單）**、且 INDEX 標為可重建 Temp 之目錄，在 §7.3 **全部**條件確認後，由 **Owner** 或 Owner 指定之 **Owner Archive Agent** 執行例行清理。

Implementation Agent 與 Independent CR Agent：提供待清理清單（精確路徑、建立來源／任務、對應受驗 SHA、用途、是否可重建、封存需求、移交狀態、尚未完成事項）；**不得**自行清理應移交 Owner 之結案暫存環境。

**不在預授權內（仍須明示授權或禁止）：**

- 正式 Git Repository／工作區／**Project Root**  
- 私人 Backup Root 及其中任何內容  
- 共用 uv Cache（或其他共用套件 Cache）  
- 其他專案路徑、用途不明資料、來源不明／非本任務自行建立、未完成移交、未入 INDEX 且無法確認用途者  
- Junction／Symbolic Link／Reparse Point 指向上述禁區之目標  

優先重用既有安全且適用的工作目錄／venv／隔離環境；避免無必要的重複 Clean Clone 或大型完整備份。  
不新增階段性中途清理制度；可重建 Temp 以**正式 Closeout 後集中清理**為預設節奏（仍須滿足 §7.3；執行者為 Owner／Owner Archive Agent；對象仍須符合「自行建立＋已移交」限定）。

### 7.3 清理條件（缺一不可 → 不得刪；標 PENDING）

以下八項**全部維持，不得放寬**。僅 **Owner** 或 **Owner Archive Agent** 得在條件全滿足後執行例行清理。

1. 對應任務已 **CLOSED**，或 Owner **明確同意終止**該環境用途。  
2. 無進行中程序、待修復依賴、或後續工作仍指向該路徑。  
3. 必要證據、Runner、Oracle、Logs、環境資訊及唯一資料已完整封存至 Backup。  
4. Manifest、`BACKUP_INDEX` 與封存內容已核對一致。  
5. 受驗 Git SHA、依賴版本（如 `uv.lock`）、執行命令及環境可追溯；受驗版本可自遠端／本機再取得，或已有獨立可重建封存。  
6. 無未提交之唯一變更或未封存資料殘留於該 Temp。  
7. 清理對象路徑經解析後仍位於專案 Temp Root 之下；用途與範圍明確。  
8. **安全防護**：逐項使用**精確完整路徑**；禁止對 Temp 根或不明路徑使用危險萬用字元／遞迴刪除；刪除前檢查並拒絕跟隨會越界的 Junction／Symlink／Reparse Point；不得刪「名稱相似」之他目錄。

任一條件不足 → **不得清理**；若既有規範要求標記 `PENDING`，應依規定記錄。

### 7.4 清理紀錄與容量誠實

每次例行清理須由執行之 Owner／Owner Archive Agent 在 **Backup** 寫入清理紀錄（建議 `CLEANUP_LOG` 或 INDEX 追加）：時間、授權依據（本節方案 B）、精確路徑清單、對應 TMP／Backup ID、條件核對摘要、空間觀察。  
**保留**歷史 INDEX 與驗收證據；清理不得覆寫或刪除已封存證據。

空間觀察必須區分，且**不得**混用冒充：

- **邏輯檔案大小**（目錄內檔案 Length 加總）  
- **目錄容量差**（清理前後該路徑存在與否／觀測）  
- **OS 實際剩餘容量變化**（Free Space Delta）

NTFS hardlink／junction／symlink 可能使「刪除邏輯 MB」遠大於「實際釋放」；**禁止**將邏輯減少冒充 OS 釋放量。  
父子目錄容量**不得**重複加總後宣稱可釋放空間。

### 7.5 歷史累積 Temp（首次／清單清理）

本政策生效前已存在之歷史 Temp，或未納入例行預授權範圍者，須另列 **Stage C 候選清單**（或等價清單）並經 Owner 對該清單授權後才得刪除（即使任務已 CLOSED）。清單授權後，符合 §7.3 者可由 Owner／Owner Archive Agent 依本節執行。  
**歷史 Temp 不得**僅因位於 Temp Root、INDEX 可重建、或已指定 Archive 執行者，而自動納入方案 B 例行預授權。  
VP-029 Stage C 歷史驗收紀錄**完整保留**，不得因本 Adoption 改寫。

**授權邊界**：核准本檔 §7／方案 B（含 Stage B 治理合併）**不等同**授權清除任何既有歷史 Temp；例行清理預授權（**對象**＝授權任務自行建立且已移交之可重建 Temp；**執行者**＝Owner／Owner Archive Agent）與歷史 Temp 之**個別清單授權**，必須分開。

### 7.6 跨身分證據移交

1. Implementation／Independent CR Agent 將必要證據置於授權 Temp，並提供交接清單（含建立來源／任務追溯）。  
2. Owner／Owner Archive Agent 核對後封存至唯一 Backup Root，並更新私人 `BACKUP_INDEX`。  
3. **封存與 INDEX 核對完成前，不得清理對應 Temp。**  
4. **移交 ≠ 清理授權**：完成移交僅使符合條件之對象得進入方案 B 候選；是否清理仍須執行者確認 §7.3 全滿足，且不得擴大至未移交／來源不明目錄。  
5. Owner 可集中處理多個已完成任務之封存與清理，以減少反覆切換執行環境；**不得**因此要求 Archive Agent 親自建立原應由 Impl／ICR 建立之 Temp。  
6. 永久封存**不是**每個 PR Merge 的強制前置條件；允許 Merge 後集中封存。  
