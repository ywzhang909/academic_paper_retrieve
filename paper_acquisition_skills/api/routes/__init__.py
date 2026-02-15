"""Paper Acquisition Skills - API Routes.

This module combines all route blueprints into a single router.
"""

from __future__ import annotations

from fastapi import APIRouter

from paper_acquisition_skills.api.routes import (
    citations,
    collections,
    downloads,
    external,
    papers,
    rss,
    search,
    tags,
)

# Create main API router
api_router = APIRouter(prefix="/api/v1")

# Include all sub-routers
api_router.include_router(papers.router)
api_router.include_router(search.router)
api_router.include_router(tags.router)
api_router.include_router(collections.router)
api_router.include_router(citations.router)
api_router.include_router(downloads.router)
api_router.include_router(external.router)
api_router.include_router(rss.router)
