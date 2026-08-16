import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPOS_DIR = os.path.join(BASE_DIR, "repos")
PAPERS_DIR = os.path.join(BASE_DIR, "papers")
PROJECTS_DIR = os.path.join(BASE_DIR, "projects")
STATIC_DIR = os.path.join(BASE_DIR, "static")

os.makedirs(REPOS_DIR, exist_ok=True)
os.makedirs(PAPERS_DIR, exist_ok=True)
os.makedirs(PROJECTS_DIR, exist_ok=True)
os.makedirs(STATIC_DIR, exist_ok=True)

# Auto-load D:\code\AI_research\.env environment variables with smart key detection
env_file = os.path.join(BASE_DIR, ".env")
if os.path.exists(env_file):
    try:
        with open(env_file, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                if "=" in line:
                    k, v = line.split("=", 1)
                    os.environ[k.strip()] = v.strip().strip("'\"")
                elif line.startswith("nvapi-"):
                    os.environ["NVIDIA_API_KEY"] = line.strip()
                    print("[ENV AUTO-DETECT] Found NVIDIA API Key in .env!")
                elif line.startswith("AIzaSy"):
                    os.environ["GEMINI_API_KEY"] = line.strip()
                    print("[ENV AUTO-DETECT] Found Gemini API Key in .env!")

        print(f"[ENV AUTO-LOADED] Active NVIDIA_API_KEY: {'Set' if os.getenv('NVIDIA_API_KEY') else 'Not Set'}")
        print(f"[ENV AUTO-LOADED] Active GEMINI_API_KEY: {'Set' if os.getenv('GEMINI_API_KEY') else 'Not Set'}")
    except Exception as e:
        print(f"[ENV NOTICE] Error loading .env: {e}")

# Default LLM settings (Local 32GB RAM model or Cloud API)
DEFAULT_MODEL = "Qwen2.5-32B-Instruct"
OLLAMA_ENDPOINT = "http://localhost:11434"
