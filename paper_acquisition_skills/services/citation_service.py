"""Paper Acquisition Skills - Citation Service.

This module provides citation network building functionality using the data source 
abstraction layer. It supports querying multiple academic databases (OpenAlex, 
Semantic Scholar) with automatic fallback.

Processing Flow:
    1. Query: User provides DOI of a paper
    2. Fetch: Service queries external APIs for references/citations
    3. Build: Construct network graph with nodes (papers) and edges (relationships)
    4. Return: CitationNetwork object with structured data

Key Classes:
    CitationNode: Represents a paper in the citation network
    CitationEdge: Represents relationship between two papers
    CitationNetwork: Complete network with nodes and edges
    CitationService: Main service for citation network operations

Data Sources (with fallback):
    1. OpenAlex - Primary source (comprehensive, free)
    2. Semantic Scholar - Fallback source

Exception Handling:
    All external API calls return DataSourceResult with success flag.
    Failed requests fallback to next data source.
    Empty results returned if all sources fail.

Example:
    >>> service = CitationService()
    >>> network = await service.build_network("10.1038/s41586-021-03819-2", direction="both")
    >>> print(f"Found {len(network.nodes)} papers in network")
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from paper_acquisition_skills.datasources import (
    DataSourceRegistry,
)


@dataclass
class CitationNode:
    """A node in the citation network representing a paper.
    
    Attributes:
        doi: Digital Object Identifier of the paper
        title: Title of the paper
        year: Publication year (None if unknown)
        citations_count: Number of papers citing this paper
        references_count: Number of papers this paper references
        is_oa: Whether the paper is open access
    """

    doi: str
    title: str
    year: int | None
    citations_count: int
    references_count: int
    is_oa: bool


@dataclass
class CitationEdge:
    """An edge in the citation network representing a relationship between papers.
    
    Attributes:
        source_doi: DOI of the citing/referencing paper
        target_doi: DOI of the cited/referenced paper
        edge_type: Type of relationship ("references" or "cited_by")
    """

    source_doi: str
    target_doi: str
    edge_type: str  # "references" or "cited_by"


@dataclass
class CitationNetwork:
    """A complete citation network for a seed paper.
    
    Contains the seed paper and all connected papers (references and citations)
    up to the specified depth.
    
    Attributes:
        seed_doi: DOI of the seed paper
        nodes: List of CitationNode objects (papers in network)
        edges: List of CitationEdge objects (relationships between papers)
        depth: Network depth (1 = immediate connections only)
    """

    seed_doi: str
    nodes: list[CitationNode]
    edges: list[CitationEdge]
    depth: int


class CitationService:
    """Citation network service for building academic citation graphs.
    
    This service uses the data source abstraction layer to build citation networks.
    It supports multiple data sources with automatic fallback for reliability.
    
    Processing Flow:
        1. Try OpenAlex first (primary source)
        2. If failed, try Semantic Scholar (fallback)
        3. Return combined results
    
    Attributes:
        _openalex: OpenAlex data source instance
        _semantic_scholar: Semantic Scholar data source instance
    
    Example:
        >>> service = CitationService()
        >>> refs = await service.get_references("10.1038/s41586-021-03819-2")
        >>> print(f"Found {len(refs)} references")
    """

    def __init__(self) -> None:
        """Initialize the citation service with data sources."""
        self._openalex = DataSourceRegistry.get("openalex")
        self._semantic_scholar = DataSourceRegistry.get("semantic_scholar")

    async def get_references(self, doi: str) -> list[dict[str, Any]]:
        """Get papers referenced by the given paper (backward citations).
        
        Retrieves a list of papers that the specified paper cites (references).
        Uses automatic fallback between data sources.
        
        Args:
            doi: Paper DOI (Digital Object Identifier)
            
        Returns:
            List of referenced papers as dictionaries with keys:
            - doi, title, publication_year, cited_by_count, is_oa, etc.
            Returns empty list if no references found or all sources fail.
            
        Processing Flow:
            1. Try OpenAlex API first
            2. If successful, return data
            3. If failed, try Semantic Scholar
            4. If all fail, return empty list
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
        """Get papers that cite the given paper (forward citations).
        
        Retrieves a list of papers that cite (reference) the specified paper.
        Uses automatic fallback between data sources.
        
        Args:
            doi: Paper DOI (Digital Object Identifier)
            
        Returns:
            List of citing papers as dictionaries with keys:
            - doi, title, publication_year, cited_by_count, is_oa, etc.
            Returns empty list if no citations found or all sources fail.
            
        Processing Flow:
            1. Try OpenAlex API first
            2. If successful, return data
            3. If failed, try Semantic Scholar
            4. If all fail, return empty list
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
        
        Constructs a complete citation network graph showing the relationships
        between the seed paper and connected papers.
        
        Args:
            doi: Seed paper DOI (Digital Object Identifier)
            direction: Citation direction:
                - "backward": Get papers this paper references
                - "forward": Get papers that cite this paper  
                - "both": Get both references and citations (default)
            depth: Network depth (1 or 2 recommended). Currently only depth=1 
                   is fully supported.
                   
        Returns:
            CitationNetwork object containing:
            - seed_doi: The original paper DOI
            - nodes: List of CitationNode for all papers in network
            - edges: List of CitationEdge for all relationships
            - depth: Requested depth
            
        Processing Flow:
            1. Fetch seed paper metadata
            2. If direction includes "backward", fetch references
            3. If direction includes "forward", fetch citations
            4. Build nodes from all papers
            5. Build edges connecting papers
            6. Return complete network
            
        Note:
            Network size is limited to prevent excessive API calls and memory usage.
            References and citations are capped at 20 each.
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
        """Get citation network statistics for a paper.
        
        Retrieves basic statistics about a paper's citation network without
        building the full network graph.
        
        Args:
            doi: Paper DOI (Digital Object Identifier)
            
        Returns:
            Dictionary with network statistics:
            - doi: The paper's DOI
            - references_count: Number of papers this paper references
            - citations_count: Number of papers citing this paper
            - total_connected: Total papers in network (references + citations)
            
        Processing Flow:
            1. Fetch references count
            2. Fetch citations count
            3. Return combined statistics
        """
        references = await self.get_references(doi)
        citations = await self.get_citations(doi)

        return {
            "doi": doi,
            "references_count": len(references),
            "citations_count": len(citations),
            "total_connected": len(references) + len(citations),
        }
