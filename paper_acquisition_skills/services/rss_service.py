"""Paper Acquisition Skills - RSS Feed Service.

This module provides RSS/Atom feed fetching and parsing for academic journals.
"""

from __future__ import annotations

import re
from datetime import datetime
from typing import Any
from uuid import UUID

import feedparser
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from paper_acquisition_skills.models.paper import RSSEntry, RSSFeed


class RSSService:
    """Service for managing RSS feed subscriptions."""

    def __init__(self, db: AsyncSession) -> None:
        """Initialize RSS service.
        
        Args:
            db: Database session
        """
        self.db = db

    # ============================================================
    # Feed CRUD Operations
    # ============================================================

    async def create_feed(
        self,
        name: str,
        url: str,
        feed_type: str = "journal",
        venue: str | None = None,
        description: str | None = None,
        fetch_interval_minutes: int = 60,
    ) -> RSSFeed:
        """Create a new RSS feed subscription.
        
        Args:
            name: Feed name
            url: Feed URL
            feed_type: Type of feed (journal, arxiv, conference)
            venue: Associated venue/journal name
            description: Feed description
            fetch_interval_minutes: How often to fetch (in minutes)
            
        Returns:
            Created RSSFeed object
        """
        feed = RSSFeed(
            name=name,
            url=url,
            feed_type=feed_type,
            venue=venue,
            description=description,
            fetch_interval_minutes=fetch_interval_minutes,
        )
        self.db.add(feed)
        await self.db.commit()
        await self.db.refresh(feed)
        return feed

    async def get_feed(self, feed_id: UUID) -> RSSFeed | None:
        """Get RSS feed by ID.
        
        Args:
            feed_id: Feed UUID
            
        Returns:
            RSSFeed object or None
        """
        result = await self.db.execute(
            select(RSSFeed)
            .options(selectinload(RSSFeed.entries))
            .where(RSSFeed.id == feed_id)
        )
        return result.scalar_one_or_none()

    async def get_feed_by_url(self, url: str) -> RSSFeed | None:
        """Get RSS feed by URL.
        
        Args:
            url: Feed URL
            
        Returns:
            RSSFeed object or None
        """
        result = await self.db.execute(
            select(RSSFeed).where(RSSFeed.url == url)
        )
        return result.scalar_one_or_none()

    async def list_feeds(
        self,
        feed_type: str | None = None,
        is_active: bool | None = None,
    ) -> list[RSSFeed]:
        """List all RSS feeds.
        
        Args:
            feed_type: Filter by feed type
            is_active: Filter by active status
            
        Returns:
            List of RSSFeed objects
        """
        query = select(RSSFeed)

        if feed_type is not None:
            query = query.where(RSSFeed.feed_type == feed_type)
        if is_active is not None:
            query = query.where(RSSFeed.is_active == is_active)

        result = await self.db.execute(query)
        return list(result.scalars().all())

    async def update_feed(
        self,
        feed_id: UUID,
        **kwargs: Any,
    ) -> RSSFeed | None:
        """Update RSS feed.
        
        Args:
            feed_id: Feed UUID
            **kwargs: Fields to update
            
        Returns:
            Updated RSSFeed object or None
        """
        feed = await self.get_feed(feed_id)
        if feed is None:
            return None

        for key, value in kwargs.items():
            if hasattr(feed, key):
                setattr(feed, key, value)

        await self.db.commit()
        await self.db.refresh(feed)
        return feed

    async def delete_feed(self, feed_id: UUID) -> bool:
        """Delete RSS feed and all its entries.
        
        Args:
            feed_id: Feed UUID
            
        Returns:
            True if deleted
        """
        feed = await self.get_feed(feed_id)
        if feed is None:
            return False

        await self.db.delete(feed)
        await self.db.commit()
        return True

    # ============================================================
    # Feed Fetching
    # ============================================================

    async def fetch_feed(self, feed_id: UUID) -> dict[str, Any]:
        """Fetch and parse an RSS feed.
        
        Args:
            feed_id: Feed UUID
            
        Returns:
            Dict with new_entries, updated_entries, errors counts
        """
        feed = await self.get_feed(feed_id)
        if feed is None:
            return {"error": "Feed not found", "new_entries": 0}

        try:
            # Parse the feed
            parsed = feedparser.parse(feed.url)

            if parsed.bozo and not parsed.entries:
                return {
                    "error": f"Failed to parse feed: {parsed.bozo_exception}",
                    "new_entries": 0,
                }

            new_entries = 0
            updated_entries = 0
            errors = []

            for entry in parsed.entries:
                try:
                    result = await self._process_entry(feed, entry)
                    if result == "new":
                        new_entries += 1
                    elif result == "updated":
                        updated_entries += 1
                except Exception as e:
                    errors.append(f"Error processing entry: {str(e)}")

            # Update last_fetched_at
            feed.last_fetched_at = datetime.utcnow()
            await self.db.commit()

            return {
                "feed_id": feed_id,
                "new_entries": new_entries,
                "updated_entries": updated_entries,
                "errors": errors,
            }

        except Exception as e:
            return {
                "feed_id": feed_id,
                "error": str(e),
                "new_entries": 0,
                "updated_entries": 0,
            }

    async def fetch_all_feeds(self) -> list[dict[str, Any]]:
        """Fetch all active RSS feeds.
        
        Returns:
            List of fetch results for each feed
        """
        feeds = await self.list_feeds(is_active=True)
        results = []

        for feed in feeds:
            result = await self.fetch_feed(feed.id)
            results.append(result)

        return results

    async def _process_entry(
        self,
        feed: RSSFeed,
        entry: feedparser.FeedEntryParser,
    ) -> str:
        """Process a single feed entry.
        
        Args:
            feed: RSSFeed object
            entry: Parsed feed entry
            
        Returns:
            "new", "updated", or "skip"
        """
        # Extract GUID
        guid = entry.get("id") or entry.get("link") or entry.get("title", "")

        # Check if entry already exists
        result = await self.db.execute(
            select(RSSEntry)
            .where(RSSEntry.feed_id == feed.id)
            .where(RSSEntry.guid == guid)
        )
        existing = result.scalar_one_or_none()

        # Extract metadata
        title = entry.get("title", "Untitled")
        link = entry.get("link")
        description = entry.get("summary") or entry.get("description", "")
        content = entry.get("content", [{}])[0].get("value") if entry.get("content") else None
        author = entry.get("author")

        # Parse dates
        published = self._parse_date(entry.get("published"))
        updated = self._parse_date(entry.get("updated"))

        # Extract DOI and arXiv ID
        doi = self._extract_doi(entry)
        arxiv_id = self._extract_arxiv_id(entry)

        if existing:
            # Update existing entry if changed
            has_changes = (
                existing.title != title or
                existing.description != description or
                existing.doi != doi or
                existing.arxiv_id != arxiv_id
            )
            if has_changes:
                existing.title = title
                existing.description = description
                existing.content = content
                existing.author = author
                existing.doi = doi
                existing.arxiv_id = arxiv_id
                existing.updated = updated
                await self.db.commit()
                return "updated"
            return "skip"

        # Create new entry
        rss_entry = RSSEntry(
            feed_id=feed.id,
            guid=guid,
            title=title,
            link=link,
            description=description,
            content=content,
            author=author,
            published=published,
            updated=updated,
            doi=doi,
            arxiv_id=arxiv_id,
        )
        self.db.add(rss_entry)
        await self.db.commit()
        return "new"

    def _extract_doi(self, entry: feedparser.FeedEntryParser) -> str | None:
        """Extract DOI from entry.
        
        Args:
            entry: Feed entry
            
        Returns:
            DOI string or None
        """
        # Try to find DOI in various fields
        text = " ".join([
            entry.get("title", ""),
            entry.get("summary", ""),
            entry.get("description", ""),
        ])

        # DOI pattern: 10.xxxx/xxxxx
        doi_match = re.search(r"10\.\d{4,}/[^\s]+", text)
        if doi_match:
            return doi_match.group(0).rstrip(".,;")

        return None

    def _extract_arxiv_id(self, entry: feedparser.FeedEntryParser) -> str | None:
        """Extract arXiv ID from entry.
        
        Args:
            entry: Feed entry
            
        Returns:
            arXiv ID or None
        """
        text = " ".join([
            entry.get("title", ""),
            entry.get("summary", ""),
            entry.get("description", ""),
            entry.get("link", ""),
        ])

        # arXiv pattern: arXiv:xxxx.xxxx or xxxx.xxxx
        arxiv_match = re.search(r"(?:arXiv:)?(\d{4}\.\d{4,5})(?:v\d+)?", text)
        if arxiv_match:
            return arxiv_match.group(1)

        return None

    def _parse_date(self, date_str: str | None) -> datetime | None:
        """Parse date string to datetime.
        
        Args:
            date_str: Date string
            
        Returns:
            datetime object or None
        """
        if not date_str:
            return None

        try:
            # Try common date formats
            for fmt in [
                "%a, %d %b %Y %H:%M:%S %z",
                "%Y-%m-%dT%H:%M:%S%z",
                "%Y-%m-%d %H:%M:%S",
                "%Y-%m-%d",
            ]:
                try:
                    return datetime.strptime(date_str.strip(), fmt)
                except ValueError:
                    continue

            # Let feedparser try
            parsed = feedparser._parse_date(date_str)
            if parsed:
                return datetime(*parsed[:6])

        except Exception:
            pass

        return None

    # ============================================================
    # Entry Operations
    # ============================================================

    async def list_entries(
        self,
        feed_id: UUID | None = None,
        is_read: bool | None = None,
        is_saved: bool | None = None,
        page: int = 1,
        page_size: int = 20,
    ) -> tuple[list[RSSEntry], int]:
        """List RSS entries with filters.
        
        Args:
            feed_id: Filter by feed
            is_read: Filter by read status
            is_saved: Filter by saved status
            page: Page number
            page_size: Page size
            
        Returns:
            Tuple of (entries, total_count)
        """
        query = select(RSSEntry)
        count_query = select(RSSEntry)

        if feed_id is not None:
            query = query.where(RSSEntry.feed_id == feed_id)
            count_query = count_query.where(RSSEntry.feed_id == feed_id)
        if is_read is not None:
            query = query.where(RSSEntry.is_read == is_read)
            count_query = count_query.where(RSSEntry.is_read == is_read)
        if is_saved is not None:
            query = query.where(RSSEntry.is_saved == is_saved)
            count_query = count_query.where(RSSEntry.is_saved == is_saved)

        # Get total count
        count_result = await self.db.execute(count_query)
        total = len(count_result.scalars().all())

        # Get paginated results
        query = query.order_by(RSSEntry.published.desc())
        query = query.offset((page - 1) * page_size).limit(page_size)

        result = await self.db.execute(query)
        entries = list(result.scalars().all())

        return entries, total

    async def get_entry(self, entry_id: UUID) -> RSSEntry | None:
        """Get RSS entry by ID.
        
        Args:
            entry_id: Entry UUID
            
        Returns:
            RSSEntry object or None
        """
        result = await self.db.execute(
            select(RSSEntry)
            .options(selectinload(RSSEntry.feed))
            .where(RSSEntry.id == entry_id)
        )
        return result.scalar_one_or_none()

    async def mark_as_read(self, entry_id: UUID) -> RSSEntry | None:
        """Mark entry as read.
        
        Args:
            entry_id: Entry UUID
            
        Returns:
            Updated RSSEntry or None
        """
        entry = await self.get_entry(entry_id)
        if entry:
            entry.is_read = True
            await self.db.commit()
            await self.db.refresh(entry)
        return entry

    async def mark_as_unread(self, entry_id: UUID) -> RSSEntry | None:
        """Mark entry as unread.
        
        Args:
            entry_id: Entry UUID
            
        Returns:
            Updated RSSEntry or None
        """
        entry = await self.get_entry(entry_id)
        if entry:
            entry.is_read = False
            await self.db.commit()
            await self.db.refresh(entry)
        return entry

    async def get_unread_count(self, feed_id: UUID | None = None) -> int:
        """Get count of unread entries.
        
        Args:
            feed_id: Filter by feed (optional)
            
        Returns:
            Count of unread entries
        """
        query = select(RSSEntry).where(RSSEntry.is_read == False)

        if feed_id is not None:
            query = query.where(RSSEntry.feed_id == feed_id)

        result = await self.db.execute(query)
        return len(result.scalars().all())

    # ============================================================
    # Integration with Paper Library
    # ============================================================

    async def save_entry_to_library(
        self,
        entry_id: UUID,
    ) -> dict[str, Any]:
        """Save RSS entry to paper library.
        
        This creates a paper record from the RSS entry metadata.
        
        Args:
            entry_id: RSS entry UUID
            
        Returns:
            Dict with paper_id or error
        """
        from paper_acquisition_skills.services.paper_service import PaperService

        entry = await self.get_entry(entry_id)
        if entry is None:
            return {"error": "Entry not found"}

        if entry.is_saved:
            return {"error": "Entry already saved", "paper_id": str(entry.paper_id)}

        # Create paper from entry
        paper_service = PaperService(self.db)

        # Build paper data
        paper_data = {
            "title": entry.title,
            "abstract": entry.description,
            "doi": entry.doi,
            "arxiv_id": entry.arxiv_id,
            "source_url": entry.link,
        }

        # Add author if available
        if entry.author:
            paper_data["authors"] = [{"name": entry.author}]

        # Add venue from feed
        if entry.feed.venue:
            paper_data["venue"] = entry.feed.venue

        # Add year from published date
        if entry.published:
            paper_data["year"] = entry.published.year

        try:
            # Use paper service to create paper
            from paper_acquisition_skills.models.schemas import PaperCreate
            paper = await paper_service._create_paper(PaperCreate(**paper_data))

            # Update entry
            entry.is_saved = True
            entry.paper_id = paper.id
            await self.db.commit()

            return {"success": True, "paper_id": str(paper.id)}
        except Exception as e:
            return {"error": str(e)}
