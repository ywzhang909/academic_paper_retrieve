"""Paper Acquisition Skills - arXiv Data Source.

arXiv is a free distribution service and an open-access archive for scholarly papers
in the fields of physics, mathematics, computer science, and more.
This module provides integration with the arXiv API.

API Documentation: https://arxiv.org/help/api
Rate Limit: 1 request/3 seconds (recommended)
"""

from __future__ import annotations

import re
from typing import Any

from paper_acquisition_skills.datasources.base import (
    BaseDataSource,
    DataSourceCapability,
    DataSourceResult,
    DataSourceRegistry,
)


class ArxivDataSource(BaseDataSource):
    """arXiv data source implementation.

    Provides access to:
    - Paper metadata
    - PDF download
    - Search
    """

    name = "arxiv"
    base_url = "http://export.arxiv.org/api/query"
    capabilities = [
        DataSourceCapability.METADATA,
        DataSourceCapability.FULLTEXT,
    ]
    rate_limit = 20  # requests per minute (1 request per 3 seconds)

    def __init__(self) -> None:
        """Initialize arXiv data source."""
        super().__init__()

    async def get_metadata(self, identifier: str) -> DataSourceResult[dict]:
        """Get paper metadata from arXiv.

        Args:
            identifier: arXiv ID (e.g., "2301.12345" or "cs/0703001")

        Returns:
            DataSourceResult containing paper metadata
        """
        # Normalize arXiv ID
        arxiv_id = self._normalize_arxiv_id(identifier)

        try:
            response = await self._request(
                "GET",
                self.base_url,
                params={
                    "id_list": arxiv_id,
                },
            )
            data = response.text
            papers = self._parse_atom_response(data)
            if papers:
                return DataSourceResult.ok(papers[0], self.name)
            return DataSourceResult.err(f"Paper not found: {identifier}", self.name)
        except Exception as e:
            return DataSourceResult.err(str(e), self.name)

    async def get_references(self, doi: str) -> DataSourceResult[list[dict]]:
        """Get references - not supported by arXiv.

        Args:
            doi: Paper DOI

        Returns:
            Error result
        """
        return DataSourceResult.err("Not supported", self.name)

    async def get_citations(self, doi: str) -> DataSourceResult[list[dict]]:
        """Get citations - not supported by arXiv.

        Args:
            doi: Paper DOI

        Returns:
            Error result
        """
        return DataSourceResult.err("Not supported", self.name)

    async def search(
        self,
        query: str,
        filters: dict[str, Any] | None = None,
        limit: int = 20,
        **kwargs: Any,
    ) -> DataSourceResult[list[dict]]:
        """Search for papers using arXiv.

        Args:
            query: Search query
            filters: Optional filters (year, category, etc.)
            limit: Maximum results
            **kwargs: Additional parameters

        Returns:
            DataSourceResult containing list of papers
        """
        params: dict[str, Any] = {
            "search_query": f"all:{query}",
            "start": kwargs.get("start", 0),
            "max_results": min(limit, 2000),
            "sortBy": kwargs.get("sortBy", "relevance"),
            "sortOrder": kwargs.get("sortOrder", "descending"),
        }

        # Add filters
        if filters:
            query_parts = []

            if cat := filters.get("category"):
                query_parts.append(f"cat:{cat}")

            if year := filters.get("year"):
                query_parts.append(f"submittedDate:[{year}0101 TO {year}1231]")

            if author := filters.get("author"):
                query_parts.append(f"au:{author}")

            if title := filters.get("title"):
                query_parts.append(f"ti:{title}")

            if query_parts:
                params["search_query"] = " AND ".join(query_parts)

        try:
            response = await self._request(
                "GET",
                self.base_url,
                params=params,
            )
            data = response.text
            papers = self._parse_atom_response(data)
            return DataSourceResult.ok(papers, self.name)
        except Exception as e:
            return DataSourceResult.err(str(e), self.name)

    async def get_pdf_url(self, identifier: str) -> DataSourceResult[str]:
        """Get PDF download URL for a paper.

        Args:
            identifier: arXiv ID

        Returns:
            DataSourceResult containing PDF URL
        """
        arxiv_id = self._normalize_arxiv_id(identifier)

        # arXiv PDF URL format
        pdf_url = f"https://arxiv.org/pdf/{arxiv_id}.pdf"
        return DataSourceResult.ok(pdf_url, self.name)

    # ============================================================
    # Helper methods
    # ============================================================

    def _normalize_arxiv_id(self, identifier: str) -> str:
        """Normalize arXiv ID."""
        identifier = identifier.strip()

        # Remove arXiv: prefix
        if identifier.lower().startswith("arxiv:"):
            identifier = identifier[6:]

        # Old format (category/YYMMNNN)
        if "/" in identifier:
            return identifier

        # New format (YYMM.NNNNN)
        return identifier

    def _parse_atom_response(self, xml_data: str) -> list[dict]:
        """Parse arXiv Atom response."""
        import xml.etree.ElementTree as ET

        papers = []

        try:
            # Register namespaces
            ns = {
                "atom": "http://www.w3.org/2005/Atom",
                "arxiv": "http://arxiv.org/schemas/atom",
            }

            # Parse XML
            root = ET.fromstring(xml_data)

            for entry in root.findall("atom:entry", ns):
                paper = {
                    "id": self._extract_text(entry, "atom:id", ns),
                    "arxiv_id": self._extract_text(entry, "arxiv:id", ns),
                    "title": self._clean_text(self._extract_text(entry, "atom:title", ns)),
                    "abstract": self._clean_text(
                        self._extract_text(entry, "atom:summary", ns)
                    ),
                    "authors": [
                        {"name": author.text}
                        for author in entry.findall("atom:author", ns)
                    ],
                    "published": self._extract_text(entry, "atom:published", ns),
                    "updated": self._extract_text(entry, "atom:updated", ns),
                    "comment": self._extract_text(entry, "arxiv:comment", ns),
                    "journal_ref": self._extract_text(entry, "arxiv:journal_ref", ns),
                    "doi": self._extract_text(entry, "arxiv:doi", ns),
                    "primary_category": self._extract_text(
                        entry, "arxiv:primary_category", ns
                    ),
                    "categories": [
                        cat.get("term")
                        for cat in entry.findall("atom:category", ns)
                    ],
                    "pdf_url": self._extract_text(entry, "arxiv:pdf", ns),
                    "html_url": self._extract_text(entry, "atom:id", ns),
                }
                papers.append(paper)

        except ET.ParseError as e:
            raise ValueError(f"Failed to parse arXiv response: {e}")

        return papers

    def _extract_text(self, element: ET.Element, path: str, ns: dict) -> str | None:
        """Extract text from XML element."""
        el = element.find(path, ns)
        return el.text if el is not None else None

    def _clean_text(self, text: str | None) -> str | None:
        """Clean whitespace from text."""
        if text is None:
            return None
        # Replace multiple whitespace with single space
        return re.sub(r"\s+", " ", text).strip()


# Register the data source
DataSourceRegistry.register("arxiv", ArxivDataSource, enabled=True)
