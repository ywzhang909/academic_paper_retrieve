"""Paper Acquisition Skills - Tags API Routes."""

from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from paper_acquisition_skills.db.session import get_db
from paper_acquisition_skills.models.schemas import TagCreate, TagResponse, TagUpdate
from paper_acquisition_skills.services.paper_service import PaperService

# Dependency injection
get_db_dependency = Depends(get_db)

router = APIRouter(prefix="/tags", tags=["Tags"])


# ============================================================
# Tag Routes
# ============================================================


@router.get("", response_model=list[TagResponse])
async def list_tags(
    with_counts: bool = Query(False, description="Include paper counts"),
    db: AsyncSession = get_db_dependency,
) -> list[TagResponse]:
    """List all tags."""
    service = PaperService(db)
    if with_counts:
        return await service.list_tags_with_counts()
    return await service.list_tags()


@router.post("", response_model=TagResponse)
async def create_tag(
    tag: TagCreate,
    db: AsyncSession = get_db_dependency,
) -> TagResponse:
    """Create tag."""
    service = PaperService(db)
    return await service.create_tag(tag)


@router.patch("/{tag_id}", response_model=TagResponse)
async def update_tag(
    tag_id: UUID,
    tag_update: TagUpdate,
    db: AsyncSession = get_db_dependency,
) -> TagResponse:
    """Update tag."""
    service = PaperService(db)
    return await service.update_tag(tag_id, tag_update)


@router.delete("/{tag_id}")
async def delete_tag(
    tag_id: UUID,
    db: AsyncSession = get_db_dependency,
) -> dict:
    """Delete tag."""
    service = PaperService(db)
    await service.delete_tag(tag_id)
    return {"success": True}


# ============================================================
# Paper-Tag Association Routes
# ============================================================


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
