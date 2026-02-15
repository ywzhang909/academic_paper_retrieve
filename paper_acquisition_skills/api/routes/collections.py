"""Paper Acquisition Skills - Collections API Routes."""

from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from paper_acquisition_skills.db.session import get_db
from paper_acquisition_skills.models.schemas import (
    CollectionCreate,
    CollectionResponse,
    CollectionUpdate,
)
from paper_acquisition_skills.services.paper_service import PaperService

# Dependency injection
get_db_dependency = Depends(get_db)

router = APIRouter(prefix="/collections", tags=["Collections"])


# ============================================================
# Collection Routes
# ============================================================


@router.get("", response_model=list[CollectionResponse])
async def list_collections(
    search: str | None = Query(None, description="Search collections by name"),
    db: AsyncSession = get_db_dependency,
) -> list[CollectionResponse]:
    """List all collections."""
    service = PaperService(db)
    return await service.list_collections(search=search)


@router.get("/recommendations", response_model=list[CollectionResponse])
async def get_collection_recommendations(
    limit: int = Query(10, ge=1, le=50),
    db: AsyncSession = get_db_dependency,
) -> list[CollectionResponse]:
    """Get recommended collections based on activity."""
    service = PaperService(db)
    return await service.get_collection_recommendations(limit)


@router.post("", response_model=CollectionResponse)
async def create_collection(
    collection: CollectionCreate,
    db: AsyncSession = get_db_dependency,
) -> CollectionResponse:
    """Create collection."""
    service = PaperService(db)
    return await service.create_collection(collection)


@router.patch("/{collection_id}", response_model=CollectionResponse)
async def update_collection(
    collection_id: UUID,
    update: CollectionUpdate,
    db: AsyncSession = get_db_dependency,
) -> CollectionResponse:
    """Update collection."""
    service = PaperService(db)
    return await service.update_collection(collection_id, update)


@router.delete("/{collection_id}")
async def delete_collection(
    collection_id: UUID,
    db: AsyncSession = get_db_dependency,
) -> dict:
    """Delete collection."""
    service = PaperService(db)
    await service.delete_collection(collection_id)
    return {"success": True}


# ============================================================
# Paper-Collection Association Routes
# ============================================================


@router.post("/{collection_id}/papers/{paper_id}")
async def add_paper_to_collection(
    collection_id: UUID,
    paper_id: UUID,
    db: AsyncSession = get_db_dependency,
) -> dict:
    """Add paper to collection."""
    service = PaperService(db)
    await service.add_paper_to_collection(collection_id, paper_id)
    return {"success": True}


@router.delete("/{collection_id}/papers/{paper_id}")
async def remove_paper_from_collection(
    collection_id: UUID,
    paper_id: UUID,
    db: AsyncSession = get_db_dependency,
) -> dict:
    """Remove paper from collection."""
    service = PaperService(db)
    await service.remove_paper_from_collection(collection_id, paper_id)
    return {"success": True}
