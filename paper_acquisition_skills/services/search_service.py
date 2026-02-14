"""Paper Acquisition Skills - Search Service.

This service provides semantic search functionality using multiple data sources.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from paper_acquisition_skills.datasources import (
    DataSourceRegistry,
)


@dataclass
class SearchResult:
    """A search result item."""

    doi: str
    title: str
    abstract: str | None
    year: int | None
    authors: list[dict]
    citation_count: int
    is_oa: bool
    relevance_score: float
    source: str


class SearchService:
    """Semantic search service.

    This service provides unified search across multiple data sources
    with relevance scoring and filtering.
    """

    def __init__(self) -> None:
        """Initialize the search service."""
        self._openalex = DataSourceRegistry.get("openalex")
        self._semantic_scholar = DataSourceRegistry.get("semantic_scholar")
        self._arxiv = DataSourceRegistry.get("arxiv")

    async def search(
        self,
        query: str,
        filters: dict[str, Any] | None = None,
        limit: int = 20,
        source: str = "auto",
    ) -> list[SearchResult]:
        """Search for papers.

        Args:
            query: Search query
            filters: Optional filters (year, category, etc.)
            limit: Maximum results
            source: Preferred source ("auto", "openalex", "semantic_scholar", "arxiv")

        Returns:
            List of SearchResults
        """
        if source == "auto":
            return await self._search_all_sources(query, filters, limit)
        elif source == "openalex":
            return await self._search_openalex(query, filters, limit)
        elif source == "semantic_scholar":
            return await self._search_semantic_scholar(query, filters, limit)
        elif source == "arxiv":
            return await self._search_arxiv(query, filters, limit)
        else:
            return []

    async def _search_all_sources(
        self,
        query: str,
        filters: dict[str, Any] | None,
        limit: int,
    ) -> list[SearchResult]:
        """Search all sources and merge results."""
        # Search in parallel
        import asyncio

        tasks = [
            self._search_openalex(query, filters, limit),
            self._search_semantic_scholar(query, filters, limit),
            self._search_arxiv(query, filters, limit),
        ]

        results = await asyncio.gather(*tasks, return_exceptions=True)

        # Merge and deduplicate
        merged: dict[str, SearchResult] = {}

        for source_results in results:
            if isinstance(source_results, BaseException):
                continue

            for result in source_results:
                key = result.doi or result.title
                if key and key not in merged:
                    merged[key] = result

        # Sort by relevance score
        sorted_results = sorted(
            merged.values(),
            key=lambda x: x.relevance_score,
            reverse=True,
        )

        return sorted_results[:limit]

    async def _search_openalex(
        self,
        query: str,
        filters: dict[str, Any] | None,
        limit: int,
    ) -> list[SearchResult]:
        """Search using OpenAlex."""
        result = await self._openalex.search(query, filters, limit)

        if not result.success or not result.data:
            return []

        results = []
        for paper in result.data:
            results.append(
                SearchResult(
                    doi=paper.get("doi", ""),
                    title=paper.get("title", ""),
                    abstract=paper.get("abstract"),
                    year=paper.get("publication_year"),
                    authors=paper.get("authors", []),
                    citation_count=paper.get("cited_by_count", 0),
                    is_oa=paper.get("is_oa", False),
                    relevance_score=1.0,  # OpenAlex doesn't provide relevance scores
                    source="openalex",
                )
            )

        return results

    async def _search_semantic_scholar(
        self,
        query: str,
        filters: dict[str, Any] | None,
        limit: int,
    ) -> list[SearchResult]:
        """Search using Semantic Scholar."""
        result = await self._semantic_scholar.search(query, filters, limit)

        if not result.success or not result.data:
            return []

        results = []
        for paper in result.data:
            results.append(
                SearchResult(
                    doi=paper.get("doi", ""),
                    title=paper.get("title", ""),
                    abstract=paper.get("abstract"),
                    year=paper.get("year"),
                    authors=paper.get("authors", []),
                    citation_count=paper.get("citation_count", 0),
                    is_oa=paper.get("is_oa", False),
                    relevance_score=1.0,
                    source="semantic_scholar",
                )
            )

        return results

    async def _search_arxiv(
        self,
        query: str,
        filters: dict[str, Any] | None,
        limit: int,
    ) -> list[SearchResult]:
        """Search using arXiv."""
        result = await self._arxiv.search(query, filters, limit)

        if not result.success or not result.data:
            return []

        results = []
        for paper in result.data:
            results.append(
                SearchResult(
                    doi=paper.get("arxiv_id", ""),
                    title=paper.get("title", ""),
                    abstract=paper.get("abstract"),
                    year=int(paper.get("published", "")[:4]) if paper.get("published") else None,
                    authors=paper.get("authors", []),
                    citation_count=0,
                    is_oa=True,  # arXiv papers are always OA
                    relevance_score=1.0,
                    source="arxiv",
                )
            )

        return results

    async def get_suggestions(self, query: str, limit: int = 10) -> list[str]:
        """Get search suggestions based on query.

        Args:
            query: Partial query
            limit: Maximum suggestions

        Returns:
            List of suggestions
        """
        # Use OpenAlex concepts as suggestions
        try:
            response = await self._openalex._request(
                "GET",
                "/concepts",
                params={"search": query, "per-page": limit},
            )
            data = response.json()
            return [c.get("display_name") for c in data.get("results", [])]
        except Exception:
            return []
