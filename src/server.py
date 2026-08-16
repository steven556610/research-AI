import os
import sys
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel
from typing import Optional, List, Dict, Any

from config import BASE_DIR, PAPERS_DIR, REPOS_DIR, STATIC_DIR
from project_manager import ProjectManager
from rag_engine import RAGEngine
from reproduction_engine import ReproductionEngine
from downloader import PaperDownloader
from vision_indexer import NVIDIAVisionIndexer

app = FastAPI(
    title="AI for Research Platform API",
    description="Backend API for Literature Management, URL Paper Ingestion, Auto-Report Generation, Model Reproduction, and NVIDIA OCR Figure Indexing.",
    version="1.4.0"
)

# Core Service Engine Instances
project_mgr = ProjectManager()
rag_engine = RAGEngine()
reproduction_engine = ReproductionEngine()
paper_downloader = PaperDownloader()
vision_indexer = NVIDIAVisionIndexer()

# Mount Static UI Files
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

# Request Models
class CreateProjectReq(BaseModel):
    name: str
    description: str

class AddLiteratureReq(BaseModel):
    paper_filename: str

class ImportUrlReq(BaseModel):
    url: str
    proj_id: Optional[str] = "ai_agent_research"
    model_name: Optional[str] = "local_qwen2.5_32b"
    api_key: Optional[str] = None
    nvidia_api_key: Optional[str] = None

class NotebookLMQueryReq(BaseModel):
    paper_filename: str
    query: str
    model_name: Optional[str] = "local_qwen2.5_32b"
    api_key: Optional[str] = None

class NotebookLMSummaryReq(BaseModel):
    paper_filename: str
    proj_id: Optional[str] = "ai_agent_research"
    model_name: Optional[str] = "local_qwen2.5_32b"
    api_key: Optional[str] = None
    nvidia_api_key: Optional[str] = None
    force_refresh: Optional[bool] = False

class OCRFiguresReq(BaseModel):
    paper_filename: str
    nvidia_api_key: Optional[str] = None

class PinNoteReq(BaseModel):
    proj_id: str
    lit_id: str
    question: str
    answer: str

class ReproduceReq(BaseModel):
    paper_filename: str

# API Endpoints
@app.get("/api/projects")
def get_projects():
    return project_mgr.list_projects()

@app.post("/api/projects")
def create_project(req: CreateProjectReq):
    return project_mgr.create_project(req.name, req.description)

@app.get("/api/projects/{proj_id}")
def get_project_details(proj_id: str):
    details = project_mgr.get_project_details(proj_id)
    if not details:
        raise HTTPException(status_code=404, detail="Project not found")
    return details

@app.post("/api/projects/{proj_id}/literature")
def add_literature(proj_id: str, req: AddLiteratureReq):
    try:
        lit_meta = project_mgr.add_literature_to_project(proj_id, req.paper_filename)
        summary_data = rag_engine.generate_one_page_summary(
            paper_filename=req.paper_filename,
            proj_id=proj_id,
            force_refresh=True
        )
        return {"literature": lit_meta, "summary": summary_data}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/projects/{proj_id}/import_url")
def import_url_literature(proj_id: str, req: ImportUrlReq):
    try:
        dl_res = paper_downloader.download_from_url(req.url)
        filename = dl_res["filename"]
        lit_meta = project_mgr.add_literature_to_project(proj_id, filename)

        summary_data = rag_engine.generate_one_page_summary(
            paper_filename=filename,
            proj_id=proj_id,
            model_name=req.model_name or "local_qwen2.5_32b",
            api_key=req.api_key,
            nvidia_api_key=req.nvidia_api_key,
            force_refresh=True
        )

        return {
            "status": "success",
            "filename": filename,
            "literature": lit_meta,
            "summary": summary_data
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Import failed: {str(e)}")

@app.get("/api/papers")
def list_papers():
    papers = []
    if os.path.exists(PAPERS_DIR):
        for f in os.listdir(PAPERS_DIR):
            if f.endswith(".pdf"):
                papers.append({"filename": f, "path": os.path.join(PAPERS_DIR, f)})
    return papers

@app.get("/api/repos")
def list_repos():
    repos = []
    if os.path.exists(REPOS_DIR):
        for r in os.listdir(REPOS_DIR):
            repo_path = os.path.join(REPOS_DIR, r)
            if os.path.isdir(repo_path):
                repos.append({"name": r, "path": repo_path})
    return repos

@app.get("/api/notebooklm/models")
def list_models():
    return [
        {"id": "local_qwen2.5_32b", "name": "🤖 Local Qwen2.5-32B (32GB Sweet Spot)", "type": "local"},
        {"id": "local_deepseek_r1_32b", "name": "🧠 Local DeepSeek-R1-Distill-32B (Reasoning)", "type": "local"},
        {"id": "gemini-2.5-flash", "name": "✨ Google Gemini 2.5 Flash API (Recommended)", "type": "cloud"},
        {"id": "gemini-2.5-pro", "name": "🌟 Google Gemini 2.5 Pro API (Deep Reasoning)", "type": "cloud"},
        {"id": "gemini-1.5-pro", "name": "⚡ Google Gemini 1.5 Pro API", "type": "cloud"}
    ]

@app.post("/api/notebooklm/ocr_figures")
def get_ocr_figures(req: OCRFiguresReq):
    try:
        items = vision_indexer.index_figures_and_tables(req.paper_filename, req.nvidia_api_key)
        return {"paper_filename": req.paper_filename, "items": items}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/notebooklm/query")
def notebooklm_query(req: NotebookLMQueryReq):
    try:
        return rag_engine.query_paper(req.paper_filename, req.query, req.model_name, req.api_key)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/notebooklm/summary")
def notebooklm_summary(req: NotebookLMSummaryReq):
    try:
        return rag_engine.generate_one_page_summary(
            paper_filename=req.paper_filename,
            proj_id=req.proj_id or "ai_agent_research",
            model_name=req.model_name or "local_qwen2.5_32b",
            api_key=req.api_key,
            nvidia_api_key=req.nvidia_api_key,
            force_refresh=req.force_refresh or False
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/notebooklm/summary/{proj_id}/{lit_id}")
def get_cached_summary(proj_id: str, lit_id: str):
    cached = project_mgr.get_saved_summary(proj_id, lit_id)
    if not cached:
        return {"cached": False}
    return cached

@app.post("/api/notebooklm/pin")
def pin_note(req: PinNoteReq):
    try:
        return project_mgr.pin_note(req.proj_id, req.lit_id, req.question, req.answer)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/reproduce")
def reproduce_paper(req: ReproduceReq):
    try:
        return reproduction_engine.reproduce_and_wrap_api(req.paper_filename)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/")
def index():
    return FileResponse(os.path.join(STATIC_DIR, "index.html"))

if __name__ == "__main__":
    import uvicorn
    import socket

    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    port = int(os.getenv("PORT", 8000))
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    is_in_use = sock.connect_ex(('127.0.0.1', port)) == 0
    sock.close()

    if is_in_use:
        print(f"[NOTICE] Port {port} is in use, switching to fallback port {port + 1}...")
        port = port + 1

    print(f"Starting AI for Research Server on http://127.0.0.1:{port}")
    uvicorn.run("server:app", host="127.0.0.1", port=port, reload=False)
