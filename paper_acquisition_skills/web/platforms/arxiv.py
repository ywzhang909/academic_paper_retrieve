"""arXiv search platform adapter."""

import os
from datetime import datetime
from typing import Any

import feedparser
import requests
from PyPDF2 import PdfReader

from paper_acquisition_skills.web.models import Paper
from paper_acquisition_skills.web.platforms.base import SearchPlatform


class ArxivSearcher(SearchPlatform):
    """arXiv paper search implementation."""

    name = "arXiv"
    icon = "📄"
    BASE_URL = "http://export.arxiv.org/api/query"

    def search(self, query: str, max_results: int = 10, **kwargs: Any) -> list[Paper]:
        """Search arXiv for papers."""
        params = {
            "search_query": query,
            "max_results": max_results,
            "sortBy": "submittedDate",
            "sortOrder": "descending",
        }
        response = requests.get(self.BASE_URL, params=params, timeout=30)
        feed = feedparser.parse(response.content)

        papers = []
        for entry in feed.entries:
            try:
                authors = [author.name for author in entry.authors]
                published = datetime.strptime(entry.published, "%Y-%m-%dT%H:%M:%SZ")
                updated = datetime.strptime(entry.updated, "%Y-%m-%dT%H:%M:%SZ")
                pdf_url = next(
                    (link.href for link in entry.links if link.type == "application/pdf"),
                    "",
                )
                papers.append(
                    Paper(
                        paper_id=entry.id.split("/")[-1],
                        title=entry.title.replace("\n", " ").strip(),
                        authors=authors,
                        abstract=entry.summary.replace("\n", " ").strip(),
                        url=entry.id,
                        pdf_url=pdf_url,
                        published_date=published,
                        updated_date=updated,
                        source="arxiv",
                        categories=[tag.term for tag in entry.tags],
                        keywords=[],
                        doi=entry.get("doi", ""),
                    )
                )
            except Exception as e:
                print(f"Error parsing arXiv entry: {e}")
        return papers

    def download_pdf(self, paper_id: str, save_path: str = "./downloads") -> str:
        """Download PDF from arXiv."""
        pdf_url = f"https://arxiv.org/pdf/{paper_id}.pdf"
        os.makedirs(save_path, exist_ok=True)
        response = requests.get(pdf_url, timeout=60)
        response.raise_for_status()

        output_file = os.path.join(save_path, f"{paper_id}.pdf")
        with open(output_file, "wb") as f:
            f.write(response.content)
        return output_file

    def read_paper(self, paper_id: str, save_path: str = "./downloads") -> str:
        """Read and extract text from arXiv paper PDF."""
        pdf_path = os.path.join(save_path, f"{paper_id}.pdf")
        if not os.path.exists(pdf_path):
            pdf_path = self.download_pdf(paper_id, save_path)

        try:
            reader = PdfReader(pdf_path)
            text = ""
            for page in reader.pages:
                text += page.extract_text() + "\n"
            return text.strip()
        except Exception as e:
            return f"Error reading PDF: {e}"
