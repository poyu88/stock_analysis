# Security Policy（資安政策）

| 欄位 | 內容 |
|---|---|
| 文件角色 | **stock_analysis** 明示 Adoption 本政策後之**唯一共通資安政策入口**（治理來源：python-engineering-template @ `8d69dfa…`；適用性增量，非整檔宣稱產品資安已驗收） |
| 規範版本對齊 | 與 [`STANDARDS_VERSION.md`](../STANDARDS_VERSION.md) 同步演進 |
| 不取代 | [`DEVELOPMENT_WORKFLOW.md`](DEVELOPMENT_WORKFLOW.md)、[`AGENT_INTEGRITY.md`](AGENT_INTEGRITY.md)、[`BACKUP_AND_ARTIFACT_POLICY.md`](BACKUP_AND_ARTIFACT_POLICY.md)、[`test/TDD.md`](test/TDD.md)、[`CODING_STANDARDS.md`](CODING_STANDARDS.md)、[`.github/workflows/pytest.yml`](../.github/workflows/pytest.yml) |
| 工程驗收 | 僅使用四態 `PASS`｜`FAIL`｜`PENDING`｜`N/A`（見 `AGENT_INTEGRITY.md`）。**禁止**另建資安 Overall PASS 或自訂狀態聚合器 |
| 工具採用資訊 | `NOT_ADOPTED`／`ADOPTED`（可附版本、門檻、誤報處理）屬**採用資訊**，**不是**工程四態，不得直接寫成 `N/A` 或 `PENDING` |
| 任務授權範圍 | 未納入當次任務授權的檢查、掃描、設定變更：**不執行**；報告註明「未授權／未執行」。**不得**僅因工具未採用或本輪未執行，就強制為每一工具登錄 `PENDING` |
| 控制編號 | `REQ-*`／`COND-*`／`DEF-*` 僅供條款追溯與 Code Review Finding 引用；**不**建立自訂登錄引擎，**不**要求每次任務填滿全項矩陣 |

衝突時：以較嚴格且仍有效之權威條款為準；無法完成當前驗證 → `PENDING`；已證實不符合 → `FAIL`。不得以本檔覆寫歷史驗收。待驗證項之**當前狀態**以 [`VERIFICATION_PENDING.md`](VERIFICATION_PENDING.md) 為準，本檔不複製 VP 即時狀態表。

---

## 0. 用語與部署型態

| 標記 | 意義 |
|---|---|
| **必要（REQ）** | 母版與採用本政策之專案一律適用 |
| **條件（COND）** | 僅在觸發條件成立時適用 |
| **延後（DEF）** | 預設不實作；須 Owner 明示授權才啟動 |
| CLI | 本機命令列應用／腳本，無 HTTP 服務 |
| Web-LB | 本機 Web／API，僅綁定 loopback（如 `127.0.0.1`／`::1`） |
| Web-LAN | 本機或區域網路可達之 Web／API（非唯 loopback，或公司 LAN 可連） |
| Web-R | 遠端／對外 Web（公網、共享主機、雲端、或跨越不信任網路） |

控制適用性見附錄 A；可驗證驗收條件見附錄 B。

---

## 1. 目的與適用範圍

### 1.1 目的

規範機密、憑證、資料、原始碼、依賴、執行邊界與事件處理的最低安全義務，並併入**既有工程審查流程**（Independent Code Review、使用者驗收（UAT）、Final Acceptance、Closeout），不另立第二套工程管理或驗收制度。

### 1.2 適用

- 本政策適用 **stock_analysis** Repository 之開發者、Agent、Reviewer、Owner，以及與本專案相關之工程活動（含授權範圍內之 Git／CI／審查／UAT／Closeout）。
- 本政策經 Owner 驗收並**正式合併入本 Repository 預設分支後生效**。
- PR-3 將補登 Adoption／Delta 追溯紀錄；**政策生效 ≠ 完整 ENG-GOV-DELTA Adoption CLOSED**，亦不得據此改寫 Adopted Tag、Release SHA 或 `STANDARDS_VERSION` 文件規範字串。

### 1.3 不適用／不宣稱

- 不因母版或本檔文件存在而宣稱本專案已完成資安驗收或產品安全 `PASS`。
- Cursor 敏感 Hooks 為 **L3 輔助**（可 fail-open），**不是**完整安全邊界（見 `AGENT_INTEGRITY.md`、`KNOWN_LIMITATIONS.md`、ENG-007；runtime 見本案 `VERIFICATION_PENDING.md` 之 **VP-012**（注意：本案 **VP-003**＝行情真實資料 UAT，**不是** Hooks））。
- 本檔不授權安裝掃描器、修改 CI、變更 GitHub Ruleset／Token，或啟動 DEFERRED／Backlog 項（另有 Owner 明示授權者除外）。

### 1.4 產品與財務契約

本政策規範安全實作與驗證方式。**不得**藉由資安條款變更既有產品行為、資料語意、財務計算、帳戶規則或已接受之 PRD／SPEC 業務契約。安全修復若與業務契約衝突，標 `PENDING` 並交 Owner，不得擅自改契約。

---

## 2. 資料分類與保護

### 2.1 分類與 Git 存放

| 等級 | 定義（摘要） | Git 存放規則 |
|---|---|---|
| 公開 | 可對外公開的規格、示範碼、合成測資、不含敏感內容之文件 | 可提交**公開或私有** Git |
| 內部工程 | 非機密之工程報告、通用 Evidence ID、不含私人絕對路徑之追溯資料 | 預設僅**私有** Git 或私人歸檔；若進公開 repo 須去識別且 Owner 接受 |
| 機密 | Token、密鑰、密碼、憑證、`.env` 內容、可還原之秘密 | **禁止**提交任何 Git（公開或私有）；僅經核准之密鑰庫／環境注入 |
| 正式／敏感業務資料 | 生產或準生產、真實客戶／交易等 | **禁止**未授權讀寫；**禁止**作為自動化測試預設輸入；**禁止**提交 Git；Formal UAT 僅能在授權隔離位置 |
| 私人稽核／備份 | 含本機絕對路徑、原始 Log、移出程式之私人歸檔 | **禁止**進母版／公開 repo；僅 Owner 指定之備份根與私人 INDEX |

補充：

- 私有 Git **不等於**可存放機密。私有 repo 仍禁止機密與正式／敏感業務資料入庫。
- 合成測資即使在公開 repo，亦不得內嵌真實憑證或可識別正式資料。

### 2.2 保護規則

- **REQ-D1**：自動化測試僅用 `tmp_path`／合成資料（見 `test/TDD.md`）；缺私有測資 ≠ `PASS`。
- **REQ-D2**：Formal／真實資料 UAT 須經授權，走隔離路徑（`DEVELOPMENT_WORKFLOW.md` §2.10／§2.8）；產出不得寫入正式資料路徑。
- **REQ-D3**：機密與正式／敏感業務資料不得提交公開或私有 Git；內部工程資料進公開 repo 前須去識別並經 Owner 接受。
- **COND-D4（傳輸與儲存保護）**：依資料敏感度決定是否需要加密傳輸、加密儲存、存取控制或等價保護；**不排除 CLI**（例如 CLI 寫入磁碟之機密檔、經網路呼叫之 API、同步至遠端之備份）。公開合成資料可無額外加密；機密／正式／敏感資料則必須有與敏感度相符之保護，並在 SPEC／部署或任務說明中可查。母版示範不預設具備完整加密實作；缺保護而處理高敏感資料 → 不得標 `PASS`。
- **DEF-D5**：完整資料分類標註自動化、資料外洩防護（DLP）平台。
- **COND-D6（經授權之 Private Fixture／Golden Case）**：允許在**授權且隔離**之前提下使用私人 Fixture／已確認之基準測試案例（Golden Case）做正式 UAT 或契約驗證。須滿足：Owner（或契約）授權、路徑隔離、不得提交公開／母版 Git、不得寫回正式資料、報告僅引用 Evidence ID 或去識別說明。缺授權或隔離 → 不得使用；不得因「沒有私人測資」而把未驗證項標 `PASS`。

---

## 3. 機密資訊及憑證生命週期

### 3.1 必要禁令

- **REQ-C1**：密鑰、Token、密碼、憑證檔**不得**提交 Git（對齊 `.gitignore` 之 `.env` 規則，以及 [`spec/SPEC.md`](spec/SPEC.md) §9 整合與安全相關約束（本案 SPEC §5 為極值／ZigZag 產品章節，**不是**密鑰專章））。
- **REQ-C2**：**禁止**擅自使用**個人** Token，或**擅自**擴大寫入權限（`DEVELOPMENT_WORKFLOW.md` §2.3–2.5、§3；**現行無例外**）。本項**不禁止**使用 **Owner 核發、限定於指定開發身分**、且用途限於當次／任務已授權 Git 操作（Commit／Push／遠端分支／PR／經授權 Merge 等）之開發憑證。
- **REQ-C3**：Agent **不得**在回報、Log、Commit message、Pull Request 內輸出實際憑證或正式機密值。
- **REQ-C4**：發現疑似機密入庫 → 依 §10 事件處理；不得默認忽略。

### 3.2 生命週期原則

| 階段 | 規則 |
|---|---|
| 產生 | Owner 或經授權管道產生；Agent 不得自製長期個人憑證 |
| 存放 | 本機環境變數、作業系統／CI 密鑰庫等；**不**進 repo；Backup 若含機密須 Owner 明示並與程式碼分離 |
| 使用 | 最小權限、最短時間；用途寫入任務授權範圍；開發帳號使用 Owner 核發之開發憑證做已授權 Git 操作屬此列 |
| 輪替／撤銷 | 外洩或人員／專案結束時撤銷；紀錄不寫入明文密鑰 |
| 銷毀 | 暫存複本隨**暫存資料生命週期**清理（`BACKUP_AND_ARTIFACT_POLICY.md` §7）；Backup 內機密依 Owner 授權 |

單次 API 認證失敗（例如 HTTP 401）**僅**表示該次呼叫失敗，**不得**推論「環境無憑證」或「無寫入權限」。

### 3.3 專案限定憑證與 Owner 裁決

- **Owner 裁決（母版 2026-12-14；本案 OD-01／2026-12-15 沿用；明確列出，非更名規避）**：
  1. **已裁決開放（窄範圍）**：Owner **核發並授權**、限定於指定**開發帳號**之開發憑證，得於任務授權下執行正常 Git 操作（Commit／Push／遠端分支／PR／經授權 Merge／CI 觀察相關遠端作業）。**不得**以切換 Owner 管理帳號取代上述開發流程；僅因變更 Workflow／CI YAML **不**改由管理帳號代操作。
  2. **仍維持 DEFERRED（COND-C5 其餘範圍）**：另立範圍更廣、制度性或第二套「專案限定憑證例外框架」（含未核發之自行發明例外、擴大 scope、管理帳號日常代 Push 等）**仍為 DEFERRED**。未另裁前不得自行發明第二套憑證管理制度，亦不得擅自擴大權限。
  3. **不解除**：REQ-C2 對「擅自使用個人 Token／擅自擴大寫入」之禁令；不修改 ACL／P8a／封存制度／驗收門檻。
- **COND-C5 狀態**：上列第 1 點為 Owner 對「開發憑證用於授權 Git」之**明示裁決**；第 2 點為 COND-C5 剩餘之 **DEFERRED**。二者分列，禁止以措辭置換規避 DEFERRED。

### 3.4 Hooks

- **COND-C6**：啟用 Cursor Hooks 時，其阻擋／警示為 L3 輔助；fail-open 或 `detection_status` **不得**當作安全驗收 `PASS`（runtime 狀態見本案 `VERIFICATION_PENDING.md` **VP-012**；Manifest 外部相容見 **VP-013**。**禁止**套用母版 VP 編號）。

---

## 4. 最小權限與可信執行邊界

### 4.1 必要

- **REQ-P1**：Agent 權限以 `DEVELOPMENT_WORKFLOW.md` §3 為準。
- **REQ-P2**：CI 工作流程維持最小必要權限；現行母版 YAML 為 `permissions: contents: read` 且 `persist-credentials: false`（變更須另授權）。
- **REQ-P3**：Worktree／Clean Clone／Temp **≠** OS 安全沙箱（Workflow §2.10）。
- **REQ-P4**：禁未授權操作正式資料庫／Migration／正式資料路徑。
- **REQ-P5（最小權限）**：身分、Token、CI `permissions`、資料夾與資料庫權限皆採最小必要；預設拒絕，任務需要再開放。
- **REQ-P6（技術能力 ≠ 任務授權）**：環境上「做得到」（含已登入之工具、本機可讀路徑、雲端主控台可操作）**不構成**任務授權。未寫入當次任務／Owner 指示者，不得執行。
- **REQ-P7（禁止繞過權限）**：禁止以切換帳號、另開 Token、改本機存取控制、改遠端 Ruleset、複製正式資料到低隔離區、停用 Hooks 後當作已獲授權等方式，規避 Workflow §3 或本政策。
- **REQ-P8（可信正式執行）**：正式／準正式環境之變更、部署、Migration、憑證輪替／撤銷、對外設定，僅在 Owner（或書面指定執行者）授權下進行；Agent 預設**不得**自行對正式環境生效。
- **REQ-P8a（高權限與未受信產物）**：高權限身分（含正式部署、正式資料庫、生產密鑰、對外發布）執行前，**必須同時**滿足：
  1. **適用驗收**：對應已識別版本（Commit SHA／Tag／鎖檔等）與適用之審查／驗收紀錄；以及
  2. **防止未授權修改**：執行所用之程式、Hooks、依賴鎖定狀態與執行環境，不得仍處於可被低權限開發身分任意修改之未凍結狀態（例如未隔離、可任意改寫之工作樹或虛擬環境）。

  缺一不可。開發工作區內未凍結變更，僅能以低權限、隔離方式驗證，不得「用生產身分順便跑」。

### 4.2 條件

- **COND-P5（Web-LB）**：開發用 HTTP 服務預設僅綁定 loopback。Debug 埠、開發伺服器、探測端點不得假定「本機＝安全」。
- **COND-P5a（Web-LAN）**：依**實際網路暴露面**與操作風險確立必要安全控制（認證、Host／Origin、跨站狀態變更防護、管理面限制等）。Owner 之**風險接受**可記錄已知殘餘風險，但**不取代**必要驗證；該做的驗證未做不得標 `PASS`。
- **COND-P5b（Debug）**：Debug 模式、熱重載、探測器、開發用 CORS「全開」不得帶入 Web-R；在 Web-LAN 須明示風險並完成適用驗證。
- **COND-P6（Web-R）**：部署身分、網路暴露面、管理介面、秘密注入、TLS、Host／Origin 與跨站請求等須在 SPEC／部署文件定義後才可宣稱已控管。
- **COND-P7（GitHub Ruleset）**：Ruleset／Branch protection 屬**平台條件適用控制**，可作為防護證據；**不取代** Owner Acceptance，亦不等於 Code Review／UAT／Final Acceptance。是否納入某次母版或消費專案之 Acceptance 證據範圍，由該次任務契約載明。

### 4.3 延後

- **DEF-P8**：強制企業單一登入（SSO）、完整零信任網段、自動特權管理（PAM）。

---

## 5. Git 與原始碼安全

### 5.1 必要

- **REQ-G1**：Agent **禁止** Force Push、rebase 改寫已推送歷史、或其他改寫遠端 Git 歷史之操作——**無例外**（對齊 Workflow／`AGENTS.md`）。
- **REQ-G2**：Commit／Push／Pull Request／Merge／Tag 僅在使用者／Owner 明確授權下執行。
- **REQ-G3**：預設分支合併不得因 CI 綠燈或 PR 表面清潔而由 Agent 自行 Merge。
- **REQ-G4**：`.gitignore` 須持續排除 `.env`、虛擬環境、本地產出與私人資料目錄慣例。
- **REQ-G5**：歷史若誤含機密 → 當事件處理；不得假稱「已忽略即安全」。

### 5.2 條件與延後

- **COND-G6**：採用 Secret Scanning／推送保護後，依採用紀錄執行（見 §8）。
- **DEF-G7（僅 Owner 人類程序）**：若因機密外洩等須清理 Git 歷史，屬 Owner 主導之人類／平台程序，得另案評估。該程序**不**授權 Agent 執行 Force Push 或改寫遠端歷史；REQ-G1 仍無例外。

---

## 6. 安全程式設計

有對應攻擊表面即適用；無表面之工程項可標 `N/A`（須註明原因），但不得在無驗證時標 `PASS`。

### 6.1 必要（有對應程式表面即強制）

| ID | 主題 | 要求 |
|---|---|---|
| REQ-S1 | 路徑越界 | 使用者可控路徑須正規化並限制於允許根目錄；可用安全合成路徑測資驗證；禁未評估即開放符號連結逃逸 |
| REQ-S2 | 命令／程序注入 | 禁將未信任輸入拼進 shell；優先參數化 API |
| REQ-S3 | 不安全反序列化／危險 eval | 禁對未信任資料 `eval`／不安全 pickle 等 |
| REQ-S4 | 機密寫入 Log／例外 | 例外與 Log 不得含 Token、密碼等明文 |

### 6.2 條件

| ID | 主題 | 觸發 | 要求 |
|---|---|---|---|
| COND-S5 | SQL Injection | 使用 SQL／ORM 原生字串 | 參數化查詢／ORM 綁定；禁字串拼接未信任輸入；不改變既有查詢業務／財務語意 |
| COND-S5a | 動態識別名稱 | 動態表名／欄名／排序鍵等 | 僅能來自**允許清單**或驅動／ORM 之**安全識別 API** |
| COND-S6 | CSV Injection | 匯出 CSV 給試算軟體 | 區分可信數值／已類型化欄位與**不可信文字**。對不可信文字須做**技術逸出或等價消毒**；**不得**僅以文件警告宣稱技術防護通過。依產品契約與目標軟體驗證；**不得**改變財務資料語意 |
| COND-S6a | XLSX 文字型別 | 匯出試算表（非純 CSV） | **XLSX（或同類）儲存格文字型別／格式**與 **CSV 字元層技術逸出**為不同控制。不得以「已設文字格式」單獨宣稱 CSV 逸出已通過，反之亦然；各自依目標軟體驗證 |
| COND-S7 | XSS | Web 產生 HTML／DOM | 預設逸出；富文字須另定允許標籤清單 |
| COND-S8 | 跨站狀態變更 | 瀏覽器或其他跨 Origin 客戶端可引發之狀態變更 | **不限 Cookie**；亦含可能被跨站觸發之本機／區網服務。採反 CSRF Token、SameSite、Origin／Referer 檢查等適合該認證模式之措施 |
| COND-S9 | 本機與區網暴露 | Web-LB／Web-LAN | 見 COND-P5／P5a／P5b |
| COND-S9a | Host／Origin／跨站 | 有瀏覽器客戶端之 Web | 狀態變更見 COND-S8；不信任未驗證 Host 標頭做安全決策；CORS 採最小必要 |
| COND-S10 | 遠端存取控制 | Web-R（及對外 API） | 身分驗證、授權、管理面限制與密鑰注入；未授權者不可執行受保護操作；不改業務授權模型之財務／產品語意 |
| COND-S11 | 上傳／下載 | 有檔案出入 | 類型／大小限制、儲存於安全位置、下載名與路徑分離 |

### 6.3 延後

- **DEF-S12**：完整 Web 應用防火牆（WAF）、常態化正式滲透測試等（另案）。
- **DEF-S13**：ENG-007 等級之 hooks 完整 symlink／realpath 防護強化（維持 Backlog）。

### 6.4 與品質工具

Ruff／Mypy／pytest 為 L1 工程門檻，有助品質但**不**等同上述威脅已驗證。未採用掃描工具前，不得以「未掃過」宣稱安全 `PASS`；亦不得把未授權掃描標為「安全通過」。

### 6.5 發布與風險裁決（Owner 政策）

- **阻擋性重大安全缺失**（已證實且足以導致機密外洩、未授權正式資料存取、或等價嚴重後果者）**不得**進入正式發布（Tag／Release／對外正式環境生效）。
- **非阻擋風險**須有**書面裁決**（接受、緩解期限或修復計畫）；無書面裁決不得假裝已關閉。

---

## 7. 資料匯入、匯出、日誌與備份

### 7.1 必要

- **REQ-I1**：匯入來源須可追溯；未信任匯入不得直接寫正式庫。
- **REQ-I2**：匯出至 repo 或公開管道前，確認無機密／正式資料。
- **REQ-I3**：日誌最小化；禁止機密明文。
- **REQ-I4**：備份與暫存資料生命週期遵循 [`BACKUP_AND_ARTIFACT_POLICY.md`](BACKUP_AND_ARTIFACT_POLICY.md)（含 §7）；禁擅自刪 Backup／他專案；私人絕對路徑不進母版文件。
- **REQ-I8（風險導向備份保護）**：Backup 內容之保護強度隨資料等級提升。含機密或正式／敏感資料之備份不得進入公開 Git；路徑僅私人 INDEX。
- **REQ-I9（完整性核對與復原驗證）**：
  - **備份完整性核對**：例如 SHA-256 與 INDEX 一致、檔案齊備——證明「備份內容與登錄相符」。
  - **實際復原驗證**：抽樣還原至隔離位置並確認可讀／可用——證明「真的能復原」。
  - 二者分開記錄。僅完成完整性核對**不得**宣稱「復原已驗證通過」。例行可重建暫存不適用「永久備份復原」宣稱。清理權限仍以 Backup Policy 為唯一權威。

### 7.2 條件與延後

- **COND-I5**：CSV／試算表匯出適用 COND-S6／S6a。
- **COND-I6**：真實資料 UAT 之匯出僅至授權隔離目錄或 Backup；Closeout 時檢查是否誤留 Temp。
- **DEF-I7**：集中式稽核日誌平台、自動**敏感資訊遮罩**管線。

---

## 8. 依賴及資安工具治理

### 8.1 必要

- **REQ-T1**：Python 依賴以 `pyproject.toml`／`uv.lock` 為唯一權威；使用 `uv`；無需求不新增依賴。
- **REQ-T2**：資安相關工具之採用狀態以書面記錄為 `NOT_ADOPTED` 或 `ADOPTED`（含版本、範圍、門檻、誤報處理）。採用資訊 ≠ 工程四態。
- **REQ-T3**：僅在下列情況，才把「某資安驗證項」標為工程四態：
  1. 任務／契約**要求**該項驗證，但缺規則、資料、環境或授權 → `PENDING`；
  2. 已執行且不符合 → `FAIL`；
  3. 已執行且符合 → `PASS`；
  4. 契約適用但**無對應攻擊表面／部署型態** → `N/A`（須註明原因）。
  - 工具僅為 `NOT_ADOPTED`、或本輪授權未包含掃描／安裝 → 記「未採用／未授權執行」，**不**因此強制登錄 `PENDING`。
- **REQ-T4**：禁止新建自訂 Overall PASS／資安總燈聚合器或強制全項控制登錄引擎。
- **REQ-T5（依賴來源）**：新增依賴須來自任務需要與可信來源；禁止無說明地引入來路不明之 URL／分支依賴。
- **REQ-T6（漏洞處理）**：知悉鎖檔依賴有重大已知漏洞時：登錄影響、緩解或升級計畫；**阻擋性重大安全缺失**不得進入正式發布（見 §6.5）。非阻擋項須書面裁決。本政策**不**自動授權改 CI 或升版。
- **REQ-T7（版本追溯）**：可重現建置以 `uv.lock` 與（若適用）紀錄之工具版本為準；報告須能對到 SHA／鎖檔。
- **REQ-T8（第三方 Actions）**：新增或變更 GitHub Actions 時（**另授權改 YAML 後**）須固定可信版本（SHA 釘選優先）、最小 `permissions`、並避免不必要之高風險觸發與寫入權限。本政策正文**不修改**現行 CI；現行配置以 `.github/workflows/pytest.yml` 為準。

### 8.2 工具採用（預設未採用）

| 工具 | 預設 | 採用後最小要求 |
|---|---|---|
| Gitleaks（或同類） | NOT_ADOPTED | 版本鎖定；阻斷策略；允許清單與誤報處理 |
| Bandit | NOT_ADOPTED | 掃描範圍與嚴重性門檻 |
| pip-audit（或等價） | NOT_ADOPTED | 與 lockfile 流程；例外登錄 |
| GitHub Secret Scanning | NOT_ADOPTED（平台設定） | Owner 證據；與推送保護關係 |
| Dependabot | NOT_ADOPTED | 警示／PR 策略；仍禁止 Agent 擅自 Merge |

### 8.3 延後

- **DEF-T5**：上述工具之強制 CI 閘道、組織級強制掃描、商業軟體組成分析平台（須另授權）。

---

## 9. 資安審查與驗證

### 9.1 整合原則

- **REQ-V1**：資安審查併入 Independent Code Review、UAT、Final Acceptance、Closeout；使用既有結論語意。
- **REQ-V2**：實作 Agent 不得以自我檢查冒充 Independent Code Review。
- **REQ-V3**：記錄時分離三層證據：
  1. **文件存在性**；
  2. **配置核對**；
  3. **實際安全驗證**。
  僅有 (1)(2) **不得**宣稱 (3) 為 `PASS`。
- **REQ-V4**：CI Success ≠ UAT ≠ 資安驗證完成；本機工具綠燈同理。
- **REQ-V5（缺失與修復分列）**：已證實之安全缺失或違規，工程項維持 **`FAIL`**，不得改寫為 `PENDING`。修復方案、例外接受、契約衝突等尚待 Owner 裁決之事項，可**另行**以獨立項標 `PENDING`（或登記 `VERIFICATION_PENDING.md`），並交叉引用該 `FAIL`；二者不得互相覆蓋。

### 9.2 Code Review 與 UAT

涉及 I/O、Web、SQL、匯出、路徑、憑證或部署之變更，Reviewer 應對照本檔 §6／§3 列出適用 Finding（引用控制 ID）。UAT 凡涉及資料、登入、匯入匯出、本機／遠端服務者，清單須含對應資安列（見 `test/templates/UAT_TEMPLATE.md`）。

### 9.3 與待驗證事項

個別待驗證項之當前狀態以 [`VERIFICATION_PENDING.md`](VERIFICATION_PENDING.md) 為唯一權威。本政策不複製 VP 即時狀態。不得以 L3 Hooks、CI 綠燈或未授權掃描冒充相關 VP 之 `PASS`。本案 Hooks runtime＝**VP-012**；Manifest 外部相容＝**VP-013**（皆維持既有狀態，本輪政策導入**不**改其狀態）。

### 9.4 延後

- **DEF-V5**：獨立紅隊／年度正式滲透作為母版固定門檻。

---

## 10. 資安事件處理

### 10.1 觸發

疑似或確認：機密入庫、憑證外洩、未授權存取正式資料、惡意依賴、生產安全事故、將 Hooks／輔助控制誤當唯一防線而導致暴露。

### 10.2 必要步驟（不擴大 Agent 權限）

1. **發現與通報**：停止繼續散佈明文機密；立即通知 Owner。Agent **不得**因此取得比 Workflow §3 更高之權限。
2. **遏制建議**：Agent 可提出遏制建議與影響評估草稿；**正式環境變更、憑證撤銷／輪替、對外部署、Ruleset／身分與存取變更**僅能由 **Owner 裁決並執行或指定執行者**。
3. **評估**：影響範圍、SHA、時間、資料等級（文件／配置／實際驗證分記）。
4. **修復**：僅在既有任務授權或新授權範圍內改碼／改文件。
5. **驗證**：重驗採工程四態；已證實之 `FAIL` 不得改 `PENDING`（見 REQ-V5）。
6. **紀錄**：使用既有 RCA／CR／VP 流程追加證據，不抹史。
7. **預防**：政策或測試增補須另授權。

禁止：以「事故中」為由自行 Push、擴大 Token、改 CI、改正式設定，或要求 Agent 例外 Force Push／改寫遠端歷史。歷史清理若必要，僅能由 Owner 裁決並親自或指定非 Agent 管道執行。

### 10.3 條件與延後

- **COND-E1（Web-R）**：對外事故須含使用者通知與法規評估（專案級）。
- **DEF-E2**：正式資安事件應變編制、自動票務整合。

---

## 附錄 A — 控制適用性矩陣

| ID | 摘要 | 類型 | CLI | Web-LB | Web-LAN | Web-R |
|---|---|---|---|---|---|---|
| REQ-D1–D3 | 資料分類與 Git | 必要 | Y | Y | Y | Y |
| COND-D4 | 傳輸／儲存（依敏感度） | 條件 | C | C | C | C |
| COND-D6 | Private Fixture／Golden Case | 條件 | C | C | C | C |
| DEF-D5 | 分類自動化／DLP | 延後 | — | — | — | — |
| REQ-C1–C4 | 機密與個人 Token 禁令 | 必要 | Y | Y | Y | Y |
| COND-C5 | 專案限定憑證例外（廣域／第二套制度） | **DEFERRED**（剩餘範圍）；開發憑證授權 Git＝**Owner 已裁決**（§3.3） | — | — | — | — |
| COND-C6 | Hooks ≠ 安全 PASS | 條件 | C† | C† | C† | — |
| REQ-P1–P8a | 權限／可信正式執行 | 必要 | Y | Y | Y | Y |
| COND-P5 | Loopback 預設 | 條件 | — | Y | — | — |
| COND-P5a | 區網暴露與必要驗證 | 條件 | — | — | Y | — |
| COND-P5b | Debug／開發 CORS | 條件 | — | C | Y | 禁止帶入 |
| COND-P6 | 遠端部署與網路暴露面 | 條件 | — | C | C | Y |
| COND-P7 | Ruleset（不取代 Owner Acceptance） | 條件 | Y | Y | Y | Y |
| DEF-P8 | SSO／PAM 等 | 延後 | — | — | — | — |
| REQ-G1–G5 | Git；Agent 禁改遠端歷史 | 必要 | Y | Y | Y | Y |
| COND-G6 | Secret Scanning 採用後 | 條件 | C | C | C | C |
| DEF-G7 | Owner 人類歷史清理 | 延後 | Owner | Owner | Owner | Owner |
| REQ-S1–S4 | 路徑／命令／危險執行／Log | 必要* | Y* | Y* | Y* | Y* |
| COND-S5／S5a | SQL／動態識別名 | 條件 | C | C | C | C |
| COND-S6／S6a | CSV 逸出／XLSX 文字型別 | 條件 | C | C | C | C |
| COND-S7 | XSS | 條件 | — | C | C | Y |
| COND-S8 | 跨站狀態變更 | 條件 | — | C | Y | Y |
| COND-S9／S9a | 暴露／Host／Origin | 條件 | — | C | Y | Y |
| COND-S10／S11 | 遠端存取／檔案 I/O | 條件 | C | C | C | Y／C |
| DEF-S12–S13 | WAF／hooks 強化等 | 延後 | — | — | — | — |
| REQ-I1–I4、I8–I9 | 匯入出／Backup／完整性與復原 | 必要 | Y | Y | Y | Y |
| COND-I5–I6 | CSV／真實資料 UAT | 條件 | C | C | C | C |
| DEF-I7 | 集中 Log／敏感資訊遮罩 | 延後 | — | — | — | — |
| REQ-T1–T8 | 依賴／採用資訊／Actions 原則 | 必要 | Y | Y | Y | Y |
| DEF-T5 | 強制 CI 掃描閘道 | 延後 | — | — | — | — |
| REQ-V1–V5 | 既有工程審查；FAIL 與 PENDING 分列 | 必要 | Y | Y | Y | Y |
| DEF-V5 | 常態滲透門檻 | 延後 | — | — | — | — |
| §10／COND-E1／DEF-E2 | 事件處理 | 必要／條件／延後 | Y | Y | Y | Y |

Y＝適用；C＝條件適用；—＝通常不適用；\*＝有對應攻擊表面才強制；†＝僅 Cursor Hooks 啟用時。

---

## 附錄 B — 可驗證驗收條件

本附錄為資安驗收條件之**正式可追溯來源**（本檔入庫後）。聊天室或口頭摘要不是權威來源；若衝突，以已入庫權威文件與登錄證據為準。

控制編號僅供條款追溯；不要求強制全項矩陣；不建立自訂驗收框架或 Overall PASS。優先使用**安全合成測資**與既有成熟工具（pytest／ruff／mypy 等）；資安掃描僅在授權採用後執行。

| 條件 | 證據層 | PASS 要點 | 非 PASS |
|---|---|---|---|
| 本政策可讀且交叉引用有效 | 文件 | 與 Workflow／Integrity／Backup／VP 不自相矛盾 | 斷鏈或與較嚴條款衝突 → 文件 `FAIL` |
| `.gitignore` 含 `.env` | 配置 | 規則存在 | 缺失 → `FAIL` |
| CI 最小權限（現行） | 配置 | `contents: read`；`persist-credentials: false` | 未授權放寬 → `FAIL` |
| REQ-C2 個人 Token 禁令 | 文件 | 與 Workflow §3 同向；禁止擅自個人 Token／擅自擴大；Owner 核發開發憑證＋授權 Git＝§3.3 已裁決 | 未裁決即寫入例外、或以更名規避 COND-C5 DEFERRED → `FAIL` |
| COND-C5 剩餘範圍 | 文件 | 廣域／第二套憑證例外框架仍 DEFERRED（§3.3 第 2 點） | 未裁決自行發明第二套制度 → `FAIL` |
| REQ-P6／P7／P8a | 文件＋審查 | 無越權；正式執行同時具適用驗收與防未授權修改 | 缺一 → `FAIL` |
| 路徑越界 | 實際 | 合成 `../` 等被拒或限制於允許根 | 有表面未證 → 依任務 `PENDING`／`FAIL` |
| SQL／識別名 | 實際 | 參數化；動態名僅允許清單或安全 API | 同上 |
| CSV | 實際 | 不可信文字具技術逸出證據；警告 ≠ PASS；財務語意不變 | 同上 |
| XLSX 文字型別 | 實際 | 與 CSV 逸出分證 | 混用宣稱 → `FAIL` |
| 跨站狀態變更 | 實際 | 合成跨 Origin 狀態變更被拒或具有效防護 | 無表面 → `N/A` |
| COND-D4 | 實際／配置 | 高敏感 CLI／網路路徑有相符保護 | 無保護處理高敏感 → 不 `PASS` |
| COND-D6 | UAT | 授權＋隔離＋未入公開 Git | 缺授權仍使用 → `FAIL` |
| REQ-I9 完整性 | 實際 | SHA／INDEX 核對紀錄 | 未做不得稱完整性已核 |
| REQ-I9 復原 | 實際 | 隔離還原可讀／可用 | 僅完整性 ≠ 復原通過 |
| 工具未採用 | 採用資訊 | 書面 NOT_ADOPTED | 不強制 `PENDING` |
| 任務要求之驗證未授權 | 授權 | 該**要求項**可 `PENDING` | 不得以 `N/A` 充當通過 |
| 已證缺失 | REQ-V5 | 維持 `FAIL`；裁決另列 `PENDING` | 以 PENDING 覆蓋 FAIL → `FAIL` |
| 阻擋性缺失與發布 | §6.5 | 無未關閉阻擋項才可正式發布 | 有阻擋項仍發布 → `FAIL` |
| VP 狀態 | 引用 VP 檔 | 與 `VERIFICATION_PENDING.md` 一致 | 本政策不維護即時表 |

---

## 附錄 C — 權威交叉引用

| 主題 | 權威 |
|---|---|
| 權限／隔離／CR／UAT／Merge | [`DEVELOPMENT_WORKFLOW.md`](DEVELOPMENT_WORKFLOW.md) |
| 四態／反作假／L3 | [`AGENT_INTEGRITY.md`](AGENT_INTEGRITY.md) |
| 備份／暫存資料生命週期 | [`BACKUP_AND_ARTIFACT_POLICY.md`](BACKUP_AND_ARTIFACT_POLICY.md) |
| 測試隔離 | [`test/TDD.md`](test/TDD.md) |
| 密鑰不入庫（契約） | [`.gitignore`](../.gitignore)（`.env`）；[`spec/SPEC.md`](spec/SPEC.md) §9 整合與安全 |
| 待驗證 | [`VERIFICATION_PENDING.md`](VERIFICATION_PENDING.md) |
| 已知限制 | [`KNOWN_LIMITATIONS.md`](KNOWN_LIMITATIONS.md) |
| CI 行為 | [`.github/workflows/pytest.yml`](../.github/workflows/pytest.yml) |
| Agent 入口 | [`../AGENTS.md`](../AGENTS.md) |
