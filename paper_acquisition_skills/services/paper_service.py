"""Paper Acquisition Skills - Paper Service."""

from __future__ import annotations

import hashlib
import shutil
from pathlib import Path
from uuid import UUID

from fastapi import UploadFile
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from paper_acquisition_skills.core.config import get_settings
from paper_acquisition_skills.core.exceptions import NotFoundError, PDFProcessingError
from paper_acquisition_skills.models.paper import Collection, Paper, PaperTag, Tag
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
from paper_acquisition_skills.skills.metadata_extractor import MetadataExtractor

settings = get_settings()


class PaperService:
    """Paper service."""

    def __init__(self, db: AsyncSession) -> None:
        self.db = db
        self.metadata_extractor = MetadataExtractor()

    async def list_papers(
        self,
        page: int = 1,
        page_size: int = 20,
        status: str | None = None,
        collection_id: UUID | None = None,
        tag_id: UUID | None = None,
        search: str | None = None,
    ) -> PaperListResponse:
        """List papers with filters."""
        query = select(Paper).options(selectinload(Paper.tags))

        if status:
            query = query.where(Paper.status == status)
        if collection_id:
            query = query.join(Paper.collections).where(Collection.id == collection_id)
        if tag_id:
            query = query.join(Paper.tags).where(Tag.id == tag_id)
        if search:
            query = query.where(
                Paper.title.ilike(f"%{search}%")
                | Paper.abstract.ilike(f"%{search}%")
            )

        # Get total count
        count_query = select(func.count()).select_from(query.subquery())
        total = await self.db.scalar(count_query) or 0

        # Get paginated results
        query = query.offset((page - 1) * page_size).limit(page_size)
        result = await self.db.execute(query)
        papers = result.scalars().all()

        return PaperListResponse(
            items=[PaperResponse.model_validate(p) for p in papers],
            total=total,
            page=page,
            page_size=page_size,
        )

    async def get_paper(self, paper_id: UUID) -> PaperResponse:
        """Get paper by ID."""
        query = (
            select(Paper)
            .options(selectinload(Paper.tags))
            .where(Paper.id == paper_id)
        )
        result = await self.db.execute(query)
        paper = result.scalar_one_or_none()

        if not paper:
            raise NotFoundError("Paper", str(paper_id))

        return PaperResponse.model_validate(paper)

    async def update_paper(self, paper_id: UUID, update: PaperUpdate) -> PaperResponse:
        """Update paper."""
        query = select(Paper).where(Paper.id == paper_id)
        result = await self.db.execute(query)
        paper = result.scalar_one_or_none()

        if not paper:
            raise NotFoundError("Paper", str(paper_id))

        # Update fields
        update_data = update.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            if field == "tags":
                # Handle tags separately
                continue
            setattr(paper, field, value)

        await self.db.commit()
        await self.db.refresh(paper)

        return PaperResponse.model_validate(paper)

    async def delete_paper(self, paper_id: UUID) -> None:
        """Delete paper."""
        query = select(Paper).where(Paper.id == paper_id)
        result = await self.db.execute(query)
        paper = result.scalar_one_or_none()

        if not paper:
            raise NotFoundError("Paper", str(paper_id))

        await self.db.delete(paper)
        await self.db.commit()

    async def upload_pdf(
        self,
        file: UploadFile,
        collection_id: UUID | None = None,
    ) -> UploadResponse:
        """Upload PDF file."""
        if not file.filename or not file.filename.endswith(".pdf"):
            return UploadResponse(
                success=False,
                message="Invalid file type. Only PDF files are supported.",
            )

        try:
            # Create upload directory
            upload_dir = Path(settings.upload_dir)
            upload_dir.mkdir(parents=True, exist_ok=True)

            # Generate file hash and path
            content = await file.read()
            file_hash = hashlib.sha256(content).hexdigest()
            file_path = upload_dir / f"{file_hash}.pdf"

            # Check if file already exists
            query = select(Paper).where(Paper.file_hash == file_hash)
            result = await self.db.execute(query)
            existing = result.scalar_one_or_none()

            if existing:
                return UploadResponse(
                    success=True,
                    paper_id=existing.id,
                    message="File already exists in library.",
                )

            # Save file
            with open(file_path, "wb") as f:
                f.write(content)

            # Create paper record
            paper = Paper(
                file_path=str(file_path),
                file_hash=file_hash,
                status="pending",
            )
            self.db.add(paper)
            await self.db.commit()
            await self.db.refresh(paper)

            # Add to collection if specified
            if collection_id:
                coll_query = select(Collection).where(Collection.id == collection_id)
                coll_result = await self.db.execute(coll_query)
                collection = coll_result.scalar_one_or_none()
                if collection:
                    paper.collections.append(collection)
                    await self.db.commit()

            # Trigger metadata extraction asynchronously
            # TODO: Use Celery or Prefect for background processing

            return UploadResponse(
                success=True,
                paper_id=paper.id,
                message="File uploaded successfully. Processing metadata...",
            )

        except Exception as e:
            return UploadResponse(
                success=False,
                message="Failed to upload file.",
                error=str(e),
            )

    async def search(self, query: SearchQuery) -> SearchResponse:
        """Search papers."""
        # TODO: Integrate with Meilisearch
        # For now, use simple database search
        db_query = select(Paper).options(selectinload(Paper.tags))

        if query.q:
            db_query = db_query.where(
                Paper.title.ilike(f"%{query.q}%")
                | Paper.abstract.ilike(f"%{query.q}%")
            )

        # Apply filters
        if query.filters.get("year"):
            db_query = db_query.where(Paper.year == query.filters["year"])
        if query.filters.get("venue"):
            db_query = db_query.where(Paper.venue.ilike(f"%{query.filters['venue']}%"))

        # Get total
        count_query = select(func.count()).select_from(db_query.subquery())
        total = await self.db.scalar(count_query) or 0

        # Paginate
        db_query = db_query.offset((query.page - 1) * query.page_size).limit(
            query.page_size
        )
        result = await self.db.execute(db_query)
        papers = result.scalars().all()

        return SearchResponse(
            query=query.q,
            results=[
                {
                    "paper": PaperResponse.model_validate(p),
                    "score": 1.0,
                    "highlights": None,
                }
                for p in papers
            ],
            total=total,
            page=query.page,
            page_size=query.page_size,
            processing_time_ms=0.0,
        )

    async def list_tags(self) -> list[TagResponse]:
        """List all tags."""
        result = await self.db.execute(select(Tag))
        tags = result.scalars().all()
        return [TagResponse.model_validate(t) for t in tags]

    async def create_tag(self, tag: TagCreate) -> TagResponse:
        """Create tag."""
        db_tag = Tag(**tag.model_dump())
        self.db.add(db_tag)
        await self.db.commit()
        await self.db.refresh(db_tag)
        return TagResponse.model_validate(db_tag)

    async def add_tag_to_paper(self, paper_id: UUID, tag_id: UUID) -> None:
        """Add tag to paper."""
        paper_result = await self.db.execute(
            select(Paper).where(Paper.id == paper_id)
        )
        paper = paper_result.scalar_one_or_none()
        if not paper:
            raise NotFoundError("Paper", str(paper_id))

        tag_result = await self.db.execute(select(Tag).where(Tag.id == tag_id))
        tag = tag_result.scalar_one_or_none()
        if not tag:
            raise NotFoundError("Tag", str(tag_id))

        if tag not in paper.tags:
            paper.tags.append(tag)
            await self.db.commit()

    async def remove_tag_from_paper(self, paper_id: UUID, tag_id: UUID) -> None:
        """Remove tag from paper."""
        paper_result = await self.db.execute(
            select(Paper).where(Paper.id == paper_id)
        )
        paper = paper_result.scalar_one_or_none()
        if not paper:
            raise NotFoundError("Paper", str(paper_id))

        tag_result = await self.db.execute(select(Tag).where(Tag.id == tag_id))
        tag = tag_result.scalar_one_or_none()
        if tag and tag in paper.tags:
            paper.tags.remove(tag)
            await self.db.commit()

    async def list_collections(self) -> list[CollectionResponse]:
        """List all collections."""
        result = await self.db.execute(
            select(Collection).options(selectinload(Collection.papers))
        )
        collections = result.scalars().all()
        return [
            CollectionResponse(
                id=c.id,
                name=c.name,
                description=c.description,
                parent_id=c.parent_id,
                created_at=c.created_at,
                updated_at=c.updated_at,
                paper_count=len(c.papers),
            )
            for c in collections
        ]

    async def create_collection(
        self,
        collection: CollectionCreate,
    ) -> CollectionResponse:
        """Create collection."""
        db_collection = Collection(**collection.model_dump())
        self.db.add(db_collection)
        await self.db.commit()
        await self.db.refresh(db_collection)
        return CollectionResponse(
            id=db_collection.id,
            name=db_collection.name,
            description=db_collection.description,
            parent_id=db_collection.parent_id,
            created_at=db_collection.created_at,
            updated_at=db_collection.updated_at,
            paper_count=0,
        )

    async def add_paper_to_collection(self, collection_id: UUID, paper_id: UUID) -> None:
        """Add paper to collection."""
        coll_result = await self.db.execute(
            select(Collection).where(Collection.id == collection_id)
        )
        collection = coll_result.scalar_one_or_none()
        if not collection:
            raise NotFoundError("Collection", str(collection_id))

        paper_result = await self.db.execute(
            select(Paper).where(Paper.id == paper_id)
        )
        paper = paper_result.scalar_one_or_none()
        if not paper:
            raise NotFoundError("Paper", str(paper_id))

        if paper not in collection.papers:
            collection.papers.append(paper)
            await self.db.commit()

    async def remove_paper_from_collection(
        self,
        collection_id: UUID,
        paper_id: UUID,
    ) -> None:
        """Remove paper from collection."""
        coll_result = await self.db.execute(
            select(Collection).where(Collection.id == collection_id)
        )
        collection = coll_result.scalar_one_or_none()
        if not collection:
            raise NotFoundError("Collection", str(collection_id))

        paper_result = await self.db.execute(
            select(Paper).where(Paper.id == paper_id)
        )
        paper = paper_result.scalar_one_or_none()
        if paper and paper in collection.papers:
            collection.papers.remove(paper)
            await self.db.commit()
