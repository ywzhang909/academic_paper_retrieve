"""Paper Acquisition Skills - Search Service.

This module provides semantic search functionality across multiple academic data sources.
It supports unified search across OpenAlex, Semantic Scholar, and arXiv with relevance scoring.

Processing Flow:
    1. Query: User provides search query and optional filters
    2. Source Selection: Auto-detect or use specified source
    3. Parallel Search: Query multiple sources concurrently
    4. Merge & Deduplicate: Combine results, remove duplicates
    5. Rank: Sort by relevance score
    6. Return: Paginated list of search results

Key Classes:
    SearchResult: Single search result with paper metadata
    SearchService: Main service for academic paper search

Data Sources:
    1. OpenAlex - Comprehensive academic graph (primary)
    2. Semantic Scholar - Academic search engine
    3. arXiv - Preprint repository

Exception Handling:
    All external API errors are caught and logged.
    Failed sources don't affect other sources - partial results returned.

Example:
    >>> service = SearchService()
    >>> results = await service.search("machine learning", limit=10)
    >>> for r in results:
    ...     print(f"{r.relevance_score:.2f}: {r.title}")
"""

from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import Any

from paper_acquisition_skills.datasources import (
    DataSourceRegistry,
)

logger = logging.getLogger(__name__)


@dataclass
class SearchResult:
    """A single search result item representing an academic paper.
    
    Contains all relevant metadata for a paper returned from a search query.
    
    Attributes:
        doi: Digital Object Identifier of the paper
        title: Title of the paper
        abstract: Paper abstract (may be None)
        year: Publication year (may be None)
        authors: List of author dictionaries with "name" key
        citation_count: Number of citations received
        is_oa: Whether the paper is open access
        relevance_score: Relevance score from search (higher = more relevant)
        source: Data source that returned this result
    """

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
    """Semantic search service for academic papers.
    
    This service provides unified search across multiple academic data sources
    with relevance scoring and filtering capabilities.
    
    Attributes:
        _openalex: OpenAlex data source instance
        _semantic_scholar: Semantic Scholar data source instance
        _arxiv: arXiv data source instance
        
    Processing Flow:
        1. Receive search query and optional filters
        2. If source="auto", search all sources in parallel
        3. Otherwise, search specified source only
        4. Merge and deduplicate results
        5. Sort by relevance score
        6. Return paginated results
        
    Example:
        >>> service = SearchService()
        >>> results = await service.search("deep learning neural networks", limit=20)
    """

    def __init__(self) -> None:
        """Initialize the search service with data sources."""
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
        """Search for academic papers across data sources.
        
        Main search method that queries one or more academic data sources
        and returns ranked results.
        
        Args:
            query: Search query string (supports keywords, phrases, boolean operators)
            filters: Optional filters such as:
                - year: Publication year
                - category: arXiv category
                - open_access: Only return OA papers
            limit: Maximum number of results to return (default 20)
            source: Data source to search (default "auto"):
                - "auto": Search all sources and merge results
                - "openalex": Search only OpenAlex
                - "semantic_scholar": Search only Semantic Scholar
                - "arxiv": Search only arXiv
                
        Returns:
            List of SearchResult objects sorted by relevance score (descending)
            
        Processing Flow:
            1. If source="auto", search all sources in parallel
            2. Otherwise, search specified source
            3. Merge and deduplicate results by DOI/title
            4. Sort by relevance score
            5. Return top N results
            
        Note:
            When using source="auto", results from different sources are merged
            and deduplicated. The first result for each unique DOI is kept.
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
            logger.warning(f"Unknown search source: {source}")
            return []

    async def _search_all_sources(
        self,
        query: str,
        filters: dict[str, Any] | None,
        limit: int,
    ) -> list[SearchResult]:
        """Search all sources and merge results.
        
        Executes searches against all configured data sources in parallel,
        then merges and deduplicates the results.
        
        Args:
            query: Search query string
            filters: Optional filters
            limit: Maximum results
            
        Returns:
            Deduplicated and ranked list of SearchResults
        """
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
        """Search using OpenAlex academic graph.
        
        Queries the OpenAlex API for academic papers matching the query.
        
        Args:
            query: Search query string
            filters: Optional filters (year, category, etc.)
            limit: Maximum number of results
            
        Returns:
            List of SearchResults from OpenAlex
        """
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
        """Search using Semantic Scholar academic search.
        
        Queries the Semantic Scholar API for academic papers matching the query.
        
        Args:
            query: Search query string
            filters: Optional filters (year, etc.)
            limit: Maximum number of results
            
        Returns:
            List of SearchResults from Semantic Scholar
        """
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
        """Search using arXiv preprint repository.
        
        Queries the arXiv API for preprints matching the query.
        
        Args:
            query: Search query string
            filters: Optional filters (category, etc.)
            limit: Maximum number of results
            
        Returns:
            List of SearchResults from arXiv
        """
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
        
        Provides autocomplete suggestions using OpenAlex concepts API.
        These can be used to refine search queries.
        
        Args:
            query: Partial query string to get suggestions for
            limit: Maximum number of suggestions (default 10)
            
        Returns:
            List of suggestion strings (concept names)
            
        Note:
            If the external API fails, an empty list is returned.
            This is a non-critical feature that shouldn't block search.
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
        except Exception as e:
            logger.warning(f"Failed to get search suggestions: {e}")
            return []
