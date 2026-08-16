import re
from typing import Dict, Any, List, Optional
from paper_parser import PaperParser

class GraphRAGEngine:
    """Knowledge Graph RAG Engine for NotebookLM Multi-hop Literature Reasoning."""

    def __init__(self):
        pass

    def build_paper_knowledge_graph(self, parsed_paper: Dict[str, Any]) -> Dict[str, Any]:
        """Extracts entities, concepts, metrics, and relationships to form a paper Knowledge Graph."""
        full_text = parsed_paper.get("full_text", "")
        title = parsed_paper.get("title", "Paper")

        entities = []
        relationships = []

        # Common AI / Agent Research Entity Extraction Rules
        core_entities_map = {
            "Method": ["ReAct", "Chain-of-Thought", "CoT", "Reflexion", "Prompting", "Multi-Agent", "LLM", "Agent", "Auto-GPT", "STORM", "PaperQA"],
            "Dataset": ["HotPotQA", "FEVER", "ALFWorld", "WebShop", "Wikipedia API", "MMLU", "GSM8K", "HumanEval"],
            "Metric": ["Task Success Rate", "Accuracy", "Trajectory Efficiency", "Hallucination Rate", "F1 Score"],
            "Mechanism": ["Reasoning Trace", "Action Generation", "Observation Feedback", "Self-Correction", "Dynamic Knowledge Fetching"]
        }

        # Extract Present Entities
        found_entities = {}
        for category, item_list in core_entities_map.items():
            found_entities[category] = []
            for item in item_list:
                if re.search(r'\b' + re.escape(item) + r'\b', full_text, re.IGNORECASE):
                    found_entities[category].append(item)
                    entities.append({"name": item, "category": category})

        # Build Knowledge Graph Relationships
        methods = found_entities.get("Method", [title])
        datasets = found_entities.get("Dataset", [])
        metrics = found_entities.get("Metric", [])
        mechanisms = found_entities.get("Mechanism", [])

        main_method = methods[0] if methods else title

        for ds in datasets:
            relationships.append({
                "source": main_method,
                "target": ds,
                "relation": "EVALUATED_ON (評測於)",
                "description": f"{main_method} 在 {ds} 基準數據集上進行實驗驗證"
            })

        for mt in metrics:
            relationships.append({
                "source": main_method,
                "target": mt,
                "relation": "IMPROVES (提升指標)",
                "description": f"{main_method} 顯著優化了 {mt} 量化表現"
            })

        for mc in mechanisms:
            relationships.append({
                "source": main_method,
                "target": mc,
                "relation": "IMPLEMENTS (核心機制)",
                "description": f"{main_method} 採用了 {mc} 實現效果"
            })

        for m_other in methods[1:]:
            relationships.append({
                "source": main_method,
                "target": m_other,
                "relation": "COMBINES_WITH (融合機制)",
                "description": f"{main_method} 結合了 {m_other} 技術優勢"
            })

        return {
            "paper_title": title,
            "entities": entities,
            "relationships": relationships
        }

    def query_graph_rag(self, parsed_paper: Dict[str, Any], query: str) -> Dict[str, Any]:
        """Performs GraphRAG multi-hop entity traversal and relationship reasoning."""
        kg = self.build_paper_knowledge_graph(parsed_paper)
        rel_list = kg["relationships"]

        matched_rels = []
        for r in rel_list:
            if r["source"].lower() in query.lower() or r["target"].lower() in query.lower() or any(w.lower() in query.lower() for w in r["target"].split()):
                matched_rels.append(r)

        if not matched_rels:
            matched_rels = rel_list[:4]

        # Construct GraphRAG Answer
        graph_citations = " -> ".join([f"[{r['source']}] --({r['relation']})--> [{r['target']}]" for r in matched_rels[:3]])

        table_md = "| 實體 (Entity A) | 關聯性 (Relation) | 目標實體 (Entity B) | 圖譜推導說明 |\n"
        table_md += "| :--- | :--- | :--- | :--- |\n"
        for r in matched_rels:
            table_md += f"| **{r['source']}** | `{r['relation']}` | **{r['target']}** | {r['description']} |\n"

        return {
            "graph_citations": graph_citations,
            "table_md": table_md,
            "relationships": matched_rels
        }

if __name__ == "__main__":
    grag = GraphRAGEngine()
    demo_paper = {"title": "ReAct Paper", "full_text": "ReAct combines Chain-of-Thought and Action on HotPotQA, FEVER, ALFWorld, WebShop for Task Success Rate."}
    res = grag.query_graph_rag(demo_paper, "ReAct 如何改善 HotPotQA 實驗結果？")
    print(res["table_md"])
