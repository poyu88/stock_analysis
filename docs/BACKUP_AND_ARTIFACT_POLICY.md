# Backup and Artifact Policy

本檔為**備份與產物分類**的權威來源（精簡）。  
本機實際絕對路徑僅記載於 Owner 本機設定與私人 `BACKUP_INDEX.md`；**不得**將私人絕對路徑硬編碼進本母版其他通用文件。

流程／權限仍以 [`DEVELOPMENT_WORKFLOW.md`](DEVELOPMENT_WORKFLOW.md) 為準；誠信以 [`AGENT_INTEGRITY.md`](AGENT_INTEGRITY.md) 為準。

---

## 1. 唯一根目錄

1. Owner 指定**唯一永久備份根**（Backup Root）。  
2. Owner 指定**唯一暫存根**（Temp Root）。  
3. 各 Repository 使用**專案名稱**作為下一層子目錄。  
4. **禁止** Agent 擅自建立其他永久備份根目錄。

## 2. 永久 vs 可重建

| 永久保存 | 不作為永久備份 |
|---|---|
| CR／RCA 報告、驗收證據、SHA-256 Manifest、Evidence ID Map、被移出之實驗程式 | Clean Copy 整樹、mutation 工作副本、`.venv`、cache、可重生環境 |

原則：

- **一個專案只有一個永久備份根。**  
- **已有相同 SHA-256 的資料，不重複備份。**  
- **歷史證據永久保留；可重新生成的環境不永久保存。**  
- **Backup／正式 Repository／共用 Cache／他專案之搬移與刪除**，必須有路徑對照及 **Owner 明示授權**（不在例行 Temp 預授權範圍）。  
- **可重建 Temp** 之例行清理依本檔 §7（方案 B 預授權）；不得以「任務 CLOSED」或目錄名稱單獨推定可刪。

## 3. 命名與索引

- 子目錄建議：`YYYYMMDD_phase_action`。  
- 既有歷史目錄**不強制改名**（避免路徑失效）；以 `BACKUP_INDEX.md` 記錄別名與對照。  
- 每專案維護唯一 `BACKUP_INDEX.md`（Backup ID、Evidence ID、原路徑、Canonical 路徑、SHA、Retention、清理候選／TMP ID）。  
- Evidence ID 沿用既有制度；不平行發明第二套。  
- Temp 環境宜在 INDEX 登錄（TMP-*）：用途、對應任務、對應 Backup 證據、Retention=`temp`。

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
4. Commit／Push／Merge／Backup 刪除權限仍分別授權；Temp 例行清理僅在 §7 條件全滿足時適用預授權。  
5. 不得因 hardlink／邏輯檔案大小加總而宣稱「已釋放等量磁碟」；空間觀察僅作紀錄。

## 7. Temp 生命週期與例行清理預授權（方案 B｜Owner 2026-11-30）

本節為 **Temp／可重建執行環境** 之主要政策；隔離方式選擇見 [`DEVELOPMENT_WORKFLOW.md`](DEVELOPMENT_WORKFLOW.md) §2.10。

### 7.1 生命週期

```text
建立（最小必要隔離）→ 使用 → 證據封存至 Backup（報告／Runner／Oracle／Logs／Manifest／環境資訊）
  → INDEX／Manifest 核對 → 標記 cleanup-eligible →（條件滿足）例行清理 → 清理紀錄存 Backup
```

可重建 Temp（Clean Clone、ISO 副本、獨立 `.venv`、tool cache、可重生 runners 工作目錄等）**不是**永久備份。  
正式驗收保存的是**證據與重現能力**（受驗 SHA、`uv.lock`、命令、報告），不是永久保存每次完整執行環境。

### 7.2 例行清理預授權範圍

Owner 預授權：Agent **自行建立**、位於**已核准專案 Temp Root／專案子目錄**、且 INDEX 標為可重建 Temp 之目錄，在 §7.3 **全部**條件確認後，得執行例行清理，**不必**逐次另請刪除授權。

**不在預授權內（仍須明示授權或禁止）：**

- 正式 Git Repository／工作區  
- 私人 Backup Root 及其中任何內容  
- 共用 uv Cache（或其他共用套件 Cache）  
- 其他專案路徑、用途不明資料、未入 INDEX 且無法確認用途者  
- Junction／Symbolic Link／Reparse Point 指向上述禁區之目標  

### 7.3 清理條件（缺一不可 → 不得刪；標 PENDING）

1. 對應任務已 **CLOSED**，或 Owner **明確同意終止**該環境用途。  
2. 無進行中程序、待修復依賴、或後續工作仍指向該路徑。  
3. 必要證據、Runner、Oracle、Logs、環境資訊及唯一資料已完整封存至 Backup。  
4. Manifest、`BACKUP_INDEX` 與封存內容已核對一致。  
5. 受驗 Git SHA、依賴版本（如 `uv.lock`）、執行命令及環境可追溯；受驗版本可自遠端／本機再取得，或已有獨立可重建封存。  
6. 無未提交之唯一變更或未封存資料殘留於該 Temp。  
7. 清理對象路徑經解析後仍位於專案 Temp Root 之下；用途與範圍明確。  
8. **安全防護**：逐項使用**精確完整路徑**；禁止對 Temp 根或不明路徑使用危險萬用字元／遞迴刪除；刪除前檢查並拒絕跟隨會越界的 Junction／Symlink／Reparse Point；不得刪「名稱相似」之他目錄。

### 7.4 清理紀錄

每次例行清理須在 **Backup** 寫入清理紀錄（建議 `CLEANUP_LOG` 或 INDEX 追加）：時間、授權依據（本節方案 B）、精確路徑清單、對應 TMP／Backup ID、條件核對摘要、空間觀察（註明邏輯≠實際）。  
**保留**歷史 INDEX 與驗收證據；清理不得覆寫或刪除已封存證據。

### 7.5 歷史累積 Temp（首次清理）

本政策生效前已存在之歷史 Temp，須另列 **Stage C 候選清單** 並經 Owner 對該清單授權後才得刪除（即使任務已 CLOSED）。清單授權後，符合 §7.3 者可依本節執行。

**授權邊界**：核准本檔 §7／方案 B（含 Stage B 治理合併）**不等同**授權清除任何既有歷史 Temp；未來 Agent 自建 Temp 之例行清理預授權，與歷史 Temp 之**個別清單授權**，必須分開。  
