import os
import json
import time
from typing import Dict, Any, List, Optional
from config import PROJECTS_DIR, PAPERS_DIR
from paper_parser import PaperParser

class ProjectManager:
    """Manages research projects, literature notes, and Obsidian-style Vaults."""

    def __init__(self, projects_dir: str = PROJECTS_DIR):
        self.projects_dir = projects_dir
        os.makedirs(self.projects_dir, exist_ok=True)
        self._ensure_default_project()

    def _ensure_default_project(self):
        default_proj = os.path.join(self.projects_dir, "default_project")
        if not os.path.exists(default_proj):
            self.create_project("AI Agent Research", "Research on LLM Agents, Literature RAG, and Code Reproduction.")

    def list_projects(self) -> List[Dict[str, Any]]:
        projects = []
        for item in os.listdir(self.projects_dir):
            proj_path = os.path.join(self.projects_dir, item)
            meta_path = os.path.join(proj_path, "project.json")
            if os.path.isdir(proj_path) and os.path.exists(meta_path):
                with open(meta_path, "r", encoding="utf-8") as f:
                    projects.append(json.load(f))
        return projects

    def create_project(self, name: str, description: str) -> Dict[str, Any]:
        proj_id = name.lower().replace(" ", "_").replace("-", "_")
        proj_path = os.path.join(self.projects_dir, proj_id)
        os.makedirs(os.path.join(proj_path, "notes"), exist_ok=True)
        os.makedirs(os.path.join(proj_path, "literature"), exist_ok=True)
        os.makedirs(os.path.join(proj_path, "reproductions"), exist_ok=True)

        metadata = {
            "id": proj_id,
            "name": name,
            "description": description,
            "created_at": time.strftime("%Y-%m-%d %H:%M:%S"),
            "literature_count": 0,
            "notes_count": 0
        }

        with open(os.path.join(proj_path, "project.json"), "w", encoding="utf-8") as f:
            json.dump(metadata, f, ensure_ascii=False, indent=2)

        # Write initial README.md (Obsidian style)
        readme_content = f"""# {name}

> {description}

## Literature Vault
- All research papers and NotebookLM pages for this project.

## Progress & Notes
- Interactive Q&A logs and pinned notes.
"""
        with open(os.path.join(proj_path, "README.md"), "w", encoding="utf-8") as f:
            f.write(readme_content)

        return metadata

    def get_project_details(self, proj_id: str) -> Optional[Dict[str, Any]]:
        proj_path = os.path.join(self.projects_dir, proj_id)
        meta_path = os.path.join(proj_path, "project.json")
        if not os.path.exists(meta_path):
            return None

        with open(meta_path, "r", encoding="utf-8") as f:
            meta = json.load(f)

        lit_dir = os.path.join(proj_path, "literature")
        literature_items = []
        if os.path.exists(lit_dir):
            for file in os.listdir(lit_dir):
                if file.endswith(".json"):
                    with open(os.path.join(lit_dir, file), "r", encoding="utf-8") as f:
                        literature_items.append(json.load(f))

        notes_dir = os.path.join(proj_path, "notes")
        notes = []
        if os.path.exists(notes_dir):
            for file in os.listdir(notes_dir):
                if file.endswith(".json"):
                    with open(os.path.join(notes_dir, file), "r", encoding="utf-8") as f:
                        notes.append(json.load(f))

        meta["literature"] = literature_items
        meta["notes"] = notes
        return meta

    def add_literature_to_project(self, proj_id: str, paper_filename: str) -> Dict[str, Any]:
        proj_path = os.path.join(self.projects_dir, proj_id)
        if not os.path.exists(proj_path):
            raise ValueError(f"Project {proj_id} not found.")

        pdf_path = os.path.join(PAPERS_DIR, paper_filename)
        parser = PaperParser(pdf_path)
        parsed = parser.parse()

        lit_id = paper_filename.replace(".pdf", "")
        lit_meta = {
            "id": lit_id,
            "filename": paper_filename,
            "title": parsed["title"],
            "num_pages": parsed["num_pages"],
            "sections": list(parsed["sections"].keys()),
            "abstract": parsed["sections"].get("Abstract", "")[:500] + "...",
            "pinned_notes": [],
            "qa_history": [],
            "added_at": time.strftime("%Y-%m-%d %H:%M:%S")
        }

        lit_path = os.path.join(proj_path, "literature", f"{lit_id}.json")
        with open(lit_path, "w", encoding="utf-8") as f:
            json.dump(lit_meta, f, ensure_ascii=False, indent=2)

        return lit_meta

    def pin_note(self, proj_id: str, lit_id: str, question: str, answer: str) -> Dict[str, Any]:
        proj_path = os.path.join(self.projects_dir, proj_id)
        lit_path = os.path.join(proj_path, "literature", f"{lit_id}.json")
        
        if not os.path.exists(lit_path):
            raise ValueError(f"Literature {lit_id} not found in project {proj_id}")

        with open(lit_path, "r", encoding="utf-8") as f:
            lit_meta = json.load(f)

        note_entry = {
            "id": f"note_{int(time.time()*1000)}",
            "question": question,
            "answer": answer,
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
        }

        lit_meta.setdefault("pinned_notes", []).append(note_entry)

        with open(lit_path, "w", encoding="utf-8") as f:
            json.dump(lit_meta, f, ensure_ascii=False, indent=2)

        return note_entry

    def get_saved_summary(self, proj_id: str, lit_id: str) -> Optional[Dict[str, Any]]:
        proj_path = os.path.join(self.projects_dir, proj_id)
        summary_path = os.path.join(proj_path, "literature", f"{lit_id}_summary.json")
        if os.path.exists(summary_path):
            with open(summary_path, "r", encoding="utf-8") as f:
                return json.load(f)
        return None

    def save_summary(self, proj_id: str, lit_id: str, model_name: str, summary_md: str) -> Dict[str, Any]:
        proj_path = os.path.join(self.projects_dir, proj_id)
        lit_dir = os.path.join(proj_path, "literature")
        os.makedirs(lit_dir, exist_ok=True)

        summary_data = {
            "lit_id": lit_id,
            "model_name": model_name,
            "summary_md": summary_md,
            "saved_at": time.strftime("%Y-%m-%d %H:%M:%S"),
            "cached": True
        }

        # Save JSON metadata & MD document in vault
        summary_path = os.path.join(lit_dir, f"{lit_id}_summary.json")
        with open(summary_path, "w", encoding="utf-8") as f:
            json.dump(summary_data, f, ensure_ascii=False, indent=2)

        md_path = os.path.join(lit_dir, f"{lit_id}_summary.md")
        with open(md_path, "w", encoding="utf-8") as f:
            f.write(summary_md)

        return summary_data
