"""Paper Acquisition Skills - API Routes."""

from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, File, Query, UploadFile
from sqlalchemy.ext.asyncio import AsyncSession

from paper_acquisition_skills.db.session import get_db
from paper_acquisition_skills.models.schemas import (
    CollectionCreate,
    CollectionResponse,
    PaperListResponse,
    PaperResponse,
    PaperUpdate,
    SearchQuery,
    SearchResponse,
    TagCreate,
    TagResponse,
    UploadResponse,
)
from paper_acquisition_skills.services.paper_service import PaperService

router = APIRouter(prefix="/api/v1")


# Paper Routes
@router.get("/papers", response_model=PaperListResponse)
async def list_papers(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    status: str | None = None,
    collection_id: UUID | None = None,
    tag_id: UUID | None = None,
    search: str | None = None,
    db: AsyncSession = Depends(get_db),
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


@router.get("/papers/{paper_id}", response_model=PaperResponse)
async def get_paper(
    paper_id: UUID,
    db: AsyncSession = Depends(get_db),
) -> PaperResponse:
    """Get paper by ID."""
    service = PaperService(db)
    return await service.get_paper(paper_id)


@router.patch("/papers/{paper_id}", response_model=PaperResponse)
async def update_paper(
    paper_id: UUID,
    update: PaperUpdate,
    db: AsyncSession = Depends(get_db),
) -> PaperResponse:
    """Update paper."""
    service = PaperService(db)
    return await service.update_paper(paper_id, update)


@router.delete("/papers/{paper_id}")
async def delete_paper(
    paper_id: UUID,
    db: AsyncSession = Depends(get_db),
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
    db: AsyncSession = Depends(get_db),
) -> UploadResponse:
    """Upload PDF file."""
    service = PaperService(db)
    return await service.upload_pdf(file, collection_id)


# Search Routes
@router.post("/search", response_model=SearchResponse)
async def search_papers(
    query: SearchQuery,
    db: AsyncSession = Depends(get_db),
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
@router.get("/tags", response_model=list[TagResponse])
async def list_tags(
    db: AsyncSession = Depends(get_db),
) -> list[TagResponse]:
    """List all tags."""
    service = PaperService(db)
    return await service.list_tags()


@router.post("/tags", response_model=TagResponse)
async def create_tag(
    tag: TagCreate,
    db: AsyncSession = Depends(get_db),
) -> TagResponse:
    """Create tag."""
    service = PaperService(db)
    return await service.create_tag(tag)


@router.post("/papers/{paper_id}/tags/{tag_id}")
async def add_tag_to_paper(
    paper_id: UUID,
    tag_id: UUID,
    db: AsyncSession = Depends(get_db),
) -> dict:
    """Add tag to paper."""
    service = PaperService(db)
    await service.add_tag_to_paper(paper_id, tag_id)
    return {"success": True}


@router.delete("/papers/{paper_id}/tags/{tag_id}")
async def remove_tag_from_paper(
    paper_id: UUID,
    tag_id: UUID,
    db: AsyncSession = Depends(get_db),
) -> dict:
    """Remove tag from paper."""
    service = PaperService(db)
    await service.remove_tag_from_paper(paper_id, tag_id)
    return {"success": True}


# Collection Routes
@router.get("/collections", response_model=list[CollectionResponse])
async def list_collections(
    db: AsyncSession = Depends(get_db),
) -> list[CollectionResponse]:
    """List all collections."""
    service = PaperService(db)
    return await service.list_collections()


@router.post("/collections", response_model=CollectionResponse)
async def create_collection(
    collection: CollectionCreate,
    db: AsyncSession = Depends(get_db),
) -> CollectionResponse:
    """Create collection."""
    service = PaperService(db)
    return await service.create_collection(collection)


@router.post("/collections/{collection_id}/papers/{paper_id}")
async def add_paper_to_collection(
    collection_id: UUID,
    paper_id: UUID,
    db: AsyncSession = Depends(get_db),
) -> dict:
    """Add paper to collection."""
    service = PaperService(db)
    await service.add_paper_to_collection(collection_id, paper_id)
    return {"success": True}


@router.delete("/collections/{collection_id}/papers/{paper_id}")
async def remove_paper_from_collection(
    collection_id: UUID,
    paper_id: UUID,
    db: AsyncSession = Depends(get_db),
) -> dict:
    """Remove paper from collection."""
    service = PaperService(db)
    await service.remove_paper_from_collection(collection_id, paper_id)
    return {"success": True}
