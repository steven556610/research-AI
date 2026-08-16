import os
import re
import urllib.request
from typing import Dict, Any
from config import PAPERS_DIR

class PaperDownloader:
    """Downloads research paper PDFs from arXiv or direct PDF URLs."""

    def __init__(self, papers_dir: str = PAPERS_DIR):
        self.papers_dir = papers_dir
        os.makedirs(self.papers_dir, exist_ok=True)

    def download_from_url(self, url: str) -> Dict[str, Any]:
        url = url.strip()
        pdf_url = url

        # Convert arXiv abs URL to pdf URL if needed
        if "arxiv.org/abs/" in url:
            pdf_url = url.replace("arxiv.org/abs/", "arxiv.org/pdf/")
            if not pdf_url.endswith(".pdf"):
                pdf_url += ".pdf"
        elif "arxiv.org/pdf/" in url and not url.endswith(".pdf"):
            pdf_url += ".pdf"

        # Determine filename
        arxiv_match = re.search(r'(\d{4}\.\d{4,5})', pdf_url)
        if arxiv_match:
            filename = f"arXiv_{arxiv_match.group(1)}.pdf"
        else:
            clean_name = os.path.basename(pdf_url.split("?")[0])
            if not clean_name.endswith(".pdf"):
                clean_name += ".pdf"
            filename = clean_name or "downloaded_paper.pdf"

        target_path = os.path.join(self.papers_dir, filename)

        # Download PDF
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
        req = urllib.request.Request(pdf_url, headers=headers)
        
        print(f"[DOWNLOADING] Fetching paper from {pdf_url} to {target_path}...")
        with urllib.request.urlopen(req, timeout=30) as resp, open(target_path, 'wb') as f:
            f.write(resp.read())

        print(f"[SUCCESS] Downloaded {filename} successfully.")
        return {
            "filename": filename,
            "target_path": target_path,
            "source_url": url,
            "pdf_url": pdf_url
        }

if __name__ == "__main__":
    dl = PaperDownloader()
    res = dl.download_from_url("https://arxiv.org/abs/2408.06292")
    print("Downloaded:", res["filename"])
