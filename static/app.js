document.addEventListener("DOMContentLoaded", () => {
    // State Management
    const state = {
        projects: [],
        papers: [],
        repos: [],
        currentPaper: null,
        pinnedNotes: [],
        activeTab: "tab-vault"
    };

    // DOM Elements
    const navButtons = document.querySelectorAll(".nav-btn");
    const tabPanes = document.querySelectorAll(".tab-pane");

    const activeTabTitle = document.getElementById("active-tab-title");
    const activeTabSub = document.getElementById("active-tab-sub");

    const projCount = document.getElementById("proj-count");
    const paperCount = document.getElementById("paper-count");
    const repoCount = document.getElementById("repo-count");

    const projectListContainer = document.getElementById("project-list-container");
    const paperListContainer = document.getElementById("paper-list-container");
    const repoListContainer = document.getElementById("repo-list-container");

    const paperSelect = document.getElementById("paper-select");
    const modelSelect = document.getElementById("model-select");
    const geminiKeyInput = document.getElementById("gemini-key-input");
    const nvidiaKeyInput = document.getElementById("nvidia-key-input");

    const chatMessages = document.getElementById("chat-messages");
    const chatInput = document.getElementById("chat-input");
    const btnSendChat = document.getElementById("btn-send-chat");

    const pinnedNotesContainer = document.getElementById("pinned-notes-container");
    const btnGenerateSummary = document.getElementById("btn-generate-summary");
    const btnForceSummary = document.getElementById("btn-force-summary");

    const summaryModal = document.getElementById("summary-modal");
    const summaryContent = document.getElementById("summary-content");
    const btnCloseModal = document.getElementById("btn-close-modal");

    const reproducePaperSelect = document.getElementById("reproduce-paper-select");
    const btnRunReproduction = document.getElementById("btn-run-reproduction");
    const terminalLog = document.getElementById("terminal-log");
    const apiDocsContainer = document.getElementById("api-docs-container");
    const apiStatusBadge = document.getElementById("api-status-badge");

    const btnRefresh = document.getElementById("btn-refresh");
    const btnNewProject = document.getElementById("btn-new-project");

    const importUrlInput = document.getElementById("import-url-input");
    const btnImportUrl = document.getElementById("btn-import-url");
    const importStatus = document.getElementById("import-status");

    // Initialize App
    init();

    function init() {
        setupTabNavigation();
        fetchInitialData();
        setupEventListeners();
    }

    function setupTabNavigation() {
        const titles = {
            "tab-vault": {
                title: "專案與文獻庫 (Obsidian / Zotero Style)",
                sub: "管理學術研究專案、自動下載之論文 PDF 與 GitHub 開源程式庫"
            },
            "tab-notebooklm": {
                title: "NotebookLM 文獻精讀區 (Grounded RAG & 筆記)",
                sub: "針對單篇學術論文進行零幻覺互動問答、重點釘選與深度報告"
            },
            "tab-reproduction": {
                title: "AI 模型複現與 REST API 服務 Portal",
                sub: "自動解析論文演算法、於沙盒中複現 PyTorch 程式碼，並對外發布 REST API"
            }
        };

        navButtons.forEach(btn => {
            btn.addEventListener("click", () => {
                const targetTab = btn.getAttribute("data-tab");
                navButtons.forEach(b => b.classList.remove("active"));
                tabPanes.forEach(p => p.classList.remove("active"));

                btn.classList.add("active");
                document.getElementById(targetTab).classList.add("active");

                activeTabTitle.textContent = titles[targetTab].title;
                activeTabSub.textContent = titles[targetTab].sub;
                state.activeTab = targetTab;

                // Load initial AI report when switching to NotebookLM tab
                if (targetTab === "tab-notebooklm" && state.currentPaper) {
                    loadNotebookLMWorkspace(state.currentPaper);
                }
            });
        });
    }

    function setupEventListeners() {
        btnRefresh.addEventListener("click", fetchInitialData);
        btnNewProject.addEventListener("click", handleCreateNewProject);

        btnImportUrl.addEventListener("click", handleImportUrl);

        btnSendChat.addEventListener("click", handleSendChatMessage);
        chatInput.addEventListener("keypress", (e) => {
            if (e.key === "Enter") handleSendChatMessage();
        });

        btnGenerateSummary.addEventListener("click", () => handleGenerateSummary(false));
        btnForceSummary.addEventListener("click", () => handleGenerateSummary(true));
        btnCloseModal.addEventListener("click", () => summaryModal.classList.remove("active"));

        btnRunReproduction.addEventListener("click", handleRunReproduction);
    }

    async function handleImportUrl() {
        const url = importUrlInput.value.trim();
        if (!url) {
            alert("請輸入有效的 arXiv 或文獻超連結！");
            return;
        }

        importStatus.style.display = "block";
        importStatus.style.color = "#38bdf8";
        importStatus.textContent = "⏳ 1/2 正在從超連結下載文獻 PDF...";

        const selectedModel = modelSelect ? modelSelect.value : "local_qwen2.5_32b";
        const apiKey = geminiKeyInput ? geminiKeyInput.value.trim() : "";
        const nvidiaKey = nvidiaKeyInput ? nvidiaKeyInput.value.trim() : "";

        try {
            const res = await fetch("/api/projects/ai_agent_research/import_url", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    url: url,
                    proj_id: "ai_agent_research",
                    model_name: selectedModel,
                    api_key: apiKey || null,
                    nvidia_api_key: nvidiaKey || null
                })
            });

            importStatus.textContent = "⚙️ 2/2 下載完成！正在自動分析文獻結構，生成 8 大維度深度報告並建檔...";
            const data = await res.json();

            if (data.status === "success") {
                importStatus.style.color = "#10b981";
                importStatus.textContent = `✅ [成功] 已成功下載 ${data.filename}，並完成深度報告建檔！`;
                importUrlInput.value = "";

                // Refresh vault lists
                await fetchInitialData();

                // Show generated report in modal
                const summaryData = data.summary;
                summaryContent.innerHTML = `<div style="background:rgba(16,185,129,0.2); color:#10b981; padding:6px 12px; border-radius:6px; margin-bottom:12px; font-weight:600; font-size:12px;">✨ [新下載文章並已自動建檔] 檔案：${data.filename}</div><pre>${summaryData.summary_md}</pre>`;
                summaryModal.classList.add("active");
            } else {
                importStatus.style.color = "#ef4444";
                importStatus.textContent = "❌ 下載或處理失敗：" + (data.detail || "未知錯誤");
            }
        } catch (e) {
            importStatus.style.color = "#ef4444";
            importStatus.textContent = "❌ 下載或處理失敗，請檢查網路超連結。";
        }
    }

    async function fetchInitialData() {
        try {
            const [projRes, paperRes, repoRes] = await Promise.all([
                fetch("/api/projects").then(r => r.json()),
                fetch("/api/papers").then(r => r.json()),
                fetch("/api/repos").then(r => r.json())
            ]);

            state.projects = projRes;
            state.papers = paperRes;
            state.repos = repoRes;

            renderVaultData();
            populatePaperSelectors();
        } catch (e) {
            console.error("Failed to fetch initial data", e);
        }
    }

    function renderVaultData() {
        // Projects List
        projCount.textContent = state.projects.length;
        projectListContainer.innerHTML = state.projects.map(p => `
            <div class="item-card">
                <div class="item-title">📂 ${p.name}</div>
                <div class="item-sub">${p.description}</div>
                <div class="item-sub" style="margin-top:4px; font-size:11px; color:#38bdf8;">Created: ${p.created_at}</div>
            </div>
        `).join("");

        // Papers List
        paperCount.textContent = state.papers.length;
        paperListContainer.innerHTML = state.papers.map(p => `
            <div class="item-card paper-item" data-paper="${p.filename}" style="cursor:pointer; border:1px solid rgba(56,189,248,0.2);">
                <div class="item-title">📄 ${p.filename}</div>
                <div class="item-sub" style="color:#38bdf8;">👉 點擊開啟 NotebookLM 深度精讀與 GraphRAG 問答</div>
            </div>
        `).join("");

        // Click paper to switch to NotebookLM tab
        paperListContainer.querySelectorAll(".paper-item").forEach(card => {
            card.addEventListener("click", () => {
                const paperFilename = card.getAttribute("data-paper");
                state.currentPaper = paperFilename;
                if (paperSelect) paperSelect.value = paperFilename;

                // Trigger click on NotebookLM Nav Button
                const notebookLmBtn = document.querySelector('button[data-tab="tab-notebooklm"]');
                if (notebookLmBtn) notebookLmBtn.click();
            });
        });

        // Repos List
        repoCount.textContent = state.repos.length;
        repoListContainer.innerHTML = state.repos.map(r => `
            <div class="item-card">
                <div class="item-title">💻 ${r.name}</div>
                <div class="item-sub">Cloned at ${r.path}</div>
            </div>
        `).join("");
    }

    function populatePaperSelectors() {
        if (!state.papers.length) return;

        const optionsHtml = state.papers.map(p => `
            <option value="${p.filename}">${p.filename}</option>
        `).join("");

        paperSelect.innerHTML = optionsHtml;
        reproducePaperSelect.innerHTML = optionsHtml;
        state.currentPaper = state.papers[0].filename;

        paperSelect.addEventListener("change", (e) => {
            state.currentPaper = e.target.value;
            loadNotebookLMWorkspace(state.currentPaper);
        });

        // Load initial workspace for default paper
        loadNotebookLMWorkspace(state.currentPaper);
    }

    async function loadNotebookLMWorkspace(paperFilename) {
        state.currentPaper = paperFilename;

        // Reset chat messages with loading state
        chatMessages.innerHTML = `
            <div class="message system-msg">
                <div class="msg-avatar">🤖</div>
                <div class="msg-content">
                    <p>⏳ 正在從資料庫庫房讀取《${paperFilename}》的預設 AI 深度學術分析報告與 NVIDIA Nemotron-OCR-v2 圖表索引...</p>
                </div>
            </div>
        `;

        const selectedModel = modelSelect ? modelSelect.value : "local_qwen2.5_32b";
        const apiKey = geminiKeyInput ? geminiKeyInput.value.trim() : "";
        const nvidiaKey = nvidiaKeyInput ? nvidiaKeyInput.value.trim() : "";

        try {
            const res = await fetch("/api/notebooklm/summary", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    paper_filename: paperFilename,
                    proj_id: "ai_agent_research",
                    model_name: selectedModel,
                    api_key: apiKey || null,
                    nvidia_api_key: nvidiaKey || null,
                    force_refresh: false
                })
            });
            const data = await res.json();
            const reportMd = data.summary_md;

            // Render First Chat Message with Auto AI Report & Guided Questions
            chatMessages.innerHTML = `
                <div class="message system-msg">
                    <div class="msg-avatar">🤖</div>
                    <div class="msg-content">
                        <div style="background:rgba(59,130,246,0.15); color:#60a5fa; padding:6px 12px; border-radius:6px; margin-bottom:12px; font-weight:600; font-size:12px;">
                            ✨ [預設 AI 論文深度分析報告 & NVIDIA Nemotron-OCR-v2 視覺圖表索引] - 已自動從資料庫載入
                        </div>
                        <pre style="white-space:pre-wrap; background:rgba(15,23,42,0.6); padding:12px; border-radius:8px; max-height:420px; overflow-y:auto; font-size:13px;">${reportMd}</pre>

                        <div style="margin-top:16px; padding:12px; background:rgba(16,185,129,0.1); border:1px solid rgba(16,185,129,0.3); border-radius:8px;">
                            <h4 style="margin:0 0 8px 0; color:#10b981; font-size:14px;">💡 後續深度對話引導 (建議可提問以下方向)：</h4>
                            <ul style="margin:0; padding-left:20px; font-size:13px; color:#cbd5e1; line-height:1.6;">
                                <li><strong>核心演算法實現細節：</strong>「請詳細說明論文中 <em>Thought-Action-Observation</em> 迴圈在程式碼中如何實作？」</li>
                                <li><strong>實驗與消融分析：</strong>「這篇論文在 <em>HotPotQA</em> 或 <em>ALFWorld</em> 上的消融實驗 (Ablation Study) 結果為何？」</li>
                                <li><strong>模型限制與改進：</strong>「本論文方法相較於最新 SOTA 模型，有哪些主要缺點或限制？」</li>
                                <li><strong>程式碼複現：</strong>「如何在 PyTorch 沙盒中複現這篇論文的基礎 API 介面？」</li>
                            </ul>
                        </div>
                    </div>
                </div>
            `;
        } catch (e) {
            chatMessages.innerHTML = `
                <div class="message system-msg">
                    <div class="msg-avatar">🤖</div>
                    <div class="msg-content">
                        歡迎使用 <strong>NotebookLM 模式</strong>！已選擇論文《${paperFilename}》。您可以在下方對話框進行零幻覺互動問答。
                    </div>
                </div>
            `;
        }

        // Render pinned notes
        renderPinnedNotes();

        // Fetch and render NVIDIA Nemotron-OCR-v2 Figures for selected paper
        fetchAndRenderOCRFigures(paperFilename);
    }

    async function fetchAndRenderOCRFigures(paperFilename) {
        const ocrFiguresContainer = document.getElementById("ocr-figures-container");
        if (!ocrFiguresContainer) return;

        ocrFiguresContainer.innerHTML = `<div class="empty-state">⏳ 正在呼叫 NVIDIA Nemotron-OCR-v2 掃描《${paperFilename}》之圖表與插圖...</div>`;

        const nvidiaKey = nvidiaKeyInput ? nvidiaKeyInput.value.trim() : "";

        try {
            const res = await fetch("/api/notebooklm/ocr_figures", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    paper_filename: paperFilename,
                    nvidia_api_key: nvidiaKey || null
                })
            });
            const data = await res.json();
            const items = data.items || [];

            if (!items.length) {
                ocrFiguresContainer.innerHTML = `<div class="empty-state">此論文未偵測到獨立 Caption 圖表。</div>`;
                return;
            }

            ocrFiguresContainer.innerHTML = items.map(item => `
                <div class="item-card" style="border:1px solid rgba(56,189,248,0.25); background:rgba(15,23,42,0.6); padding:12px; border-radius:8px;">
                    <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:8px;">
                        <span style="font-weight:700; color:#38bdf8; font-size:13px;">${item.type === "Figure" ? "🖼️ Figure" : "📊 Table"}</span>
                        <span style="font-size:10px; background:rgba(16,185,129,0.2); color:#10b981; padding:2px 6px; border-radius:4px;">NVIDIA OCR Verified</span>
                    </div>
                    <div style="font-size:12px; color:#cbd5e1; background:rgba(30,41,59,0.8); padding:6px 8px; border-radius:4px; font-family:monospace; margin-bottom:8px; word-break:break-all;">
                        ${item.caption}
                    </div>
                    <div style="font-size:12px; color:#94a3b8; line-height:1.4;">
                        ${item.explanation}
                    </div>
                </div>
            `).join("");
        } catch (e) {
            ocrFiguresContainer.innerHTML = `<div class="empty-state" style="color:#ef4444;">讀取圖表分析失敗。</div>`;
        }
    }

    async function handleSendChatMessage() {
        const query = chatInput.value.trim();
        if (!query) return;

        appendChatMessage("user", query);
        chatInput.value = "";

        const selectedModel = modelSelect ? modelSelect.value : "local_qwen2.5_32b";
        const apiKey = geminiKeyInput ? geminiKeyInput.value.trim() : "";

        try {
            const res = await fetch("/api/notebooklm/query", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    paper_filename: state.currentPaper || (state.papers[0] ? state.papers[0].filename : ""),
                    query: query,
                    model_name: selectedModel,
                    api_key: apiKey || null
                })
            });
            const data = await res.json();

            appendChatMessage("ai", data.answer, query, data);
        } catch (e) {
            appendChatMessage("ai", "處理請求時發生錯誤，請檢查後端服務通訊。");
        }
    }

    function appendChatMessage(sender, text, rawQuestion = "", fullData = null) {
        const msgDiv = document.createElement("div");
        msgDiv.className = `message ${sender === "user" ? "user-msg" : "system-msg"}`;

        const avatar = sender === "user" ? "👤" : "🤖";
        let contentHtml = `
            <div class="msg-avatar">${avatar}</div>
            <div class="msg-content">
                <div>${(text || "").replace(/\n/g, "<br>")}</div>
        `;

        if (sender === "ai" && fullData) {
            contentHtml += `
                <button class="btn btn-secondary pin-btn" style="margin-top:10px; font-size:11px;" data-q="${encodeURIComponent(rawQuestion)}" data-a="${encodeURIComponent(text)}">
                    📌 釘選至此論文筆記
                </button>
            `;
        }

        contentHtml += `</div>`;
        msgDiv.innerHTML = contentHtml;
        chatMessages.appendChild(msgDiv);
        chatMessages.scrollTop = chatMessages.scrollHeight;

        // Add click handler for pin button
        const pinBtn = msgDiv.querySelector(".pin-btn");
        if (pinBtn) {
            pinBtn.addEventListener("click", () => {
                const q = decodeURIComponent(pinBtn.getAttribute("data-q"));
                const a = decodeURIComponent(pinBtn.getAttribute("data-a"));
                handlePinNote(q, a);
            });
        }
    }

    async function handlePinNote(question, answer) {
        try {
            const res = await fetch("/api/notebooklm/pin", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    proj_id: "ai_agent_research",
                    lit_id: (state.currentPaper || "paper").replace(".pdf", ""),
                    question: question,
                    answer: answer
                })
            });
            const data = await res.json();
            state.pinnedNotes = data.notes;
            renderPinnedNotes();
            alert("📌 筆記已成功釘選並儲存於專案庫！");
        } catch (e) {
            alert("釘選筆記失敗");
        }
    }

    function renderPinnedNotes() {
        if (!state.pinnedNotes || !state.pinnedNotes.length) {
            pinnedNotesContainer.innerHTML = `<div class="empty-state">尚無釘選筆記。在右側問答中點擊「釘選至專案」即可儲存。</div>`;
            return;
        }

        pinnedNotesContainer.innerHTML = state.pinnedNotes.map(n => `
            <div class="item-card" style="margin-bottom:8px;">
                <div class="item-title" style="font-weight:600; color:#38bdf8;">Q: ${n.question}</div>
                <div class="item-sub" style="margin-top:4px; font-size:12px;">A: ${n.answer.slice(0, 100)}...</div>
                <div class="item-sub" style="margin-top:4px; font-size:10px; color:#64748b;">Pinned at: ${n.pinned_at}</div>
            </div>
        `).join("");
    }

    async function handleGenerateSummary(forceRefresh = false) {
        summaryContent.innerHTML = forceRefresh
            ? "<p>正在使用選定模型重新分析論文，生成 8 大維度深度報告並更新資料庫...</p>"
            : "<p>正在搜尋資料庫快取或生成 8 大維度學術文獻深度分析報告...</p>";
        summaryModal.classList.add("active");

        const selectedModel = modelSelect ? modelSelect.value : "local_qwen2.5_32b";
        const apiKey = geminiKeyInput ? geminiKeyInput.value.trim() : "";

        try {
            const res = await fetch("/api/notebooklm/summary", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    paper_filename: state.currentPaper || (state.papers[0] ? state.papers[0].filename : ""),
                    proj_id: "ai_agent_research",
                    model_name: selectedModel,
                    api_key: apiKey || null,
                    force_refresh: forceRefresh
                })
            });
            const data = await res.json();

            const cacheBadge = data.cached
                ? `<div style="background:rgba(16,185,129,0.2); color:#10b981; padding:6px 12px; border-radius:6px; margin-bottom:12px; font-weight:600; font-size:12px;">✅ [資料庫已建檔 (Cached)] 讀取時間：${data.saved_at || "Vault Cache"}</div>`
                : `<div style="background:rgba(59,130,246,0.2); color:#3b82f6; padding:6px 12px; border-radius:6px; margin-bottom:12px; font-weight:600; font-size:12px;">✨ [新生成深度報告並已建檔] 模型：${data.model_name}</div>`;

            summaryContent.innerHTML = cacheBadge + `<pre>${data.summary_md}</pre>`;
        } catch (e) {
            summaryContent.innerHTML = "<p>生成報告失敗。</p>";
        }
    }

    async function handleRunReproduction() {
        const paperFile = reproducePaperSelect.value;
        if (!paperFile) return;

        terminalLog.innerHTML = `<div class="log-line" style="color:#38bdf8;">[INIT] Loading paper structure for ${paperFile}...</div>`;
        apiDocsContainer.innerHTML = `<p>正在生成 PyTorch 演算法與 FastAPI REST API 包裝...</p>`;
        apiStatusBadge.textContent = "Generating...";
        apiStatusBadge.className = "badge badge-warning";

        try {
            const res = await fetch("/api/reproduce", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ paper_filename: paperFile })
            });
            const data = await res.json();

            // Render terminal logs
            terminalLog.innerHTML = data.execution_logs.map(log => `
                <div class="log-line">${log}</div>
            `).join("");

            // Render API docs
            const docs = data.api_docs;
            apiDocsContainer.innerHTML = `
                <div style="margin-bottom:16px;">
                    <h3>🎯 Endpoint: <span style="color:#38bdf8;">${docs.method} ${docs.endpoint}</span></h3>
                    <p style="color:#94a3b8;">論文：${docs.paper_title}</p>
                </div>

                <div style="margin-bottom:16px;">
                    <h4>📥 Input Schema:</h4>
                    <pre>${JSON.stringify(docs.input_schema, null, 2)}</pre>
                </div>

                <div style="margin-bottom:16px;">
                    <h4>📤 Output Schema:</h4>
                    <pre>${JSON.stringify(docs.output_schema, null, 2)}</pre>
                </div>

                <div style="margin-bottom:16px;">
                    <h4>🚀 cURL Request Command:</h4>
                    <pre>${docs.curl_example}</pre>
                </div>

                <div>
                    <h4>🐍 Python Request Code:</h4>
                    <pre>${docs.python_example}</pre>
                </div>
            `;

            apiStatusBadge.textContent = "API Live (Online)";
            apiStatusBadge.className = "badge badge-success";
        } catch (e) {
            terminalLog.innerHTML = `<div class="log-line" style="color:#ef4444;">[ERROR] Reproduction pipeline encountered error.</div>`;
            apiStatusBadge.textContent = "Failed";
            apiStatusBadge.className = "badge badge-danger";
        }
    }

    async function handleCreateNewProject() {
        const name = prompt("請輸入新專案名稱：", "Quantum LLM Agents");
        if (!name) return;
        const desc = prompt("請輸入專案描述：", "Researching quantum agent architectures.");

        try {
            await fetch("/api/projects", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ name: name, description: desc || "" })
            });
            fetchInitialData();
            alert("專案建立成功！");
        } catch (e) {
            alert("建立專案失敗");
        }
    }
});
