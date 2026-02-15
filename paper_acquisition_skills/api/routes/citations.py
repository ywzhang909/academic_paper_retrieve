"""Paper Acquisition Skills - Citations API Routes."""

from __future__ import annotations

from fastapi import APIRouter
from pydantic import BaseModel

from paper_acquisition_skills.services.citation_service import CitationService

router = APIRouter(prefix="/citations", tags=["Citations"])


# ============================================================
# Citation Network Request Model
# ============================================================


class CitationNetworkRequest(BaseModel):
    """Citation network request."""

    doi: str
    direction: str = "both"  # forward, backward, both
    depth: int = 1


# ============================================================
# Citation Routes
# ============================================================


@router.post("/network")
async def build_citation_network(
    request: CitationNetworkRequest,
) -> dict:
    """Build citation network for a paper."""
    service = CitationService()
    network = await service.build_network(
        doi=request.doi,
        direction=request.direction,
        depth=request.depth,
    )
    return {
        "seed_doi": network.seed_doi,
        "nodes": [
            {
                "doi": n.doi,
                "title": n.title,
                "year": n.year,
                "citations_count": n.citations_count,
                "references_count": n.references_count,
                "is_oa": n.is_oa,
            }
            for n in network.nodes
        ],
        "edges": [
            {
                "source": e.source_doi,
                "target": e.target_doi,
                "type": e.edge_type,
            }
            for e in network.edges
        ],
    }


@router.get("/{doi}/stats")
async def get_citation_stats(
    doi: str,
) -> dict:
    """Get citation statistics for a paper."""
    service = CitationService()
    return await service.get_network_stats(doi)
