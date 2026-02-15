"""Paper Acquisition Skills - RSS API Routes."""

from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from paper_acquisition_skills.db.session import get_db
from paper_acquisition_skills.models.paper import RSSFeed
from paper_acquisition_skills.models.schemas import (
    RSSEntryListResponse,
    RSSEntryResponse,
    RSSFeedCreate,
    RSSFeedEntriesResponse,
    RSSFeedResponse,
    RSSFeedUpdate,
)
from paper_acquisition_skills.services.rss_service import RSSService

# Dependency injection
get_db_dependency = Depends(get_db)

router = APIRouter(prefix="/rss", tags=["RSS Feeds"])


# ============================================================
# RSS Presets
# ============================================================


@router.get("/presets")
async def get_rss_presets() -> list[dict]:
    """Get preset RSS feed configurations for popular journals."""
    from paper_acquisition_skills.services.rss_presets import RSS_PRESETS
    return RSS_PRESETS


# ============================================================
# RSS Feed CRUD Routes
# ============================================================


@router.post("/feeds", response_model=RSSFeedResponse)
async def create_rss_feed(
    feed: RSSFeedCreate,
    db: AsyncSession = get_db_dependency,
) -> RSSFeedResponse:
    """Create a new RSS feed subscription."""
    service = RSSService(db)
    return await service.create_feed(
        name=feed.name,
        url=feed.url,
        feed_type=feed.feed_type or "journal",
        venue=feed.venue,
        description=feed.description,
        fetch_interval_minutes=feed.fetch_interval_minutes or 60,
    )


@router.get("/feeds", response_model=list[RSSFeedResponse])
async def list_rss_feeds(
    feed_type: str | None = Query(None, description="Filter by feed type"),
    is_active: bool | None = Query(None, description="Filter by active status"),
    db: AsyncSession = get_db_dependency,
) -> list[RSSFeedResponse]:
    """List all RSS feed subscriptions."""
    service = RSSService(db)
    feeds = await service.list_feeds(feed_type=feed_type, is_active=is_active)

    result = []
    for feed in feeds:
        feed: RSSFeed = feed
        entry_count = len(feed.entries) if feed.entries else 0
        unread_count = sum(1 for e in (feed.entries or []) if not e.is_read)
        response = RSSFeedResponse(
            id=feed.id,
            name=feed.name,
            url=feed.url,
            feed_type=feed.feed_type,
            venue=feed.venue,
            description=feed.description,
            fetch_interval_minutes=feed.fetch_interval_minutes,
            is_active=feed.is_active,
            last_fetched_at=feed.last_fetched_at,
            created_at=feed.created_at,
            updated_at=feed.updated_at,
            entry_count=entry_count,
            unread_count=unread_count,
        )
        result.append(response)

    return result


@router.get("/feeds/{feed_id}", response_model=RSSFeedEntriesResponse)
async def get_rss_feed(
    feed_id: UUID,
    db: AsyncSession = get_db_dependency,
) -> RSSFeedEntriesResponse:
    """Get RSS feed with its entries."""
    service = RSSService(db)
    feed = await service.get_feed(feed_id)
    if feed is None:
        raise HTTPException(status_code=404, detail="Feed not found")

    entries, total = await service.list_entries(feed_id=feed_id, page=1, page_size=50)

    entry_count = len(feed.entries) if feed.entries else 0
    unread_count = sum(1 for e in (feed.entries or []) if not e.is_read)

    feed_response = RSSFeedResponse(
        id=feed.id,
        name=feed.name,
        url=feed.url,
        feed_type=feed.feed_type,
        venue=feed.venue,
        description=feed.description,
        fetch_interval_minutes=feed.fetch_interval_minutes,
        is_active=feed.is_active,
        last_fetched_at=feed.last_fetched_at,
        created_at=feed.created_at,
        updated_at=feed.updated_at,
        entry_count=entry_count,
        unread_count=unread_count,
    )

    entry_responses = [
        RSSEntryResponse(
            id=e.id,
            feed_id=e.feed_id,
            guid=e.guid,
            title=e.title,
            link=e.link,
            description=e.description,
            content=e.content,
            author=e.author,
            published=e.published,
            updated=e.updated,
            doi=e.doi,
            arxiv_id=e.arxiv_id,
            is_read=e.is_read,
            is_saved=e.is_saved,
            paper_id=e.paper_id,
            created_at=e.created_at,
        )
        for e in entries
    ]

    return RSSFeedEntriesResponse(
        feed=feed_response,
        entries=entry_responses,
        total_entries=total,
    )


@router.patch("/feeds/{feed_id}", response_model=RSSFeedResponse)
async def update_rss_feed(
    feed_id: UUID,
    update: RSSFeedUpdate,
    db: AsyncSession = get_db_dependency,
) -> RSSFeedResponse:
    """Update RSS feed."""
    service = RSSService(db)
    update_data = update.model_dump(exclude_unset=True)
    feed = await service.update_feed(feed_id, **update_data)
    if feed is None:
        raise HTTPException(status_code=404, detail="Feed not found")

    entry_count = len(feed.entries) if feed.entries else 0
    unread_count = sum(1 for e in (feed.entries or []) if not e.is_read)

    return RSSFeedResponse(
        id=feed.id,
        name=feed.name,
        url=feed.url,
        feed_type=feed.feed_type,
        venue=feed.venue,
        description=feed.description,
        fetch_interval_minutes=feed.fetch_interval_minutes,
        is_active=feed.is_active,
        last_fetched_at=feed.last_fetched_at,
        created_at=feed.created_at,
        updated_at=feed.updated_at,
        entry_count=entry_count,
        unread_count=unread_count,
    )


@router.delete("/feeds/{feed_id}")
async def delete_rss_feed(
    feed_id: UUID,
    db: AsyncSession = get_db_dependency,
) -> dict:
    """Delete RSS feed and all its entries."""
    service = RSSService(db)
    success = await service.delete_feed(feed_id)
    if not success:
        raise HTTPException(status_code=404, detail="Feed not found")
    return {"success": True}


# ============================================================
# RSS Feed Fetching
# ============================================================


@router.post("/feeds/{feed_id}/fetch")
async def fetch_rss_feed(
    feed_id: UUID,
    db: AsyncSession = get_db_dependency,
) -> dict:
    """Fetch and parse an RSS feed."""
    service = RSSService(db)
    result = await service.fetch_feed(feed_id)
    if "error" in result and result.get("new_entries") == 0:
        raise HTTPException(status_code=400, detail=result.get("error", "Failed to fetch feed"))
    return result


@router.post("/feeds/fetch-all")
async def fetch_all_rss_feeds(
    db: AsyncSession = get_db_dependency,
) -> list[dict]:
    """Fetch all active RSS feeds."""
    service = RSSService(db)
    return await service.fetch_all_feeds()


# ============================================================
# RSS Entry Routes
# ============================================================


@router.get("/entries", response_model=RSSEntryListResponse)
async def list_rss_entries(
    feed_id: UUID | None = Query(None, description="Filter by feed"),
    is_read: bool | None = Query(None, description="Filter by read status"),
    is_saved: bool | None = Query(None, description="Filter by saved status"),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = get_db_dependency,
) -> RSSEntryListResponse:
    """List RSS entries with filters."""
    service = RSSService(db)
    entries, total = await service.list_entries(
        feed_id=feed_id,
        is_read=is_read,
        is_saved=is_saved,
        page=page,
        page_size=page_size,
    )

    entry_responses = [
        RSSEntryResponse(
            id=e.id,
            feed_id=e.feed_id,
            guid=e.guid,
            title=e.title,
            link=e.link,
            description=e.description,
            content=e.content,
            author=e.author,
            published=e.published,
            updated=e.updated,
            doi=e.doi,
            arxiv_id=e.arxiv_id,
            is_read=e.is_read,
            is_saved=e.is_saved,
            paper_id=e.paper_id,
            created_at=e.created_at,
        )
        for e in entries
    ]

    return RSSEntryListResponse(
        items=entry_responses,
        total=total,
        page=page,
        page_size=page_size,
        feed_id=feed_id,
    )


@router.get("/entries/{entry_id}", response_model=RSSEntryResponse)
async def get_rss_entry(
    entry_id: UUID,
    db: AsyncSession = get_db_dependency,
) -> RSSEntryResponse:
    """Get RSS entry by ID."""
    service = RSSService(db)
    entry = await service.get_entry(entry_id)
    if entry is None:
        raise HTTPException(status_code=404, detail="Entry not found")

    return RSSEntryResponse(
        id=entry.id,
        feed_id=entry.feed_id,
        guid=entry.guid,
        title=entry.title,
        link=entry.link,
        description=entry.description,
        content=entry.content,
        author=entry.author,
        published=entry.published,
        updated=entry.updated,
        doi=entry.doi,
        arxiv_id=entry.arxiv_id,
        is_read=entry.is_read,
        is_saved=entry.is_saved,
        paper_id=entry.paper_id,
        created_at=entry.created_at,
    )


@router.post("/entries/{entry_id}/read")
async def mark_entry_read(
    entry_id: UUID,
    db: AsyncSession = get_db_dependency,
) -> dict:
    """Mark RSS entry as read."""
    service = RSSService(db)
    entry = await service.mark_as_read(entry_id)
    if entry is None:
        raise HTTPException(status_code=404, detail="Entry not found")
    return {"success": True}


@router.delete("/entries/{entry_id}/read")
async def mark_entry_unread(
    entry_id: UUID,
    db: AsyncSession = get_db_dependency,
) -> dict:
    """Mark RSS entry as unread."""
    service = RSSService(db)
    entry = await service.mark_as_unread(entry_id)
    if entry is None:
        raise HTTPException(status_code=404, detail="Entry not found")
    return {"success": True}


@router.post("/entries/{entry_id}/save")
async def save_entry_to_library(
    entry_id: UUID,
    db: AsyncSession = get_db_dependency,
) -> dict:
    """Save RSS entry to paper library."""
    service = RSSService(db)
    result = await service.save_entry_to_library(entry_id)
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    return result


@router.get("/unread-count")
async def get_unread_count(
    feed_id: UUID | None = Query(None),
    db: AsyncSession = get_db_dependency,
) -> dict:
    """Get count of unread entries."""
    service = RSSService(db)
    count = await service.get_unread_count(feed_id)
    return {"unread_count": count, "feed_id": str(feed_id) if feed_id else None}
