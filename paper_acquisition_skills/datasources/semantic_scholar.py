"""Paper Acquisition Skills - Semantic Scholar Data Source.

Semantic Scholar is an AI-powered research tool for scientific literature.
This module provides integration with the Semantic Scholar API.

API Documentation: https://api.semanticscholar.org/api-docs/
Rate Limit: 100 requests/5 minutes (free tier with API key)
"""

from __future__ import annotations

from typing import Any

from paper_acquisition_skills.core.config import get_settings
from paper_acquisition_skills.datasources.base import (
    BaseDataSource,
    DataSourceCapability,
    DataSourceResult,
    DataSourceRegistry,
)

settings = get_settings()


class SemanticScholarDataSource(BaseDataSource):
    """Semantic Scholar data source implementation.

    Provides access to:
    - Paper metadata
    - References and citations
    - Paper embedding vectors
    - Author profiles
    """

    name = "semantic_scholar"
    base_url = "https://api.semanticscholar.org/graph/v1"
    capabilities = [
        DataSourceCapability.METADATA,
        DataSourceCapability.REFERENCES,
        DataSourceCapability.CITATIONS,
        DataSourceCapability.AUTHOR_PROFILE,
    ]
    rate_limit = 100  # requests per 5 minutes

    def __init__(self) -> None:
        """Initialize Semantic Scholar data source."""
        super().__init__()
        self._api_key = settings.semantic_scholar_api_key

    def _get_headers(self) -> dict[str, str]:
        """Get request headers."""
        headers = {"Accept": "application/json"}
        if self._api_key:
            headers["x-api-key"] = self._api_key
        return headers

    async def get_metadata(self, identifier: str) -> DataSourceResult[dict]:
        """Get paper metadata from Semantic Scholar.

        Args:
            identifier: DOI, Semantic Scholar paper ID, or arXiv ID

        Returns:
            DataSourceResult containing paper metadata
        """
        try:
            # Determine if it's a DOI or paper ID
            if identifier.startswith("10."):
                paper_id = f"DOI:{identifier}"
            elif identifier.startswith("arXiv:"):
                paper_id = identifier
            else:
                paper_id = identifier

            response = await self._request(
                "GET",
                f"/paper/{paper_id}",
                headers=self._get_headers(),
                params={
                    "fields": ",".join([
                        "paperId",
                        "title",
                        "abstract",
                        "year",
                        "venue",
                        "authors",
                        "citationCount",
                        "referenceCount",
                        "influentialCitationCount",
                        "isOpenAccess",
                        "openAccessPdf",
                        "url",
                        "doi",
                        "arxivId",
                        "journal",
                        "publicationDate",
                    ]),
                },
            )
            data = response.json()
            return DataSourceResult.ok(self._transform_paper(data), self.name)
        except Exception as e:
            return DataSourceResult.err(str(e), self.name)

    async def get_references(self, doi: str) -> DataSourceResult[list[dict]]:
        """Get references (papers cited by this paper).

        Args:
            doi: Paper DOI

        Returns:
            DataSourceResult containing list of references
        """
        try:
            # First get the paper ID
            paper_id = f"DOI:{doi}"
            response = await self._request(
                "GET",
                f"/paper/{paper_id}/references",
                headers=self._get_headers(),
                params={
                    "limit": 1000,
                    "fields": ",".join([
                        "paperId",
                        "title",
                        "year",
                        "authors",
                        "venue",
                        "citationCount",
                        "doi",
                    ]),
                },
            )
            data = response.json()
            references = [
                self._transform_paper(r.get("citingPaper", {}))
                for r in data.get("data", [])
            ]
            return DataSourceResult.ok(references, self.name)
        except Exception as e:
            return DataSourceResult.err(str(e), self.name)

    async def get_citations(self, doi: str) -> DataSourceResult[list[dict]]:
        """Get citations (papers citing this paper).

        Args:
            doi: Paper DOI

        Returns:
            DataSourceResult containing list of citations
        """
        try:
            paper_id = f"DOI:{doi}"
            response = await self._request(
                "GET",
                f"/paper/{paper_id}/citations",
                headers=self._get_headers(),
                params={
                    "limit": 1000,
                    "fields": ",".join([
                        "paperId",
                        "title",
                        "year",
                        "authors",
                        "venue",
                        "citationCount",
                        "doi",
                    ]),
                },
            )
            data = response.json()
            citations = [
                self._transform_paper(r.get("citedPaper", {}))
                for r in data.get("data", [])
            ]
            return DataSourceResult.ok(citations, self.name)
        except Exception as e:
            return DataSourceResult.err(str(e), self.name)

    async def search(
        self,
        query: str,
        filters: dict[str, Any] | None = None,
        limit: int = 20,
        **kwargs: Any,
    ) -> DataSourceResult[list[dict]]:
        """Search for papers using Semantic Scholar.

        Args:
            query: Search query
            filters: Optional filters (year, venue, etc.)
            limit: Maximum results
            **kwargs: Additional parameters

        Returns:
            DataSourceResult containing list of papers
        """
        params: dict[str, Any] = {
            "query": query,
            "limit": min(limit, 100),
            "fields": ",".join([
                "paperId",
                "title",
                "abstract",
                "year",
                "venue",
                "authors",
                "citationCount",
                "referenceCount",
                "isOpenAccess",
                "doi",
            ]),
        }

        # Add filters
        if filters:
            if year := filters.get("year"):
                params["year"] = year
            if year_min := filters.get("year_min"):
                params["year"] = f"{year_min}-"
            if year_max := filters.get("year_max"):
                params["year"] = f"-{year_max}"

        try:
            response = await self._request(
                "GET",
                "/paper/search",
                headers=self._get_headers(),
                params=params,
            )
            data = response.json()
            papers = [self._transform_paper(p) for p in data.get("data", [])]
            return DataSourceResult.ok(papers, self.name)
        except Exception as e:
            return DataSourceResult.err(str(e), self.name)

    async def get_author_profile(self, author_id: str) -> DataSourceResult[dict]:
        """Get author profile from Semantic Scholar.

        Args:
            author_id: Author ID

        Returns:
            DataSourceResult containing author profile
        """
        try:
            response = await self._request(
                "GET",
                f"/author/{author_id}",
                headers=self._get_headers(),
                params={
                    "fields": ",".join([
                        "authorId",
                        "name",
                        "affiliations",
                        "paperCount",
                        "citationCount",
                        "hIndex",
                        "homepage",
                        "url",
                    ]),
                },
            )
            data = response.json()
            return DataSourceResult.ok(self._transform_author(data), self.name)
        except Exception as e:
            return DataSourceResult.err(str(e), self.name)

    async def get_oa_status(self, doi: str) -> DataSourceResult[dict]:
        """Get open access status for a paper.

        Args:
            doi: Paper DOI

        Returns:
            DataSourceResult containing OA status
        """
        try:
            paper_id = f"DOI:{doi}"
            response = await self._request(
                "GET",
                f"/paper/{paper_id}",
                headers=self._get_headers(),
                params={
                    "fields": ",".join([
                        "isOpenAccess",
                        "openAccessPdf",
                    ]),
                },
            )
            data = response.json()
            return DataSourceResult.ok({
                "is_oa": data.get("isOpenAccess", False),
                "oa_pdf_url": data.get("openAccessPdf", {}).get("url"),
            }, self.name)
        except Exception as e:
            return DataSourceResult.err(str(e), self.name)

    # ============================================================
    # Helper methods
    # ============================================================

    def _transform_paper(self, paper: dict) -> dict:
        """Transform Semantic Scholar paper to standard format."""
        return {
            "id": paper.get("paperId"),
            "doi": paper.get("doi"),
            "title": paper.get("title"),
            "abstract": paper.get("abstract"),
            "year": paper.get("year"),
            "venue": paper.get("venue"),
            "authors": [
                {"name": a.get("name"), "author_id": a.get("authorId")}
                for a in paper.get("authors", [])
            ],
            "citation_count": paper.get("citationCount", 0),
            "reference_count": paper.get("referenceCount", 0),
            "influential_citation_count": paper.get("influentialCitationCount", 0),
            "is_oa": paper.get("isOpenAccess", False),
            "oa_pdf_url": paper.get("openAccessPdf", {}).get("url"),
            "url": paper.get("url"),
            "arxiv_id": paper.get("arxivId"),
            "publication_date": paper.get("publicationDate"),
        }

    def _transform_author(self, author: dict) -> dict:
        """Transform Semantic Scholar author to standard format."""
        return {
            "id": author.get("authorId"),
            "name": author.get("name"),
            "affiliations": author.get("affiliations", []),
            "paper_count": author.get("paperCount", 0),
            "citation_count": author.get("citationCount", 0),
            "h_index": author.get("hIndex", 0),
            "homepage": author.get("homepage"),
            "url": author.get("url"),
        }


# Register the data source
DataSourceRegistry.register("semantic_scholar", SemanticScholarDataSource, enabled=True)
