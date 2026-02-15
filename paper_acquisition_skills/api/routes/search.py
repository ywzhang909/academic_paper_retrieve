"""Paper Acquisition Skills - Search API Routes."""

from __future__ import annotations

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from paper_acquisition_skills.db.session import get_db
from paper_acquisition_skills.models.schemas import (
    SearchFiltersResponse,
    SearchQuery,
    SearchResponse,
)
from paper_acquisition_skills.services.paper_service import PaperService

# Dependency injection
get_db_dependency = Depends(get_db)

router = APIRouter(prefix="/search", tags=["Search"])


# ============================================================
# Search Routes
# ============================================================


@router.post("", response_model=SearchResponse)
async def search_papers(
    query: SearchQuery,
    db: AsyncSession = get_db_dependency,
) -> SearchResponse:
    """Search papers."""
    service = PaperService(db)
    return await service.search(query)


@router.get("/suggestions")
async def search_suggestions(
    q: str = Query(..., min_length=1),
    limit: int = Query(10, ge=1, le=20),
) -> list[dict]:
    """Get search suggestions."""
    # TODO: Implement search suggestions
    return []


@router.get("/filters", response_model=SearchFiltersResponse)
async def get_search_filters() -> SearchFiltersResponse:
    """Get available search filters."""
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
