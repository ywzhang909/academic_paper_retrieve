"""Paper Acquisition Skills - Citation Service.

This service provides citation network building functionality
using the data source abstraction layer.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from paper_acquisition_skills.datasources import (
    DataSourceRegistry,
    DataSourceCapability,
    DataSourceResult,
)


@dataclass
class CitationNode:
    """A node in the citation network."""

    doi: str
    title: str
    year: int | None
    citations_count: int
    references_count: int
    is_oa: bool


@dataclass
class CitationEdge:
    """An edge in the citation network."""

    source_doi: str
    target_doi: str
    edge_type: str  # "references" or "cited_by"


@dataclass
class CitationNetwork:
    """A citation network."""

    seed_doi: str
    nodes: list[CitationNode]
    edges: list[CitationEdge]
    depth: int


class CitationService:
    """Citation network service.

    This service uses the data source abstraction layer to build citation networks.
    It supports multiple data sources with fallback.
    """

    def __init__(self) -> None:
        """Initialize the citation service."""
        self._openalex = DataSourceRegistry.get("openalex")
        self._semantic_scholar = DataSourceRegistry.get("semantic_scholar")

    async def get_references(self, doi: str) -> list[dict[str, Any]]:
        """Get papers referenced by the given paper.

        Args:
            doi: Paper DOI

        Returns:
            List of referenced papers
        """
        # Try OpenAlex first
        result = await self._openalex.get_references(doi)
        if result.success and result.data:
            return result.data

        # Fallback to Semantic Scholar
        result = await self._semantic_scholar.get_references(doi)
        if result.success and result.data:
            return result.data

        return []

    async def get_citations(self, doi: str) -> list[dict[str, Any]]:
        """Get papers that cite the given paper.

        Args:
            doi: Paper DOI

        Returns:
            List of citing papers
        """
        # Try OpenAlex first
        result = await self._openalex.get_citations(doi)
        if result.success and result.data:
            return result.data

        # Fallback to Semantic Scholar
        result = await self._semantic_scholar.get_citations(doi)
        if result.success and result.data:
            return result.data

        return []

    async def build_network(
        self,
        doi: str,
        direction: str = "both",
        depth: int = 1,
    ) -> CitationNetwork:
        """Build a citation network for a paper.

        Args:
            doi: Seed paper DOI
            direction: "forward" (citations), "backward" (references), or "both"
            depth: Network depth (1 or 2 recommended)

        Returns:
            CitationNetwork object
        """
        nodes: list[CitationNode] = []
        edges: list[CitationEdge] = []
        visited: set[str] = set()

        # Add seed node
        seed_result = await self._openalex.get_metadata(doi)
        if seed_result.success and seed_result.data:
            seed_data = seed_result.data
            nodes.append(
                CitationNode(
                    doi=doi,
                    title=seed_data.get("title", ""),
                    year=seed_data.get("publication_year"),
                    citations_count=seed_data.get("cited_by_count", 0),
                    references_count=len(seed_data.get("referenced_works", [])),
                    is_oa=seed_data.get("is_oa", False),
                )
            )
            visited.add(doi)

        # Get references (backward)
        if direction in ("backward", "both"):
            references = await self.get_references(doi)
            for ref in references:
                ref_doi = ref.get("doi")
                if not ref_doi:
                    continue
                if ref_doi in visited:
                    continue
                visited.add(ref_doi)

                edges.append(
                    CitationEdge(
                        source_doi=doi,
                        target_doi=ref_doi,
                        edge_type="references",
                    )
                )

                nodes.append(
                    CitationNode(
                        doi=ref_doi,
                        title=ref.get("title", ""),
                        year=ref.get("publication_year"),
                        citations_count=ref.get("cited_by_count", 0),
                        references_count=len(ref.get("referenced_works", [])),
                        is_oa=ref.get("is_oa", False),
                    )
                )

        # Get citations (forward)
        if direction in ("forward", "both"):
            citations = await self.get_citations(doi)
            for cit in citations:
                cit_doi = cit.get("doi")
                if not cit_doi:
                    continue
                if cit_doi in visited:
                    continue
                visited.add(cit_doi)

                edges.append(
                    CitationEdge(
                        source_doi=doi,
                        target_doi=cit_doi,
                        edge_type="cited_by",
                    )
                )

                nodes.append(
                    CitationNode(
                        doi=cit_doi,
                        title=cit.get("title", ""),
                        year=cit.get("publication_year"),
                        citations_count=cit.get("cited_by_count", 0),
                        references_count=len(cit.get("referenced_works", [])),
                        is_oa=cit.get("is_oa", False),
                    )
                )

        return CitationNetwork(
            seed_doi=doi,
            nodes=nodes,
            edges=edges,
            depth=depth,
        )

    async def get_network_stats(self, doi: str) -> dict[str, Any]:
        """Get citation network statistics.

        Args:
            doi: Paper DOI

        Returns:
            Dictionary with network statistics
        """
        references = await self.get_references(doi)
        citations = await self.get_citations(doi)

        return {
            "doi": doi,
            "references_count": len(references),
            "citations_count": len(citations),
            "total_connected": len(references) + len(citations),
        }
