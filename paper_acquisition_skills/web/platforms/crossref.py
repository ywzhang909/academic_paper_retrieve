"""CrossRef search platform adapter."""

from datetime import datetime
from typing import Any

import requests

from paper_acquisition_skills.web.models import Paper
from paper_acquisition_skills.web.platforms.base import SearchPlatform


class CrossRefSearcher(SearchPlatform):
    """CrossRef paper search implementation."""

    name = "CrossRef"
    icon = "📚"
    BASE_URL = "https://api.crossref.org"

    USER_AGENT = "paper-acquisition-skills-web/0.1.0 (https://github.com/academic-platform/paper-acquisition-skills; mailto:paper-search@example.org)"

    def __init__(self) -> None:
        self.session = requests.Session()
        self.session.headers.update(
            {
                "User-Agent": self.USER_AGENT,
                "Accept": "application/json",
            }
        )

    def search(self, query: str, max_results: int = 10, **kwargs: Any) -> list[Paper]:
        """Search CrossRef for papers."""
        try:
            params = {
                "query": query,
                "rows": min(max_results, 1000),
                "sort": kwargs.get("sort", "relevance"),
                "order": kwargs.get("order", "desc"),
                "mailto": "paper-search@example.org",
            }

            if "filter" in kwargs:
                params["filter"] = kwargs["filter"]

            url = f"{self.BASE_URL}/works"
            response = self.session.get(url, params=params, timeout=30)

            if response.status_code == 429:
                import time

                time.sleep(2)
                response = self.session.get(url, params=params, timeout=30)

            response.raise_for_status()
            data = response.json()

            papers = []
            items = data.get("message", {}).get("items", [])

            for item in items:
                try:
                    paper = self._parse_crossref_item(item)
                    if paper:
                        papers.append(paper)
                except Exception:
                    continue

            return papers

        except Exception as e:
            print(f"Error searching CrossRef: {e}")
            return []

    def _parse_crossref_item(self, item: dict) -> Paper | None:
        """Parse CrossRef API item into Paper object."""
        try:
            doi = item.get("DOI", "")
            title = self._extract_title(item)
            authors = self._extract_authors(item)
            abstract = item.get("abstract", "")

            published_date = self._extract_date(item, "published")
            if not published_date:
                published_date = self._extract_date(item, "issued")
            if not published_date:
                published_date = self._extract_date(item, "created")
            if not published_date:
                published_date = datetime(1970, 1, 1)

            url = item.get("URL", f"https://doi.org/{doi}" if doi else "")
            pdf_url = self._extract_pdf_url(item)

            container_title = self._extract_container_title(item)
            publisher = item.get("publisher", "")
            categories = [item.get("type", "")]

            subjects = item.get("subject", [])
            keywords = subjects if isinstance(subjects, list) else []

            return Paper(
                paper_id=doi,
                title=title,
                authors=authors,
                abstract=abstract,
                doi=doi,
                published_date=published_date,
                pdf_url=pdf_url,
                url=url,
                source="crossref",
                categories=categories,
                keywords=keywords,
                citations=item.get("is-referenced-by-count", 0),
                extra={
                    "publisher": publisher,
                    "container_title": container_title,
                    "volume": item.get("volume", ""),
                    "issue": item.get("issue", ""),
                    "page": item.get("page", ""),
                },
            )

        except Exception:
            return None

    def _extract_title(self, item: dict) -> str:
        """Extract title from CrossRef item."""
        titles = item.get("title", [])
        if isinstance(titles, list) and titles:
            return titles[0]
        return str(titles) if titles else ""

    def _extract_authors(self, item: dict) -> list[str]:
        """Extract author names from CrossRef item."""
        authors = []
        author_list = item.get("author", [])

        for author in author_list:
            if isinstance(author, dict):
                given = author.get("given", "")
                family = author.get("family", "")
                if given and family:
                    authors.append(f"{given} {family}")
                elif family:
                    authors.append(family)
                elif given:
                    authors.append(given)

        return authors

    def _extract_date(self, item: dict, date_field: str) -> datetime | None:
        """Extract date from CrossRef item."""
        date_info = item.get(date_field, {})
        if not date_info:
            return None

        date_parts = date_info.get("date-parts", [])
        if not date_parts or not date_parts[0]:
            return None

        parts = date_parts[0]
        try:
            year = parts[0] if len(parts) > 0 else 1970
            month = parts[1] if len(parts) > 1 else 1
            day = parts[2] if len(parts) > 2 else 1
            return datetime(year, month, day)
        except (ValueError, IndexError):
            return None

    def _extract_container_title(self, item: dict) -> str:
        """Extract container title from CrossRef item."""
        container_titles = item.get("container-title", [])
        if isinstance(container_titles, list) and container_titles:
            return container_titles[0]
        return str(container_titles) if container_titles else ""

    def _extract_pdf_url(self, item: dict) -> str:
        """Extract PDF URL from CrossRef item."""
        resource = item.get("resource", {})
        if resource:
            primary = resource.get("primary", {})
            if primary and primary.get("URL", "").endswith(".pdf"):
                return primary["URL"]

        links = item.get("link", [])
        for link in links:
            if isinstance(link, dict):
                content_type = link.get("content-type", "")
                if "pdf" in content_type.lower():
                    return link.get("URL", "")

        return ""

    def download_pdf(self, paper_id: str, save_path: str = "./downloads") -> str:
        """CrossRef doesn't provide direct PDF downloads."""
        return "CrossRef does not provide direct PDF downloads. Please use the DOI to access the publisher's website."

    def read_paper(self, paper_id: str, save_path: str = "./downloads") -> str:
        """CrossRef papers cannot be read directly."""
        return "CrossRef papers cannot be read directly. Only metadata and abstracts are available."

    def get_paper_by_doi(self, doi: str) -> Paper | None:
        """Get paper by DOI."""
        try:
            url = f"{self.BASE_URL}/works/{doi}"
            params = {"mailto": "paper-search@example.org"}

            response = self.session.get(url, params=params, timeout=30)
            response.raise_for_status()
            data = response.json()

            item = data.get("message", {})
            return self._parse_crossref_item(item)

        except Exception:
            return None
