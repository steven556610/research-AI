import os
import subprocess
import urllib.request
import sys

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPOS_DIR = os.path.join(BASE_DIR, "repos")
PAPERS_DIR = os.path.join(BASE_DIR, "papers")

os.makedirs(REPOS_DIR, exist_ok=True)
os.makedirs(PAPERS_DIR, exist_ok=True)

REPOSITORIES = [
    {"name": "AI-Scientist", "url": "https://github.com/SakanaAI/AI-Scientist.git"},
    {"name": "storm", "url": "https://github.com/stanford-oval/storm.git"},
    {"name": "paper-qa", "url": "https://github.com/Future-House/paper-qa.git"},
    {"name": "gpt-researcher", "url": "https://github.com/assafelovic/gpt-researcher.git"},
]

PAPERS = [
    {"title": "AI_Scientist_2408.06292.pdf", "url": "https://arxiv.org/pdf/2408.06292.pdf"},
    {"title": "STORM_2402.14207.pdf", "url": "https://arxiv.org/pdf/2402.14207.pdf"},
    {"title": "PaperQA_2312.07598.pdf", "url": "https://arxiv.org/pdf/2312.07598.pdf"},
    {"title": "ReAct_2210.03629.pdf", "url": "https://arxiv.org/pdf/2210.03629.pdf"},
    {"title": "MetaGPT_2308.00352.pdf", "url": "https://arxiv.org/pdf/2308.00352.pdf"},
    {"title": "AutoGen_2308.08155.pdf", "url": "https://arxiv.org/pdf/2308.08155.pdf"},
]

def clone_repositories():
    print("=== Cloning GitHub Repositories ===")
    for repo in REPOSITORIES:
        target_path = os.path.join(REPOS_DIR, repo["name"])
        if os.path.exists(target_path):
            print(f"[SKIP] {repo['name']} already exists at {target_path}")
            continue
        print(f"[CLONING] {repo['name']} from {repo['url']}...")
        try:
            subprocess.run(["git", "clone", "--depth", "1", repo["url"], target_path], check=True)
            print(f"[SUCCESS] Cloned {repo['name']}")
        except Exception as e:
            print(f"[ERROR] Failed to clone {repo['name']}: {e}")

def download_papers():
    print("\n=== Downloading Research Paper PDFs ===")
    headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
    for paper in PAPERS:
        target_path = os.path.join(PAPERS_DIR, paper["title"])
        if os.path.exists(target_path):
            print(f"[SKIP] {paper['title']} already downloaded")
            continue
        print(f"[DOWNLOADING] {paper['title']} from {paper['url']}...")
        try:
            req = urllib.request.Request(paper["url"], headers=headers)
            with urllib.request.urlopen(req) as resp, open(target_path, 'wb') as f:
                f.write(resp.read())
            print(f"[SUCCESS] Saved {paper['title']}")
        except Exception as e:
            print(f"[ERROR] Failed to download {paper['title']}: {e}")

if __name__ == "__main__":
    clone_repositories()
    download_papers()
    print("\nAll setup resources downloaded successfully!")
