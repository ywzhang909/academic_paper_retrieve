"""Paper Acquisition Skills - Paper API Routes."""

from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, File, Query, UploadFile
from fastapi.responses import FileResponse
from sqlalchemy.ext.asyncio import AsyncSession

from paper_acquisition_skills.db.session import get_db
from paper_acquisition_skills.models.schemas import (
    BatchOperationRequest,
    BatchOperationResponse,
    CitationFormat,
    CitationNetworkResponse,
    IntegrityCheckRequest,
    IntegrityCheckResponse,
    PaperListResponse,
    PaperRecommendationResponse,
    PaperResponse,
    PaperUpdate,
    UploadResponse,
)
from paper_acquisition_skills.services.paper_service import PaperService

# Dependency injection
get_db_dependency = Depends(get_db)

# Default citation format
_default_citation_format = CitationFormat.PLAIN
_default_citation_format_query = Query(default=_default_citation_format, description="Citation format")

router = APIRouter(prefix="/papers", tags=["Papers"])


# ============================================================
# Paper CRUD Routes
# ============================================================

# Note: /papers/recommendations must come BEFORE /papers/{paper_id} due to route ordering
@router.get("", response_model=PaperListResponse)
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
@router.get("/recommendations", response_model=PaperRecommendationResponse)
async def get_recommendations(
    collection_id: UUID | None = Query(None, description="Base recommendations on collection"),
    limit: int = Query(10, ge=1, le=50),
    db: AsyncSession = get_db_dependency,
) -> PaperRecommendationResponse:
    """Get recommended papers."""
    service = PaperService(db)
    return await service.get_recommendations(collection_id, limit)


@router.get("/{paper_id}", response_model=PaperResponse)
async def get_paper(
    paper_id: UUID,
    db: AsyncSession = get_db_dependency,
) -> PaperResponse:
    """Get paper by ID."""
    service = PaperService(db)
    return await service.get_paper(paper_id)


@router.patch("/{paper_id}", response_model=PaperResponse)
async def update_paper(
    paper_id: UUID,
    update: PaperUpdate,
    db: AsyncSession = get_db_dependency,
) -> PaperResponse:
    """Update paper."""
    service = PaperService(db)
    return await service.update_paper(paper_id, update)


@router.delete("/{paper_id}")
async def delete_paper(
    paper_id: UUID,
    db: AsyncSession = get_db_dependency,
) -> dict:
    """Delete paper."""
    service = PaperService(db)
    await service.delete_paper(paper_id)
    return {"success": True}


# ============================================================
# Upload Routes
# ============================================================


@router.post("/upload", response_model=UploadResponse)
async def upload_pdf(
    file: UploadFile = File(...),
    collection_id: UUID | None = None,
    db: AsyncSession = get_db_dependency,
) -> UploadResponse:
    """Upload PDF file."""
    service = PaperService(db)
    return await service.upload_pdf(file, collection_id)


# ============================================================
# Paper Download & Citation Routes
# ============================================================


@router.get("/{paper_id}/download")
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


@router.get("/{paper_id}/citation")
async def get_citation(
    paper_id: UUID,
    format: CitationFormat = _default_citation_format_query,
    db: AsyncSession = get_db_dependency,
) -> str:
    """Get paper citation in specified format."""
    service = PaperService(db)
    return await service.get_citation(paper_id, format)


# ============================================================
# Batch Operations
# ============================================================


@router.post("/batch", response_model=BatchOperationResponse)
async def batch_operation(
    request: BatchOperationRequest,
    db: AsyncSession = get_db_dependency,
) -> BatchOperationResponse:
    """Batch operation on papers."""
    service = PaperService(db)
    return await service.batch_operation(request)


# ============================================================
# Citation Network
# ============================================================


@router.get("/{paper_id}/citation-network", response_model=CitationNetworkResponse)
async def get_citation_network(
    paper_id: UUID,
    depth: int = Query(1, ge=1, le=3),
    db: AsyncSession = get_db_dependency,
) -> CitationNetworkResponse:
    """Get citation network for a paper."""
    service = PaperService(db)
    return await service.get_citation_network(paper_id, depth)


# ============================================================
# Integrity Check
# ============================================================


@router.post("/integrity-check", response_model=IntegrityCheckResponse)
async def integrity_check(
    request: IntegrityCheckRequest,
    db: AsyncSession = get_db_dependency,
) -> IntegrityCheckResponse:
    """Perform integrity check on paper or text."""
    service = PaperService(db)
    return await service.integrity_check(request)
