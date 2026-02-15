"""IACR ePrint search platform adapter."""

import os
import random
from datetime import datetime
from typing import Any

import requests
from bs4 import BeautifulSoup
from PyPDF2 import PdfReader

from paper_acquisition_skills.web.models import Paper
from paper_acquisition_skills.web.platforms.base import SearchPlatform


class IACRSearcher(SearchPlatform):
    """IACR ePrint Archive paper search implementation."""

    name = "IACR ePrint"
    icon = "🔐"
    IACR_SEARCH_URL = "https://eprint.iacr.org/search"
    IACR_BASE_URL = "https://eprint.iacr.org"

    BROWSERS = [
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)",
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36",
    ]

    def __init__(self) -> None:
        self.session = requests.Session()
        self.session.headers.update(
            {
                "User-Agent": random.choice(self.BROWSERS),
                "Accept": "text/html,application/xhtml+xml",
                "Accept-Language": "en-US,en;q=0.9",
            }
        )

    def _parse_date(self, date_str: str) -> datetime | None:
        """Parse date from IACR format."""
        try:
            return datetime.strptime(date_str.strip(), "%Y-%m-%d")
        except ValueError:
            return None

    def search(self, query: str, max_results: int = 10, **kwargs: Any) -> list[Paper]:
        """Search IACR ePrint for papers."""
        fetch_details = kwargs.get("fetch_details", True)
        papers = []

        try:
            params = {"q": query}
            response = self.session.get(self.IACR_SEARCH_URL, params=params, timeout=30)

            if response.status_code != 200:
                return papers

            soup = BeautifulSoup(response.text, "html.parser")
            results = soup.find_all("div", class_="mb-4")

            for item in results:
                if len(papers) >= max_results:
                    break

                paper = self._parse_paper(item, fetch_details=fetch_details)
                if paper:
                    papers.append(paper)

        except Exception as e:
            print(f"IACR search error: {e}")

        return papers[:max_results]

    def _parse_paper(self, item, fetch_details: bool = True) -> Paper | None:
        """Parse paper from IACR search result."""
        try:
            header_div = item.find("div", class_="d-flex")
            if not header_div:
                return None

            paper_link = header_div.find("a", class_="paperlink")
            if not paper_link:
                return None

            paper_id = paper_link.get_text(strip=True)

            if fetch_details:
                detailed_paper = self.get_paper_details(paper_id)
                if detailed_paper:
                    return detailed_paper

            paper_url = self.IACR_BASE_URL + paper_link["href"]
            pdf_link = header_div.find("a", href=True, string="(PDF)")
            pdf_url = self.IACR_BASE_URL + pdf_link["href"] if pdf_link else ""

            last_updated_elem = header_div.find("small", class_="ms-auto")
            updated_date = None
            if last_updated_elem:
                date_text = last_updated_elem.get_text(strip=True)
                if "Last updated:" in date_text:
                    date_str = date_text.replace("Last updated:", "").strip()
                    updated_date = self._parse_date(date_str)

            content_div = item.find("div", class_="ms-md-4")
            if not content_div:
                return None

            title_elem = content_div.find("strong")
            title = title_elem.get_text(strip=True) if title_elem else ""

            authors_elem = content_div.find("span", class_="fst-italic")
            authors = []
            if authors_elem:
                authors_text = authors_elem.get_text(strip=True)
                authors = [author.strip() for author in authors_text.split(",")]

            category_elem = content_div.find("small", class_="badge")
            categories = []
            if category_elem:
                categories = [category_elem.get_text(strip=True)]

            abstract_elem = content_div.find("p", class_="search-abstract")
            abstract = abstract_elem.get_text(strip=True) if abstract_elem else ""

            published_date = updated_date if updated_date else datetime(1900, 1, 1)

            return Paper(
                paper_id=paper_id,
                title=title,
                authors=authors,
                abstract=abstract,
                url=paper_url,
                pdf_url=pdf_url,
                published_date=published_date,
                updated_date=updated_date,
                source="iacr",
                categories=categories,
                keywords=[],
                doi="",
                citations=0,
            )

        except Exception:
            return None

    def get_paper_details(self, paper_id: str) -> Paper | None:
        """Get detailed paper information."""
        try:
            if paper_id.startswith("http"):
                paper_url = paper_id
                parts = paper_url.split("/")
                if len(parts) >= 2:
                    paper_id = f"{parts[-2]}/{parts[-1]}"
            else:
                paper_url = f"{self.IACR_BASE_URL}/{paper_id}"

            response = self.session.get(paper_url, timeout=30)
            if response.status_code != 200:
                return None

            soup = BeautifulSoup(response.text, "html.parser")

            title = ""
            title_elem = soup.find("h3", class_="mb-3")
            if title_elem:
                title = title_elem.get_text(strip=True)

            authors = []
            author_elem = soup.find("p", class_="fst-italic")
            if author_elem:
                author_text = author_elem.get_text(strip=True)
                authors = [
                    author.strip()
                    for author in author_text.replace(" and ", ",").split(",")
                ]

            abstract = ""
            abstract_p = soup.find("p", style="white-space: pre-wrap;")
            if abstract_p:
                abstract = abstract_p.get_text(strip=True)

            keywords = []
            try:
                keyword_elements = soup.select("a.badge.bg-secondary.keyword")
                keywords = [elem.get_text(strip=True) for elem in keyword_elements]
            except Exception:
                pass

            last_updated = None
            page_text = soup.get_text()
            lines = page_text.split("\n")
            for i, line in enumerate(lines):
                if "History" in line and ":" not in line:
                    for j in range(i + 1, min(i + 10, len(lines))):
                        if ":" in lines[j]:
                            date_str = lines[j].split(":")[0].strip()
                            last_updated = self._parse_date(date_str)
                            break
                    break

            pdf_url = f"{self.IACR_BASE_URL}/{paper_id}.pdf"
            published_date = last_updated if last_updated else datetime.now()

            return Paper(
                paper_id=paper_id,
                title=title,
                authors=authors,
                abstract=abstract,
                url=paper_url,
                pdf_url=pdf_url,
                published_date=published_date,
                updated_date=last_updated,
                source="iacr",
                categories=[],
                keywords=keywords,
                doi="",
                citations=0,
            )

        except Exception:
            return None

    def download_pdf(self, paper_id: str, save_path: str = "./downloads") -> str:
        """Download PDF from IACR ePrint."""
        try:
            pdf_url = f"{self.IACR_BASE_URL}/{paper_id}.pdf"
            response = self.session.get(pdf_url, timeout=60)

            if response.status_code == 200:
                os.makedirs(save_path, exist_ok=True)
                filename = f"iacr_{paper_id.replace('/', '_')}.pdf"
                filepath = os.path.join(save_path, filename)
                with open(filepath, "wb") as f:
                    f.write(response.content)
                return filepath
            else:
                return f"Failed to download PDF: HTTP {response.status_code}"

        except Exception as e:
            return f"Error downloading PDF: {e}"

    def read_paper(self, paper_id: str, save_path: str = "./downloads") -> str:
        """Download and extract text from IACR paper PDF."""
        try:
            paper = self.get_paper_details(paper_id)
            if not paper or not paper.pdf_url:
                return f"Could not find PDF URL for paper {paper_id}"

            pdf_response = requests.get(paper.pdf_url, timeout=60)
            pdf_response.raise_for_status()

            os.makedirs(save_path, exist_ok=True)
            filename = f"iacr_{paper_id.replace('/', '_')}.pdf"
            pdf_path = os.path.join(save_path, filename)

            with open(pdf_path, "wb") as f:
                f.write(pdf_response.content)

            reader = PdfReader(pdf_path)
            text = ""
            for page in reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"

            return text.strip() if text.strip() else f"PDF downloaded to {pdf_path}"
        except Exception as e:
            return f"Error reading paper: {e}"
