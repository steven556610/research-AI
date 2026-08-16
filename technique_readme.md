# AI for Research (科研智慧體平台) - 技術設計文件 (Technique README)

這份文件說明了 `AI_research` 專案的系統架構與技術設計理念。本專案的目標是建構一個基於 Multi-Agent、NotebookLM Grounded RAG 與 AI 模型複現 API 的智慧科研平台，協助研究人員管理文獻、追蹤進度，並能快速將研究論文轉化為可使用的 API。

## 系統架構設計

本專案採用前後端分離架構，後端使用 Python (FastAPI)，前端則提供輕量級的 Web Dashboard 進行互動。

### 1. 後端核心模組 (`src/` 目錄)

後端主要由以下幾個核心模組構成，分別處理不同的科研任務：

- **`server.py` (API 伺服器)**
  作為系統的進入點，使用 FastAPI 提供 RESTful API，串接前端介面與後端各項處理引擎。

- **`paper_parser.py` (論文解析模組)**
  - 職責：讀取與解析 PDF 格式的學術論文（例如使用 `pypdf`）。
  - 功能：能將論文 PDF 轉換為結構化的文本，自動拆分章節（如 Abstract, Introduction, Methodology 等），為後續的 RAG (檢索增強生成) 提供高品質的資料基礎。

- **`rag_engine.py` (RAG 引擎)**
  - 職責：實作 Grounded RAG 與文獻一頁式摘要。
  - 功能：處理文獻的向量化與檢索，使得系統能基於上傳的論文內容回答問題，類似 NotebookLM 的功能，確保 AI 的回答有所本（Grounded）。

- **`project_manager.py` (專案與筆記管理)**
  - 職責：管理使用者的研究專案進度與筆記。
  - 功能：採用類似 Obsidian 的 Vault（知識庫）概念，在 `projects/` 資料夾下管理各個專案的對話紀錄、研究筆記與進度狀態。

- **`reproduction_engine.py` (模型複現與 API 封裝)**
  - 職責：協助複現論文中的實驗與模型。
  - 功能：分析論文與關聯的開源 GitHub 專案內容，嘗試利用 AI 自動或半自動地將模型串接起來，並包裝成可直接呼叫的 REST API，同時生成對應的輸入/輸出 (Input/Output) 說明文件。

### 2. 資料儲存結構

系統在根目錄下設計了專屬的資料夾來分類儲存不同類型的科研資源：

- `papers/`：存放從網路或本機匯入的論文 PDF 原始檔案。
- `repos/`：存放與論文對應、從 GitHub clone 下來的開源專案程式碼。
- `projects/`：存放每個研究專案的獨立 Vault，包含筆記、RAG 的對話歷史等，讓各個專案的脈絡能獨立保存。

### 3. 前端介面 (`static/` 目錄)

- 提供一個基於 HTML/CSS/JS 的 Web Dashboard 介面，讓使用者可以透過瀏覽器上傳論文、管理專案進度、進行 RAG 問答以及檢視模型複現的 API 規格。

### 4. 自動化環境建置 (`setup/` 與腳本)

- 提供 `setup_env.bat` 一鍵安裝腳本，降低使用者的環境配置門檻。
- `setup/download_resources.py`：設計用於自動下載預設的開源專案與測試用論文，方便快速啟動與測試系統。

## 設計理念

1. **模組化與高內聚**：將 PDF 解析、RAG 檢索、專案管理與模型複現解耦為獨立模組，便於未來單獨升級與維護。
2. **以文獻為中心 (Paper-Centric)**：所有的功能延伸（無論是問答、筆記或是程式碼複現）都緊緊圍繞著論文本身，建立一個完整的科研閉環。
3. **無縫整合開源社群 (GitHub Integration)**：不僅僅是閱讀論文，還能直接關聯並分析論文的開源程式碼，大幅降低「閱讀」到「實作」的阻力。
