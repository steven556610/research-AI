import os
import re
from pypdf import PdfReader
from typing import Dict, Any, List

class PaperParser:
    """Parses PDF research papers into structured sections and Markdown text."""

    def __init__(self, pdf_path: str):
        self.pdf_path = pdf_path
        self.filename = os.path.basename(pdf_path)

    def parse(self) -> Dict[str, Any]:
        if not os.path.exists(self.pdf_path):
            raise FileNotFoundError(f"Paper PDF not found at {self.pdf_path}")

        reader = PdfReader(self.pdf_path)
        num_pages = len(reader.pages)
        pages_text: List[Dict[str, Any]] = []
        full_text_list: List[str] = []

        for i, page in enumerate(reader.pages):
            text = page.extract_text() or ""
            pages_text.append({"page_number": i + 1, "text": text})
            full_text_list.append(f"--- Page {i + 1} ---\n{text}")

        full_text = "\n\n".join(full_text_list)

        # Extract title (heuristic from first lines of page 1)
        first_page_lines = pages_text[0]["text"].split("\n") if pages_text else []
        title = self.filename.replace(".pdf", "")
        for line in first_page_lines:
            line_str = line.strip()
            if len(line_str) > 10 and not line_str.startswith("http") and "arXiv" not in line_str:
                title = line_str
                break

        # Extract sections
        sections = self._extract_sections(full_text)

        return {
            "filename": self.filename,
            "title": title,
            "num_pages": num_pages,
            "sections": sections,
            "pages": pages_text,
            "full_text": full_text
        }

    def _extract_sections(self, text: str) -> Dict[str, str]:
        section_names = ["Abstract", "Introduction", "Related Work", "Methodology", "Methods", "Experiments", "Results", "Discussion", "Conclusion", "References"]
        sections: Dict[str, str] = {}
        
        # Simple section extraction
        current_section = "Abstract"
        current_lines: List[str] = []

        for line in text.split("\n"):
            line_clean = line.strip()
            matched_sec = None
            for sec in section_names:
                if re.match(fr'^(?:\d+\.?\s*)?{sec}$', line_clean, re.IGNORECASE):
                    matched_sec = sec
                    break
            
            if matched_sec:
                if current_lines:
                    sections[current_section] = "\n".join(current_lines).strip()
                current_section = matched_sec
                current_lines = []
            else:
                current_lines.append(line)

        if current_lines:
            sections[current_section] = "\n".join(current_lines).strip()

        return sections

if __name__ == "__main__":
    import sys
    test_pdf = os.path.join(os.path.dirname(os.path.dirname(__file__)), "papers", "ReAct_2210.03629.pdf")
    if os.path.exists(test_pdf):
        parser = PaperParser(test_pdf)
        res = parser.parse()
        print(f"Parsed {res['title']} ({res['num_pages']} pages, {len(res['sections'])} sections)")
