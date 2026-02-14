"""Paper Acquisition Skills - API Routes."""

from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, File, Query, UploadFile
from fastapi.responses import FileResponse
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from paper_acquisition_skills.db.session import get_db
from paper_acquisition_skills.models.schemas import (
    BatchOperationRequest,
    BatchOperationResponse,
    CitationFormat,
    CitationNetworkResponse,
    CollectionCreate,
    CollectionResponse,
    CollectionUpdate,
    IntegrityCheckRequest,
    IntegrityCheckResponse,
    PaperListResponse,
    PaperRecommendationResponse,
    PaperResponse,
    PaperUpdate,
    SearchFiltersResponse,
    SearchQuery,
    SearchResponse,
    TagCreate,
    TagResponse,
    TagUpdate,
    UploadResponse,
)
from paper_acquisition_skills.services.citation_service import CitationService
from paper_acquisition_skills.services.download_service import DownloadService
from paper_acquisition_skills.services.paper_service import PaperService
from paper_acquisition_skills.services.search_service import SearchService

# Module-level dependency injection singleton to satisfy Ruff B018
# (Do not perform function call `Depends` in argument defaults)
get_db_dependency = Depends(get_db)

# Module-level default for citation format query parameter to satisfy Ruff B008/B018
# (Do not perform function call in argument defaults)
_default_citation_format = CitationFormat.PLAIN
_default_citation_format_query = Query(default=_default_citation_format, description="Citation format")

router = APIRouter(prefix="/api/v1")


# Paper Routes
# Note: /papers/recommendations must come BEFORE /papers/{paper_id} due to route ordering
@router.get("/papers", response_model=PaperListResponse)
async def list_papers(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    status: str | None = None,
    collection_id: UUID | None = None,
    tag_id: UUID | None = None,
    search: str | None = None,
    db: AsyncSession = get_db_dependency,
) -> PaperListResponse:
    """List papers with filters."""
    service = PaperService(db)
    return await service.list_papers(
        page=page,
        page_size=page_size,
        status=status,
        collection_id=collection_id,
        tag_id=tag_id,
        search=search,
    )


# Recommendations must come before /papers/{paper_id} to avoid route conflicts
@router.get("/papers/recommendations", response_model=PaperRecommendationResponse)
async def get_recommendations(
    collection_id: UUID | None = Query(None, description="Base recommendations on collection"),
    limit: int = Query(10, ge=1, le=50),
    db: AsyncSession = get_db_dependency,
) -> PaperRecommendationResponse:
    """Get recommended papers."""
    service = PaperService(db)
    return await service.get_recommendations(collection_id, limit)


@router.get("/papers/{paper_id}", response_model=PaperResponse)
async def get_paper(
    paper_id: UUID,
    db: AsyncSession = get_db_dependency,
) -> PaperResponse:
    """Get paper by ID."""
    service = PaperService(db)
    return await service.get_paper(paper_id)


@router.patch("/papers/{paper_id}", response_model=PaperResponse)
async def update_paper(
    paper_id: UUID,
    update: PaperUpdate,
    db: AsyncSession = get_db_dependency,
) -> PaperResponse:
    """Update paper."""
    service = PaperService(db)
    return await service.update_paper(paper_id, update)


@router.delete("/papers/{paper_id}")
async def delete_paper(
    paper_id: UUID,
    db: AsyncSession = get_db_dependency,
) -> dict:
    """Delete paper."""
    service = PaperService(db)
    await service.delete_paper(paper_id)
    return {"success": True}


# Upload Routes
@router.post("/upload", response_model=UploadResponse)
async def upload_pdf(
    file: UploadFile = File(...),
    collection_id: UUID | None = None,
    db: AsyncSession = get_db_dependency,
) -> UploadResponse:
    """Upload PDF file."""
    service = PaperService(db)
    return await service.upload_pdf(file, collection_id)


# Search Routes
@router.post("/search", response_model=SearchResponse)
async def search_papers(
    query: SearchQuery,
    db: AsyncSession = get_db_dependency,
) -> SearchResponse:
    """Search papers."""
    service = PaperService(db)
    return await service.search(query)


@router.get("/search/suggestions")
async def search_suggestions(
    q: str = Query(..., min_length=1),
    limit: int = Query(10, ge=1, le=20),
) -> list[dict]:
    """Get search suggestions."""
    # TODO: Implement search suggestions
    return []


# Tag Routes
# (Note: list_tags moved to Wave 1 section below with with_counts support)


@router.post("/tags", response_model=TagResponse)
async def create_tag(
    tag: TagCreate,
    db: AsyncSession = get_db_dependency,
) -> TagResponse:
    """Create tag."""
    service = PaperService(db)
    return await service.create_tag(tag)


@router.patch("/tags/{tag_id}", response_model=TagResponse)
async def update_tag(
    tag_id: UUID,
    tag_update: TagUpdate,
    db: AsyncSession = get_db_dependency,
) -> TagResponse:
    """Update tag."""
    service = PaperService(db)
    return await service.update_tag(tag_id, tag_update)


@router.delete("/tags/{tag_id}")
async def delete_tag(
    tag_id: UUID,
    db: AsyncSession = get_db_dependency,
) -> dict:
    """Delete tag."""
    service = PaperService(db)
    await service.delete_tag(tag_id)
    return {"success": True}


@router.post("/papers/{paper_id}/tags/{tag_id}")
async def add_tag_to_paper(
    paper_id: UUID,
    tag_id: UUID,
    db: AsyncSession = get_db_dependency,
) -> dict:
    """Add tag to paper."""
    service = PaperService(db)
    await service.add_tag_to_paper(paper_id, tag_id)
    return {"success": True}


@router.delete("/papers/{paper_id}/tags/{tag_id}")
async def remove_tag_from_paper(
    paper_id: UUID,
    tag_id: UUID,
    db: AsyncSession = get_db_dependency,
) -> dict:
    """Remove tag from paper."""
    service = PaperService(db)
    await service.remove_tag_from_paper(paper_id, tag_id)
    return {"success": True}


# Collection Routes
@router.get("/collections", response_model=list[CollectionResponse])
async def list_collections(
    search: str | None = Query(None, description="Search collections by name"),
    db: AsyncSession = get_db_dependency,
) -> list[CollectionResponse]:
    """List all collections."""
    service = PaperService(db)
    return await service.list_collections(search=search)


@router.get("/collections/recommendations", response_model=list[CollectionResponse])
async def get_collection_recommendations(
    limit: int = Query(10, ge=1, le=50),
    db: AsyncSession = get_db_dependency,
) -> list[CollectionResponse]:
    """Get recommended collections based on activity."""
    service = PaperService(db)
    return await service.get_collection_recommendations(limit)


@router.post("/collections", response_model=CollectionResponse)
async def create_collection(
    collection: CollectionCreate,
    db: AsyncSession = get_db_dependency,
) -> CollectionResponse:
    """Create collection."""
    service = PaperService(db)
    return await service.create_collection(collection)


@router.post("/collections/{collection_id}/papers/{paper_id}")
async def add_paper_to_collection(
    collection_id: UUID,
    paper_id: UUID,
    db: AsyncSession = get_db_dependency,
) -> dict:
    """Add paper to collection."""
    service = PaperService(db)
    await service.add_paper_to_collection(collection_id, paper_id)
    return {"success": True}


@router.delete("/collections/{collection_id}/papers/{paper_id}")
async def remove_paper_from_collection(
    collection_id: UUID,
    paper_id: UUID,
    db: AsyncSession = get_db_dependency,
) -> dict:
    """Remove paper from collection."""
    service = PaperService(db)
    await service.remove_paper_from_collection(collection_id, paper_id)
    return {"success": True}


# ============================================================
# Wave 1: Collection CRUD Routes
# ============================================================


@router.patch("/collections/{collection_id}", response_model=CollectionResponse)
async def update_collection(
    collection_id: UUID,
    update: CollectionUpdate,
    db: AsyncSession = get_db_dependency,
) -> CollectionResponse:
    """Update collection."""
    service = PaperService(db)
    return await service.update_collection(collection_id, update)


@router.delete("/collections/{collection_id}")
async def delete_collection(
    collection_id: UUID,
    db: AsyncSession = get_db_dependency,
) -> dict:
    """Delete collection."""
    service = PaperService(db)
    await service.delete_collection(collection_id)
    return {"success": True}


# ============================================================
# Wave 1: Tag Routes with Counts
# ============================================================


@router.get("/tags", response_model=list[TagResponse])
async def list_tags(
    with_counts: bool = Query(False, description="Include paper counts"),
    db: AsyncSession = get_db_dependency,
) -> list[TagResponse]:
    """List all tags."""
    service = PaperService(db)
    if with_counts:
        return await service.list_tags_with_counts()
    return await service.list_tags()


# ============================================================
# Wave 2: Paper Download & Citation Routes
# ============================================================


@router.get("/papers/{paper_id}/download")
async def download_paper(
    paper_id: UUID,
    db: AsyncSession = get_db_dependency,
) -> FileResponse:
    """Download paper PDF."""
    service = PaperService(db)
    file_path, filename = await service.download_paper(paper_id)
    return FileResponse(
        path=file_path,
        filename=filename,
        media_type="application/pdf",
    )


@router.get("/papers/{paper_id}/citation")
async def get_citation(
    paper_id: UUID,
    format: CitationFormat = _default_citation_format_query,
    db: AsyncSession = get_db_dependency,
) -> str:
    """Get paper citation in specified format."""
    service = PaperService(db)
    return await service.get_citation(paper_id, format)


# ============================================================
# Wave 2: Batch Operations
# ============================================================


@router.post("/papers/batch", response_model=BatchOperationResponse)
async def batch_operation(
    request: BatchOperationRequest,
    db: AsyncSession = get_db_dependency,
) -> BatchOperationResponse:
    """Batch operation on papers."""
    service = PaperService(db)
    return await service.batch_operation(request)


# ============================================================
# Wave 2: Search Filters
# ============================================================


@router.get("/search/filters", response_model=SearchFiltersResponse)
async def get_search_filters() -> SearchFiltersResponse:
    """Get available search filters."""
    # Return static filter options directly (no DB needed)
    from datetime import datetime
    current_year = datetime.now().year
    year_range = list(range(current_year - 20, current_year + 1))

    return SearchFiltersResponse(
        year_range=year_range,
        venues=[
            "Nature",
            "Science",
            "Cell",
            "IEEE Transactions",
            "ACM Conferences",
            "arXiv",
        ],
        document_types=[
            "Journal Article",
            "Conference Paper",
            "Preprint",
            "Technical Report",
            "Thesis",
        ],
        open_access=True,
    )


# ============================================================
# Wave 3: Citation Network
# ============================================================


@router.get("/papers/{paper_id}/citation-network", response_model=CitationNetworkResponse)
async def get_citation_network(
    paper_id: UUID,
    depth: int = Query(1, ge=1, le=3),
    db: AsyncSession = get_db_dependency,
) -> CitationNetworkResponse:
    """Get citation network for a paper."""
    service = PaperService(db)
    return await service.get_citation_network(paper_id, depth)


# ============================================================
# Wave 3: Integrity Check
# ============================================================


@router.post("/integrity-check", response_model=IntegrityCheckResponse)
async def integrity_check(
    request: IntegrityCheckRequest,
    db: AsyncSession = get_db_dependency,
) -> IntegrityCheckResponse:
    """Perform integrity check on paper or text."""
    service = PaperService(db)
    return await service.integrity_check(request)


# ============================================================
# Citation Routes
# ============================================================


class CitationNetworkRequest(BaseModel):
    """Citation network request."""

    doi: str
    direction: str = "both"  # forward, backward, both
    depth: int = 1


@router.post("/citations/network")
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


@router.get("/citations/{doi}/stats")
async def get_citation_stats(
    doi: str,
) -> dict:
    """Get citation statistics for a paper."""
    service = CitationService()
    return await service.get_network_stats(doi)


# ============================================================
# Download Routes
# ============================================================


class DownloadRequest(BaseModel):
    """Download request."""

    identifier: str  # DOI or arXiv ID
    source: str = "auto"  # auto, unpaywall, arxiv


@router.post("/download")
async def download_pdf(
    request: DownloadRequest,
) -> dict:
    """Download PDF from available sources."""
    service = DownloadService()
    result = await service.download(
        identifier=request.identifier,
        source=request.source,
    )
    return {
        "success": result.success,
        "identifier": result.identifier,
        "source": result.source.value if result.source else None,
        "local_path": result.local_path,
        "error": result.error,
    }


@router.post("/download/batch")
async def batch_download(
    identifiers: list[str],
) -> list[dict]:
    """Batch download multiple PDFs."""
    service = DownloadService()
    results = await service.batch_download(identifiers)
    return [
        {
            "success": r.success,
            "identifier": r.identifier,
            "source": r.source.value if r.source else None,
            "local_path": r.local_path,
            "error": r.error,
        }
        for r in results
    ]


# ============================================================
# External Search Routes
# ============================================================


@router.get("/external/search")
async def external_search(
    q: str = Query(..., min_length=1),
    year_min: int | None = None,
    year_max: int | None = None,
    limit: int = Query(20, ge=1, le=100),
    source: str = Query("auto"),
) -> dict:
    """Search papers from external sources."""
    service = SearchService()

    filters = {}
    if year_min:
        filters["year_min"] = year_min
    if year_max:
        filters["year_max"] = year_max

    results = await service.search(
        query=q,
        filters=filters if filters else None,
        limit=limit,
        source=source,
    )

    return {
        "query": q,
        "results": [
            {
                "doi": r.doi,
                "title": r.title,
                "abstract": r.abstract,
                "year": r.year,
                "authors": [a.get("name") for a in r.authors],
                "citation_count": r.citation_count,
                "is_oa": r.is_oa,
                "relevance_score": r.relevance_score,
                "source": r.source,
            }
            for r in results
        ],
        "total": len(results),
    }


@router.get("/external/search/suggestions")
async def get_search_suggestions(
    q: str = Query(..., min_length=1),
    limit: int = Query(10, ge=1, le=20),
) -> list[str]:
    """Get search suggestions."""
    service = SearchService()
    return await service.get_suggestions(q, limit)
