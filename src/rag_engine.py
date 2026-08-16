import os
import re
from typing import Dict, Any, List, Optional
from config import PAPERS_DIR
from paper_parser import PaperParser
from llm_provider import LLMProvider
from project_manager import ProjectManager
from vision_indexer import NVIDIAVisionIndexer
from graph_rag import GraphRAGEngine

class RAGEngine:
    """Grounded RAG Engine with GraphRAG Knowledge Graph & NVIDIA Vision Indexing."""

    def __init__(self, papers_dir: str = PAPERS_DIR):
        self.papers_dir = papers_dir
        self.llm_provider = LLMProvider()
        self.project_mgr = ProjectManager()
        self.vision_indexer = NVIDIAVisionIndexer(papers_dir)
        self.graph_rag = GraphRAGEngine()

    def query_paper(self, paper_filename: str, query: str, model_name: str = "local_qwen2.5_32b", api_key: Optional[str] = None) -> Dict[str, Any]:
        pdf_path = os.path.join(self.papers_dir, paper_filename)
        parser = PaperParser(pdf_path)
        parsed = parser.parse()

        # GraphRAG Multi-hop Entity Traversal
        graph_res = self.graph_rag.query_graph_rag(parsed, query)

        # Chinese to English keyword mapping for paper retrieval
        keyword_map = {
            "核心": "contribution", "創新": "novel", "動機": "motivation",
            "方法": "method", "架構": "architecture", "模型": "model",
            "數據": "dataset", "實驗": "experiment", "結果": "result",
            "比較": "baseline", "指標": "metric", "結論": "conclusion"
        }

        search_query = query
        for zh, en in keyword_map.items():
            if zh in query:
                search_query += f" {en}"

        query_words = [w.lower() for w in re.findall(r'\w+', search_query) if len(w) > 1]
        matches: List[Dict[str, Any]] = []

        for page in parsed["pages"]:
            text = page["text"]
            score = sum(text.lower().count(w) for w in query_words)
            if score > 0:
                matches.append({"page": page["page_number"], "score": score, "text": text[:800]})

        matches.sort(key=lambda x: x["score"], reverse=True)
        top_matches = matches[:3]

        if not top_matches and parsed["pages"]:
            top_matches = [{"page": 1, "score": 1, "text": parsed["pages"][0]["text"][:800]}]

        citations = [f"[Page {m['page']}]" for m in top_matches]
        context_str = "\n\n".join([f"Page {m['page']}:\n{m['text']}" for m in top_matches])

        prompt = f"""You are a scientific research assistant for NotebookLM workspace. Answer the user question based strictly on the paper context in Traditional Chinese.

Paper Title: {parsed['title']}
Context:
{context_str}

User Question: {query}
"""

        answer = self.llm_provider.generate(prompt, model_name, api_key)
        
        # Combine GraphRAG Knowledge Graph & Text Citations
        graph_header = f"🕸️ **[GraphRAG 實體圖譜推導]**: {graph_res['graph_citations']}\n\n"
        answer_with_citation = f"**[文獻: {parsed['title']}]** (引用 {', '.join(citations)}):\n\n" + graph_header + answer + f"\n\n### 🕸️ 知識圖譜實體關係推導表 (GraphRAG)\n\n{graph_res['table_md']}"

        return {
            "query": query,
            "answer": answer_with_citation,
            "citations": citations,
            "graph_citations": graph_res["graph_citations"],
            "relevant_pages": [m["page"] for m in top_matches]
        }

    def generate_one_page_summary(
        self, 
        paper_filename: str, 
        proj_id: str = "ai_agent_research", 
        model_name: str = "local_qwen2.5_32b", 
        api_key: Optional[str] = None, 
        nvidia_api_key: Optional[str] = None,
        force_refresh: bool = False
    ) -> Dict[str, Any]:
        lit_id = paper_filename.replace(".pdf", "")

        # Check DB Cache
        if not force_refresh:
            cached_data = self.project_mgr.get_saved_summary(proj_id, lit_id)
            if cached_data:
                print(f"[DB CACHE HIT] Loaded detailed report for {lit_id} from database vault.")
                return cached_data

        pdf_path = os.path.join(self.papers_dir, paper_filename)
        parser = PaperParser(pdf_path)
        parsed = parser.parse()

        # NVIDIA Nemotron OCR-v2 Figure & Table Indexing
        fig_items = self.vision_indexer.index_figures_and_tables(paper_filename, nvidia_api_key)
        fig_table_md = self.vision_indexer.generate_markdown_table(fig_items)

        # GraphRAG Entity & Relationship Table
        graph_res = self.graph_rag.query_graph_rag(parsed, "Main Methods and Benchmarks")

        sections = parsed["sections"]
        abstract = sections.get("Abstract", "N/A")
        intro = sections.get("Introduction", "")[:1200]
        method = (sections.get("Methodology") or sections.get("Methods", ""))[:1500]
        experiments = (sections.get("Experiments") or sections.get("Results", ""))[:1500]
        conclusion = sections.get("Conclusion", "")[:800]

        prompt = f"""請為學術論文《{parsed['title']}》撰寫一份內容極致完整、深度詳盡且附帶表格的「學術文獻全方位深度分析報告」（必須全篇使用繁體中文 Markdown 格式）。

這份報告必須極度詳細且具備學術嚴謹度，不能使用簡短文字筆記。請深入說明**本研究如何具體實現其宣稱的效果**，並將零碎數據整理為 Markdown 表格。

請依序包含以下 8 大核心分析維度：

# 📖 學術文獻全方位深度分析報告：{parsed['title']}

### 1. 💡 研究動機與產業/學術痛點 (Motivation & Background)
- 深入分析該領域目前面臨的關鍵技術瓶頸。
- 現有方法（Prior Works）的局限性與主要缺陷為何？為何現有解決方案無法滿足需求？

### 2. 📊 資料集與評測標竿 (Datasets & Benchmarks)
- 詳細說明本研究使用的數據集、訓練資料量與評測 Benchmark。
- 請整理為 Markdown 表格形式（包含：數據集名稱、資料類型、用途、規模/樣本數）。

### 3. ⚙️ 核心方法、技術架構與效果實現機制 (Detailed Methodology & Execution Pipeline)
- **【如何做到論文宣稱的效果】**：詳細說明本論文提出的演算法、數學公式、系統工作流程與核心組件。
- 逐一拆解輸入資料如何經過各個模組處理，最終產生高效能輸出的具體實現步驟。

### 4. 🚀 改善問題與技術創新點 (Addressed Problems & Innovations)
- 具體解決了上述動機中的哪些痛點？
- 條列本研究具備原創性的關鍵技術創新。

### 5. 📈 實驗效果與效能表現 (Experimental Results & Impact)
- 呈現各項主實驗與消融實驗（Ablation Study）的詳細數據。
- 詳細說明效能提升的幅度與實質影響。

### 6. ⚔️ 相較其他方法 (Baselines) 之進步與改善 (Comparative Improvement)
- 請建立 Markdown 整理「對比表格」：將本論文方法與先前 SOTA 或 Baseline 方法進行定量與定性比較。
- 表格需包含：評測指標、基線方法表現、本論文方法表現、改善幅度 (%)。

### 7. 🧪 驗證方式與評估機制 (Validation Methods & Evaluation)
- 採用了哪些驗證方法（如：定量指標、人工評測、探索軌跡分析、消融實驗）來確保結果的可靠性？

### 8. 🖼️ 論文圖表與插圖深度解析 (NVIDIA Nemotron-OCR-v2 Vision Indexing)
- 本章節將結合 NVIDIA Nemotron-OCR-v2 模型對論文中關鍵圖表與插圖的索引解析。

---
論文原始資料：
【Abstract】: {abstract}
【Introduction】: {intro}
【Methodology】: {method}
【Experiments & Results】: {experiments}
【Conclusion】: {conclusion}
"""

        summary_md = self.llm_provider.generate(prompt, model_name, api_key)
        
        # Append GraphRAG Knowledge Graph & NVIDIA Vision Indexing Table
        summary_md_final = f"> **[LLM 模型: {model_name} | GraphRAG Knowledge Graph Enabled | NVIDIA Nemotron-OCR-v2 Vision Enabled]** (全方位深度報告 - 已建檔於資料庫)\n\n" + summary_md + f"\n\n### 🕸️ GraphRAG 論文實體關係圖譜 (Knowledge Graph)\n\n{graph_res['table_md']}\n\n### 🖼️ 論文圖表與插圖深度解析索引 (NVIDIA Nemotron-OCR-v2 Vision Indexing)\n\n{fig_table_md}"

        # Save to Database Vault
        saved_data = self.project_mgr.save_summary(proj_id, lit_id, model_name, summary_md_final)
        saved_data["title"] = parsed["title"]
        saved_data["filename"] = paper_filename
        return saved_data

if __name__ == "__main__":
    rag = RAGEngine()
    res = rag.generate_one_page_summary("ReAct_2210.03629.pdf", force_refresh=True)
    print(res["summary_md"][:800])
