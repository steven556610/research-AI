# 🔬 AI for Research (科研智慧體平台)

基於 Multi-Agent、NotebookLM Grounded RAG 與 AI 模型複現 API 的智慧科研平台。

---

## 🛠️ 環境建置與安裝步驟 (Environment Setup)

### 方式 1：使用一鍵安裝腳本 (Windows CMD)
雙擊執行專案根目錄下的 `setup_env.bat`，將自動安裝依賴套件並啟動服務。

### 方式 2：手動安裝步驟

1. **安裝 Python 套件**：
   ```bash
   pip install -r requirements.txt
   ```

2. **安裝 Playwright 瀏覽器核心 (可選，用於動態網頁處理)**：
   ```bash
   python -m playwright install chromium
   ```

3. **下載預設開源專案與論文 PDF**：
   ```bash
   python setup/download_resources.py
   ```

4. **啟動 Web 服務**：
   ```bash
   python src/server.py
   ```

服務啟動後，請在瀏覽器開啟 [http://127.0.0.1:8000](http://127.0.0.1:8000) 即可使用！

---

## 📁 專案目錄結構

- `requirements.txt`：套件依賴清單
- `setup_env.bat`：一鍵建置環境腳本
- `setup/download_resources.py`：開源 Repos 與論文 PDF 下載器
- `src/server.py`：FastAPI 後端主程式
- `src/paper_parser.py`：PDF 論文解析模組
- `src/rag_engine.py`：Grounded RAG 與一頁式摘要引擎
- `src/project_manager.py`：Obsidian 風格專案 Vault 管理器
- `src/reproduction_engine.py`：AI 模型複現與 REST API 封裝器
- `static/`：Web Dashboard 介面 (HTML/CSS/JS)
- `papers/`：存放下載之論文 PDF 檔案
- `repos/`：存放 Clone 之 GitHub 開源專案
- `projects/`：存放專案筆記與對話紀錄 Vault
