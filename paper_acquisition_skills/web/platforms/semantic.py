"""Semantic Scholar search platform adapter."""

import os
import random
import re
import time
from datetime import datetime
from typing import Any

import requests
from PyPDF2 import PdfReader

from paper_acquisition_skills.web.models import Paper
from paper_acquisition_skills.web.platforms.base import SearchPlatform


class SemanticSearcher(SearchPlatform):
    """Semantic Scholar paper search implementation."""

    name = "Semantic Scholar"
    icon = "🎓"
    SEMANTIC_SEARCH_URL = "https://api.semanticscholar.org/graph/v1/paper/search"
    SEMANTIC_BASE_URL = "https://api.semanticscholar.org/graph/v1"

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

    def _get_api_key(self) -> str | None:
        """Get Semantic Scholar API key from environment."""
        api_key = os.getenv("SEMANTIC_SCHOLAR_API_KEY")
        if not api_key or api_key.strip() == "":
            return None
        return api_key.strip()

    def _request_api(self, path: str, params: dict) -> requests.Response:
        """Make request to Semantic Scholar API with retry logic."""
        max_retries = 3
        retry_delay = 2

        for attempt in range(max_retries):
            try:
                api_key = self._get_api_key()
                headers = {"x-api-key": api_key} if api_key else {}
                url = f"{self.SEMANTIC_BASE_URL}/{path}"
                response = self.session.get(url, params=params, headers=headers, timeout=30)

                if response.status_code == 429:
                    if attempt < max_retries - 1:
                        wait_time = retry_delay * (2**attempt)
                        time.sleep(wait_time)
                        continue
                    raise Exception("Rate limited after 3 attempts")

                response.raise_for_status()
                return response

            except Exception as e:
                if attempt < max_retries - 1:
                    wait_time = retry_delay * (2**attempt)
                    time.sleep(wait_time)
                    continue
                raise e

        raise Exception("Max retries exceeded")

    def _parse_date(self, date_str: str) -> datetime | None:
        """Parse date from Semantic Scholar format."""
        try:
            return datetime.strptime(date_str.strip(), "%Y-%m-%d")
        except ValueError:
            return None

    def _extract_url_from_disclaimer(self, disclaimer: str) -> str:
        """Extract URL from disclaimer text."""
        url_patterns = [
            r"https?://[^\s,)]+",
            r"https?://arxiv\.org/abs/[^\s,)]+",
            r"https?://[^\s,)]*\.pdf",
        ]

        all_urls = []
        for pattern in url_patterns:
            matches = re.findall(pattern, disclaimer)
            all_urls.extend(matches)

        if not all_urls:
            return ""

        doi_urls = [url for url in all_urls if "doi.org" in url]
        if doi_urls:
            return doi_urls[0]

        non_unpaywall_urls = [url for url in all_urls if "unpaywall.org" not in url]
        if non_unpaywall_urls:
            url = non_unpaywall_urls[0]
            if "arxiv.org/abs/" in url:
                return url.replace("/abs/", "/pdf/")
            return url

        if all_urls:
            url = all_urls[0]
            if "arxiv.org/abs/" in url:
                return url.replace("/abs/", "/pdf/")
            return url

        return ""

    def _parse_paper(self, item: dict) -> Paper | None:
        """Parse paper from Semantic Scholar response."""
        try:
            authors = [author["name"] for author in item.get("authors", [])]
            published_date = self._parse_date(item.get("publicationDate", ""))

            pdf_url = ""
            if item.get("openAccessPdf"):
                open_access_pdf = item["openAccessPdf"]
                if open_access_pdf.get("url"):
                    pdf_url = open_access_pdf["url"]
                elif open_access_pdf.get("disclaimer"):
                    pdf_url = self._extract_url_from_disclaimer(
                        open_access_pdf["disclaimer"]
                    )

            doi = ""
            if item.get("externalIds") and item["externalIds"].get("DOI"):
                doi = item["externalIds"]["DOI"]

            categories = item.get("fieldsOfStudy", []) or []

            return Paper(
                paper_id=item["paperId"],
                title=item.get("title", ""),
                authors=authors,
                abstract=item.get("abstract", ""),
                url=item.get("url", ""),
                pdf_url=pdf_url,
                published_date=published_date,
                source="semantic",
                categories=categories,
                doi=doi,
                citations=item.get("citationCount", 0),
            )
        except Exception:
            return None

    def search(self, query: str, max_results: int = 10, **kwargs: Any) -> list[Paper]:
        """Search Semantic Scholar for papers."""
        year = kwargs.get("year")
        papers = []

        try:
            fields = [
                "title",
                "abstract",
                "year",
                "citationCount",
                "authors",
                "url",
                "publicationDate",
                "externalIds",
                "fieldsOfStudy",
            ]
            params = {
                "query": query,
                "limit": max_results,
                "fields": ",".join(fields),
            }
            if year:
                params["year"] = year

            response = self._request_api("paper/search", params)
            data = response.json()
            results = data.get("data", [])

            for item in results:
                if len(papers) >= max_results:
                    break
                paper = self._parse_paper(item)
                if paper:
                    papers.append(paper)

        except Exception as e:
            print(f"Semantic Scholar search error: {e}")

        return papers[:max_results]

    def get_paper_details(self, paper_id: str) -> Paper | None:
        """Get detailed paper information."""
        try:
            fields = [
                "title",
                "abstract",
                "year",
                "citationCount",
                "authors",
                "url",
                "publicationDate",
                "externalIds",
                "fieldsOfStudy",
            ]
            params = {"fields": ",".join(fields)}

            response = self._request_api(f"paper/{paper_id}", params)
            item = response.json()
            return self._parse_paper(item)
        except Exception:
            return None

    def download_pdf(self, paper_id: str, save_path: str = "./downloads") -> str:
        """Download PDF from Semantic Scholar."""
        try:
            paper = self.get_paper_details(paper_id)
            if not paper or not paper.pdf_url:
                return f"Could not find PDF URL for paper {paper_id}"

            pdf_response = requests.get(paper.pdf_url, timeout=60)
            pdf_response.raise_for_status()

            os.makedirs(save_path, exist_ok=True)
            filename = f"semantic_{paper_id.replace('/', '_')}.pdf"
            pdf_path = os.path.join(save_path, filename)

            with open(pdf_path, "wb") as f:
                f.write(pdf_response.content)
            return pdf_path
        except Exception as e:
            return f"Error downloading PDF: {e}"

    def read_paper(self, paper_id: str, save_path: str = "./downloads") -> str:
        """Download and extract text from Semantic Scholar paper PDF."""
        try:
            paper = self.get_paper_details(paper_id)
            if not paper or not paper.pdf_url:
                return f"Could not find PDF URL for paper {paper_id}"

            pdf_response = requests.get(paper.pdf_url, timeout=60)
            pdf_response.raise_for_status()

            os.makedirs(save_path, exist_ok=True)
            filename = f"semantic_{paper_id.replace('/', '_')}.pdf"
            pdf_path = os.path.join(save_path, filename)

            with open(pdf_path, "wb") as f:
                f.write(pdf_response.content)

            reader = PdfReader(pdf_path)
            text = ""
            for page in reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"

            if not text.strip():
                return f"PDF downloaded to {pdf_path}, but unable to extract text"

            return text.strip()
        except Exception as e:
            return f"Error reading paper: {e}"
