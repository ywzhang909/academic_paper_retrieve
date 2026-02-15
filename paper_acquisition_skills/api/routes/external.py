"""Paper Acquisition Skills - External Search API Routes."""

from __future__ import annotations

from fastapi import APIRouter, Query

from paper_acquisition_skills.services.search_service import SearchService

router = APIRouter(prefix="/external", tags=["External Search"])


# ============================================================
# External Search Routes
# ============================================================


@router.get("/search")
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


@router.get("/search/suggestions")
async def get_search_suggestions(
    q: str = Query(..., min_length=1),
    limit: int = Query(10, ge=1, le=20),
) -> list[str]:
    """Get search suggestions."""
    service = SearchService()
    return await service.get_suggestions(q, limit)
