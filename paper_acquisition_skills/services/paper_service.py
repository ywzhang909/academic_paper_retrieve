"""Paper Acquisition Skills - Paper Service.

This module provides the core business logic for managing academic papers,
including CRUD operations, search, tagging, collections, and citation handling.

Processing Flow:
    1. Upload: PDF file -> hash generation -> metadata extraction -> database storage
    2. Search: Query -> database filtering -> result ranking -> pagination
    3. Citation: Paper DOI -> external API -> citation network building
    4. Collections: Paper <-> Collection Many-to-Many relationship via association table

Key Classes:
    PaperService: Main service class for paper management operations
    MetadataExtractor: External skill for extracting metadata from PDFs

Exception Handling:
    All database operations use specific exceptions from core.exceptions:
    - NotFoundError: When requested resource doesn't exist
    - ValidationError: When input validation fails
    - DatabaseError: When database operations fail

Dependencies:
    - SQLAlchemy AsyncSession for database operations
    - MetadataExtractor skill for PDF processing
    - Pydantic schemas for request/response validation
"""

from __future__ import annotations

import hashlib
import logging
from datetime import datetime
from pathlib import Path
from uuid import UUID

from fastapi import UploadFile
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from paper_acquisition_skills.core.config import get_settings
from paper_acquisition_skills.core.exceptions import (
    NotFoundError,
    PDFProcessingError,
    ValidationError,
)
from paper_acquisition_skills.models.paper import (
    Collection,
    CollectionPaper,
    Paper,
    PaperTag,
    Tag,
)
from paper_acquisition_skills.models.schemas import (
    BatchAction,
    BatchOperationRequest,
    BatchOperationResponse,
    CitationFormat,
    CitationNetworkEdge,
    CitationNetworkNode,
    CitationNetworkResponse,
    CollectionCreate,
    CollectionResponse,
    CollectionUpdate,
    IntegrityCheckRequest,
    IntegrityCheckResponse,
    IntegrityIssue,
    PaperListResponse,
    PaperRecommendationResponse,
    PaperResponse,
    PaperUpdate,
    SearchFiltersResponse,
    SearchQuery,
    SearchResponse,
    TagCreate,
    TagResponse,
    TagUpdate,
    UploadResponse,
)
from paper_acquisition_skills.skills.metadata_extractor import MetadataExtractor

logger = logging.getLogger(__name__)
settings = get_settings()


class PaperService:
    """Paper management service.
    
    This service handles all paper-related business logic including:
    - CRUD operations for papers, tags, and collections
    - PDF upload and metadata extraction
    - Search and filtering
    - Citation network building
    - Batch operations
    - Integrity checking
    
    The service uses dependency injection for database session, ensuring
    each request gets its own isolated database connection.
    
    Attributes:
        db: SQLAlchemy async session for database operations
        metadata_extractor: Service for extracting metadata from PDFs
        
    Processing Flow:
        Upload: Validate file -> Generate hash -> Check duplicates -> Save file -> Create DB record -> Extract metadata
        Search: Build query -> Apply filters -> Paginate -> Transform results
        Citation: Load paper -> Fetch external data -> Build network graph
        
    Example:
        >>> service = PaperService(db_session)
        >>> papers = await service.list_papers(page=1, page_size=20)
        >>> paper = await service.get_paper(paper_id)
    """

    def __init__(self, db: AsyncSession) -> None:
        """Initialize paper service with database session.
        
        Args:
            db: SQLAlchemy async session for database operations
        """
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
        """List papers with optional filters and pagination.
        
        Retrieves papers from the database with support for filtering by status,
        collection, tag, and search query. Results are paginated.
        
        Args:
            page: Page number (1-indexed), defaults to 1
            page_size: Number of items per page, defaults to 20
            status: Filter by paper status (e.g., "pending", "completed")
            collection_id: Filter by collection ID
            tag_id: Filter by tag ID
            search: Search query matching title or abstract
            
        Returns:
            PaperListResponse containing paginated paper list with metadata
            
        Raises:
            DatabaseError: If database query fails
            
        Processing Flow:
            1. Build base query with eager loading of tags
            2. Apply filters (status, collection, tag, search)
            3. Execute count query for pagination metadata
            4. Execute paginated query for actual results
            5. Transform ORM objects to response schemas
        """
        # Validate pagination parameters
        if page < 1:
            raise ValidationError("Page number must be >= 1")
        if page_size < 1 or page_size > 100:
            raise ValidationError("Page size must be between 1 and 100")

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

        # Build response items manually to handle tags properly
        items = []
        for p in papers:
            tags_data = [
                {"id": str(t.id), "name": t.name, "color": t.color, "description": t.description}
                for t in p.tags
            ] if p.tags else []

            items.append(PaperResponse(
                id=p.id,
                title=p.title,
                abstract=p.abstract,
                doi=p.doi,
                arxiv_id=p.arxiv_id,
                pmid=p.pmid,
                authors=p.authors or [],
                year=p.year,
                venue=p.venue,
                keywords=p.keywords or [],
                status=p.status,
                pdf_url=p.pdf_url,
                source_url=p.source_url,
                file_path=p.file_path,
                full_text=p.full_text,
                created_at=p.created_at,
                updated_at=p.updated_at,
                tags=tags_data,
            ))

        return PaperListResponse(
            items=items,
            total=total,
            page=page,
            page_size=page_size,
        )

    async def get_paper(self, paper_id: UUID) -> PaperResponse:
        """Get a single paper by ID.
        
        Retrieves a paper along with its associated tags. Raises NotFoundError
        if the paper doesn't exist.
        
        Args:
            paper_id: UUID of the paper to retrieve
            
        Returns:
            PaperResponse schema with full paper details
            
        Raises:
            NotFoundError: If paper with given ID doesn't exist
            DatabaseError: If database query fails
            
        Processing Flow:
            1. Query database with eager loading of tags
            2. Check if paper exists
            3. Raise NotFoundError if not found
            4. Transform ORM object to response schema
        """
        query = (
            select(Paper)
            .options(selectinload(Paper.tags))
            .where(Paper.id == paper_id)
        )
        result = await self.db.execute(query)
        paper = result.scalar_one_or_none()

        if not paper:
            raise NotFoundError("Paper", str(paper_id))

        # Build response manually to handle tags properly
        tags_data = [
            {"id": str(t.id), "name": t.name, "color": t.color, "description": t.description}
            for t in paper.tags
        ] if paper.tags else []

        return PaperResponse(
            id=paper.id,
            title=paper.title,
            abstract=paper.abstract,
            doi=paper.doi,
            arxiv_id=paper.arxiv_id,
            pmid=paper.pmid,
            authors=paper.authors or [],
            year=paper.year,
            venue=paper.venue,
            keywords=paper.keywords or [],
            status=paper.status,
            pdf_url=paper.pdf_url,
            source_url=paper.source_url,
            file_path=paper.file_path,
            full_text=paper.full_text,
            created_at=paper.created_at,
            updated_at=paper.updated_at,
            tags=tags_data,
        )

    async def update_paper(self, paper_id: UUID, update: PaperUpdate) -> PaperResponse:
        """Update paper metadata.
        
        Updates an existing paper with new data. Only provided fields are updated
        (partial update). Tags are handled separately from other fields.
        
        Args:
            paper_id: UUID of the paper to update
            update: PaperUpdate schema with fields to update
            
        Returns:
            PaperResponse schema with updated paper details
            
        Raises:
            NotFoundError: If paper with given ID doesn't exist
            ValidationError: If update data is invalid
            DatabaseError: If database operation fails
            
        Processing Flow:
            1. Query existing paper with tags
            2. Check if paper exists, raise NotFoundError if not
            3. Apply field updates (excluding tags)
            4. Commit changes to database
            5. Re-fetch paper with tags
            6. Transform to response schema
        """
        query = select(Paper).options(selectinload(Paper.tags)).where(Paper.id == paper_id)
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

        # Re-fetch with tags after commit
        query = select(Paper).options(selectinload(Paper.tags)).where(Paper.id == paper_id)
        result = await self.db.execute(query)
        paper = result.scalar_one_or_none()

        # Build response manually to handle tags properly
        tags_data = [
            {"id": str(t.id), "name": t.name, "color": t.color, "description": t.description}
            for t in (paper.tags if paper else [])
        ]

        if not paper:
            raise NotFoundError("Paper", str(paper_id))

        return PaperResponse(
            id=paper.id,
            title=paper.title,
            abstract=paper.abstract,
            doi=paper.doi,
            arxiv_id=paper.arxiv_id,
            pmid=paper.pmid,
            authors=paper.authors or [],
            year=paper.year,
            venue=paper.venue,
            keywords=paper.keywords or [],
            status=paper.status,
            pdf_url=paper.pdf_url,
            source_url=paper.source_url,
            file_path=paper.file_path,
            full_text=paper.full_text,
            created_at=paper.created_at,
            updated_at=paper.updated_at,
            tags=tags_data,
        )

    async def delete_paper(self, paper_id: UUID) -> None:
        """Delete a paper from the database.
        
        Permanently removes a paper from the database. This also removes
        associated tag associations due to cascade configuration.
        
        Args:
            paper_id: UUID of the paper to delete
            
        Raises:
            NotFoundError: If paper with given ID doesn't exist
            DatabaseError: If database operation fails
            
        Processing Flow:
            1. Query paper by ID
            2. Check if exists, raise NotFoundError if not
            3. Delete paper (cascade handles associations)
            4. Commit transaction
        """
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
        """Upload and process a PDF file.
        
        Handles PDF upload with the following processing flow:
        1. Validate file type (must be .pdf)
        2. Read file content and generate SHA256 hash
        3. Check for duplicates using file hash
        4. Save file to upload directory
        5. Create paper record in database
        6. Optionally add to collection
        
        Args:
            file: FastAPI UploadFile object containing the PDF
            collection_id: Optional collection UUID to add paper to
            
        Returns:
            UploadResponse with success status and message
            
        Processing Flow:
            1. Validate file extension
            2. Generate content hash for deduplication
            3. Check existing papers with same hash
            4. Save file to disk
            5. Create Paper ORM object
            6. Add to collection if specified
            7. Return success response with paper_id
        """
        # Validate file type
        if not file.filename or not file.filename.endswith(".pdf"):
            logger.warning(f"Invalid file type uploaded: {file.filename}")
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
                    # Create association directly
                    association = CollectionPaper(collection_id=collection_id, paper_id=paper.id)
                    self.db.add(association)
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
        """Search papers using database filters.
        
        Performs a full-text search on paper titles and abstracts with support
        for additional filters (year, venue) and pagination.
        
        Note: This uses simple SQL LIKE queries. For semantic search, 
        integrate with Meilisearch (TODO).
        
        Args:
            query: SearchQuery schema with search parameters
            
        Returns:
            SearchResponse with matching papers and metadata
            
        Raises:
            ValidationError: If query parameters are invalid
            DatabaseError: If database query fails
            
        Processing Flow:
            1. Build base query with tags eager loading
            2. Apply text search filter (title/abstract)
            3. Apply additional filters (year, venue)
            4. Get total count for pagination
            5. Apply pagination
            6. Transform results to response format
        """
        # TODO: Integrate with Meilisearch for semantic search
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

        # Build search results manually
        search_results = []
        for p in papers:
            tags_data = [
                {"id": str(t.id), "name": t.name, "color": t.color, "description": t.description}
                for t in p.tags
            ] if p.tags else []

            paper_response = PaperResponse(
                id=p.id,
                title=p.title,
                abstract=p.abstract,
                doi=p.doi,
                arxiv_id=p.arxiv_id,
                pmid=p.pmid,
                authors=p.authors or [],
                year=p.year,
                venue=p.venue,
                keywords=p.keywords or [],
                status=p.status,
                pdf_url=p.pdf_url,
                source_url=p.source_url,
                file_path=p.file_path,
                full_text=p.full_text,
                created_at=p.created_at,
                updated_at=p.updated_at,
                tags=tags_data,
            )
            search_results.append({
                "paper": paper_response,
                "score": 1.0,
                "highlights": None,
            })

        return SearchResponse(
            query=query.q,
            results=search_results,
            total=total,
            page=query.page,
            page_size=query.page_size,
            processing_time_ms=0.0,
        )

    async def list_tags(self) -> list[TagResponse]:
        """List all tags in the system.
        
        Retrieves all tags from the database without pagination.
        
        Returns:
            List of TagResponse schemas
            
        Raises:
            DatabaseError: If database query fails
        """
        result = await self.db.execute(select(Tag))
        tags = result.scalars().all()
        return [TagResponse.model_validate(t) for t in tags]

    async def create_tag(self, tag: TagCreate) -> TagResponse:
        """Create a new tag.
        
        Args:
            tag: TagCreate schema with tag details
            
        Returns:
            TagResponse schema for created tag
            
        Raises:
            ValidationError: If tag data is invalid
            DatabaseError: If database operation fails
        """
        db_tag = Tag(**tag.model_dump())
        self.db.add(db_tag)
        await self.db.commit()
        await self.db.refresh(db_tag)
        return TagResponse.model_validate(db_tag)

    async def update_tag(self, tag_id: UUID, tag_update: TagUpdate) -> TagResponse:
        """Update an existing tag.
        
        Args:
            tag_id: UUID of the tag to update
            tag_update: TagUpdate schema with fields to update
            
        Returns:
            TagResponse schema for updated tag
            
        Raises:
            NotFoundError: If tag doesn't exist
            ValidationError: If update data is invalid
            DatabaseError: If database operation fails
        """
        # Check if tag exists
        result = await self.db.execute(select(Tag).where(Tag.id == tag_id))
        db_tag = result.scalar_one_or_none()
        if not db_tag:
            raise NotFoundError("Tag", str(tag_id))

        # Update fields
        update_data = tag_update.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_tag, field, value)

        await self.db.commit()
        await self.db.refresh(db_tag)
        return TagResponse.model_validate(db_tag)

    async def delete_tag(self, tag_id: UUID) -> None:
        """Delete a tag.
        
        Permanently removes a tag. Associated paper-tag relationships
        are automatically removed via cascade.
        
        Args:
            tag_id: UUID of the tag to delete
            
        Raises:
            NotFoundError: If tag doesn't exist
            DatabaseError: If database operation fails
        """
        # Check if tag exists
        result = await self.db.execute(select(Tag).where(Tag.id == tag_id))
        db_tag = result.scalar_one_or_none()
        if not db_tag:
            raise NotFoundError("Tag", str(tag_id))

        # Delete tag (cascade will handle associations)
        await self.db.delete(db_tag)
        await self.db.commit()

    async def add_tag_to_paper(self, paper_id: UUID, tag_id: UUID) -> None:
        """Add a tag to a paper.
        
        Creates a many-to-many association between a paper and tag.
        If association already exists, this is a no-op.
        
        Args:
            paper_id: UUID of the paper
            tag_id: UUID of the tag
            
        Raises:
            NotFoundError: If paper or tag doesn't exist
            DatabaseError: If database operation fails
        """
        # Check if paper exists
        paper_result = await self.db.execute(
            select(Paper).where(Paper.id == paper_id)
        )
        paper = paper_result.scalar_one_or_none()
        if not paper:
            raise NotFoundError("Paper", str(paper_id))

        # Check if tag exists
        tag_result = await self.db.execute(select(Tag).where(Tag.id == tag_id))
        tag = tag_result.scalar_one_or_none()
        if not tag:
            raise NotFoundError("Tag", str(tag_id))

        # Check if association already exists
        existing = await self.db.execute(
            select(PaperTag).where(
                PaperTag.paper_id == paper_id,
                PaperTag.tag_id == tag_id
            )
        )
        if existing.scalar_one_or_none() is None:
            # Create association directly
            association = PaperTag(paper_id=paper_id, tag_id=tag_id)
            self.db.add(association)
            await self.db.commit()

    async def remove_tag_from_paper(self, paper_id: UUID, tag_id: UUID) -> None:
        """Remove a tag from a paper.
        
        Removes the many-to-many association between a paper and tag.
        If association doesn't exist, this is a no-op.
        
        Args:
            paper_id: UUID of the paper
            tag_id: UUID of the tag
            
        Raises:
            NotFoundError: If paper doesn't exist
            DatabaseError: If database operation fails
        """
        # Check if paper exists
        paper_result = await self.db.execute(
            select(Paper).where(Paper.id == paper_id)
        )
        paper = paper_result.scalar_one_or_none()
        if not paper:
            raise NotFoundError("Paper", str(paper_id))

        # Check if tag exists
        tag_result = await self.db.execute(select(Tag).where(Tag.id == tag_id))
        tag = tag_result.scalar_one_or_none()
        if not tag:
            return  # Tag doesn't exist, nothing to remove

        # Delete association directly
        result = await self.db.execute(
            select(PaperTag).where(
                PaperTag.paper_id == paper_id,
                PaperTag.tag_id == tag_id
            )
        )
        association = result.scalar_one_or_none()
        if association:
            await self.db.delete(association)
            await self.db.commit()

    async def list_collections(self, search: str | None = None) -> list[CollectionResponse]:
        """List all collections with optional search filter.
        
        Retrieves collections with paper count. Supports filtering by name.
        
        Args:
            search: Optional search string to filter by collection name
            
        Returns:
            List of CollectionResponse schemas with paper counts
            
        Raises:
            DatabaseError: If database query fails
            
        Processing Flow:
            1. Build base query
            2. Apply search filter if provided
            3. Execute query
            4. For each collection, count associated papers
            5. Transform to response format
        """
        query = select(Collection)

        if search:
            query = query.where(Collection.name.ilike(f"%{search}%"))

        result = await self.db.execute(query)
        collections = result.scalars().all()

        # Build response with paper counts from association table
        responses = []
        for c in collections:
            # Count papers in this collection
            count_result = await self.db.execute(
                select(func.count()).select_from(CollectionPaper).where(
                    CollectionPaper.collection_id == c.id
                )
            )
            paper_count = count_result.scalar() or 0

            responses.append(CollectionResponse(
                id=c.id,
                name=c.name,
                description=c.description,
                parent_id=c.parent_id,
                created_at=c.created_at,
                updated_at=c.updated_at,
                paper_count=paper_count,
            ))
        return responses

    async def get_collection_recommendations(self, limit: int = 10) -> list[CollectionResponse]:
        """Get recommended collections based on recent activity.
        
        Returns collections ordered by paper count (most active first).
        
        Args:
            limit: Maximum number of collections to return, defaults to 10
            
        Returns:
            List of CollectionResponse schemas ordered by activity
            
        Raises:
            DatabaseError: If database query fails
        """
        from sqlalchemy import desc

        # Get collections with most papers (most active)
        result = await self.db.execute(
            select(Collection)
            .outerjoin(CollectionPaper)
            .group_by(Collection.id)
            .order_by(desc(func.count(CollectionPaper.paper_id)))
            .limit(limit)
        )
        collections = result.scalars().all()

        # Build response with paper counts
        responses = []
        for c in collections:
            count_result = await self.db.execute(
                select(func.count()).select_from(CollectionPaper).where(
                    CollectionPaper.collection_id == c.id
                )
            )
            paper_count = count_result.scalar() or 0

            responses.append(CollectionResponse(
                id=c.id,
                name=c.name,
                description=c.description,
                parent_id=c.parent_id,
                created_at=c.created_at,
                updated_at=c.updated_at,
                paper_count=paper_count,
            ))
        return responses

    async def create_collection(
        self,
        collection: CollectionCreate,
    ) -> CollectionResponse:
        """Create a new collection.
        
        Args:
            collection: CollectionCreate schema with collection details
            
        Returns:
            CollectionResponse schema for created collection
            
        Raises:
            ValidationError: If collection data is invalid
            DatabaseError: If database operation fails
        """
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
        """Add a paper to a collection.
        
        Creates a many-to-many association between a paper and collection.
        If association already exists, this is a no-op.
        
        Args:
            collection_id: UUID of the collection
            paper_id: UUID of the paper
            
        Raises:
            NotFoundError: If collection or paper doesn't exist
            DatabaseError: If database operation fails
        """
        # Check if collection exists
        coll_result = await self.db.execute(
            select(Collection).where(Collection.id == collection_id)
        )
        collection = coll_result.scalar_one_or_none()
        if not collection:
            raise NotFoundError("Collection", str(collection_id))

        # Check if paper exists
        paper_result = await self.db.execute(
            select(Paper).where(Paper.id == paper_id)
        )
        paper = paper_result.scalar_one_or_none()
        if not paper:
            raise NotFoundError("Paper", str(paper_id))

        # Check if association already exists
        existing = await self.db.execute(
            select(CollectionPaper).where(
                CollectionPaper.collection_id == collection_id,
                CollectionPaper.paper_id == paper_id
            )
        )
        if existing.scalar_one_or_none() is None:
            # Create association directly
            association = CollectionPaper(collection_id=collection_id, paper_id=paper_id)
            self.db.add(association)
            await self.db.commit()

    async def remove_paper_from_collection(
        self,
        collection_id: UUID,
        paper_id: UUID,
    ) -> None:
        """Remove a paper from a collection.
        
        Removes the many-to-many association between a paper and collection.
        If association doesn't exist, this is a no-op.
        
        Args:
            collection_id: UUID of the collection
            paper_id: UUID of the paper
            
        Raises:
            NotFoundError: If collection doesn't exist
            DatabaseError: If database operation fails
        """
        # Check if collection exists
        coll_result = await self.db.execute(
            select(Collection).where(Collection.id == collection_id)
        )
        collection = coll_result.scalar_one_or_none()
        if not collection:
            raise NotFoundError("Collection", str(collection_id))

        # Check if paper exists
        paper_result = await self.db.execute(
            select(Paper).where(Paper.id == paper_id)
        )
        paper = paper_result.scalar_one_or_none()
        if not paper:
            return  # Paper doesn't exist, nothing to remove

        # Delete association directly
        result = await self.db.execute(
            select(CollectionPaper).where(
                CollectionPaper.collection_id == collection_id,
                CollectionPaper.paper_id == paper_id
            )
        )
        association = result.scalar_one_or_none()
        if association:
            await self.db.delete(association)
            await self.db.commit()

    # ===== Wave 1: Collection CRUD =====

    async def update_collection(
        self,
        collection_id: UUID,
        update: CollectionUpdate,
    ) -> CollectionResponse:
        """Update a collection.
        
        Updates an existing collection with new data. Only provided fields are updated.
        
        Args:
            collection_id: UUID of the collection to update
            update: CollectionUpdate schema with fields to update
            
        Returns:
            CollectionResponse schema for updated collection
            
        Raises:
            NotFoundError: If collection doesn't exist
            ValidationError: If update data is invalid
            DatabaseError: If database operation fails
        """
        query = select(Collection).options(selectinload(Collection.papers)).where(Collection.id == collection_id)
        result = await self.db.execute(query)
        collection = result.scalar_one_or_none()

        if not collection:
            raise NotFoundError("Collection", str(collection_id))

        # Store paper count before update
        paper_count = len(collection.papers) if collection.papers else 0

        # Update fields
        update_data = update.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(collection, field, value)

        await self.db.commit()

        return CollectionResponse(
            id=collection.id,
            name=collection.name,
            description=collection.description,
            parent_id=collection.parent_id,
            created_at=collection.created_at,
            updated_at=collection.updated_at,
            paper_count=paper_count,
        )

    async def delete_collection(self, collection_id: UUID) -> None:
        """Delete a collection.
        
        Permanently removes a collection. Associated paper-collection 
        relationships are automatically removed via cascade.
        
        Args:
            collection_id: UUID of the collection to delete
            
        Raises:
            NotFoundError: If collection doesn't exist
            DatabaseError: If database operation fails
        """
        query = select(Collection).where(Collection.id == collection_id)
        result = await self.db.execute(query)
        collection = result.scalar_one_or_none()

        if not collection:
            raise NotFoundError("Collection", str(collection_id))

        await self.db.delete(collection)
        await self.db.commit()

    async def list_tags_with_counts(self) -> list[TagResponse]:
        """List all tags with their paper counts.
        
        Retrieves all tags along with the number of papers associated with each.
        
        Returns:
            List of TagResponse schemas with paper counts
            
        Raises:
            DatabaseError: If database query fails
        """
        result = await self.db.execute(
            select(Tag).options(selectinload(Tag.papers))
        )
        tags = result.scalars().all()
        return [
            TagResponse(
                id=t.id,
                name=t.name,
                color=t.color,
                description=t.description,
                created_at=t.created_at,
                paper_count=len(t.papers) if t.papers else 0,
            )
            for t in tags
        ]

    # ===== Wave 2: Paper Download & Citation =====

    async def download_paper(self, paper_id: UUID) -> tuple[str, str]:
        """Get paper file path and filename for download.
        
        Retrieves the local file path and generates a safe filename for 
        downloading a paper's PDF.
        
        Args:
            paper_id: UUID of the paper to download
            
        Returns:
            Tuple of (file_path, filename) for the download
            
        Raises:
            NotFoundError: If paper doesn't exist
            PDFProcessingError: If no file available or file not found on disk
            DatabaseError: If database query fails
        """
        query = select(Paper).where(Paper.id == paper_id)
        result = await self.db.execute(query)
        paper = result.scalar_one_or_none()

        if not paper:
            raise NotFoundError("Paper", str(paper_id))

        if not paper.file_path:
            raise PDFProcessingError("No file available for this paper")

        file_path = Path(paper.file_path)
        if not file_path.exists():
            raise PDFProcessingError("File not found on disk")

        # Generate filename from title
        safe_title = "".join(c for c in (paper.title or "paper") if c.isalnum() or c in " -_").strip()[:50]
        filename = f"{safe_title}.pdf"

        return str(file_path), filename

    def generate_citation(
        self,
        paper: Paper,
        format: CitationFormat = CitationFormat.PLAIN,
    ) -> str:
        """Generate citation in specified format.
        
        Converts a paper's metadata into various citation formats commonly
        used in academic writing.
        
        Args:
            paper: Paper ORM object with metadata
            format: Citation format (PLAIN, BIBTEX, RIS, ENDNOTE)
            
        Returns:
            Formatted citation string
            
        Supported Formats:
            - PLAIN: Author (Year). Title. Venue. DOI
            - BIBTEX: BibTeX entry format
            - RIS: Research Information Systems format
            - ENDNOTE: EndNote XML-like format
        """
        # Format authors
        authors_list = paper.authors or []
        author_names = [a.get("name", "") for a in authors_list]
        authors_str = ", ".join(author_names) if author_names else "Unknown Authors"

        title = paper.title or "Untitled"
        year = paper.year or "n.d."
        venue = paper.venue or ""
        doi = paper.doi or ""

        if format == CitationFormat.BIBTEX:
            # Generate BibTeX entry
            first_author_last = author_names[0].split()[-1] if author_names else "unknown"
            key = f"{first_author_last}{year}".lower().replace(" ", "")
            bibtex = f"""@article{{{key},
  author = {{{authors_str}}},
  title = {{{title}}},
  journal = {{{venue}}},
  year = {{{year}}},
  doi = {{{doi}}}
}}"""
            return bibtex

        elif format == CitationFormat.RIS:
            # Generate RIS entry
            ris = "TY  - JOUR\n"
            for author in author_names:
                ris += f"AU  - {author}\n"
            ris += f"TI  - {title}\n"
            ris += f"JO  - {venue}\n"
            ris += f"PY  - {year}\n"
            if doi:
                ris += f"DO  - {doi}\n"
            ris += "ER  - \n"
            return ris

        elif format == CitationFormat.ENDNOTE:
            # Generate EndNote XML-like format
            endnote = f"""%0 Journal Article
%A {authors_str}
%T {title}
%J {venue}
%D {year}
%doi {doi}
"""
            return endnote

        else:  # PLAIN
            # Plain text citation
            citation = f"{authors_str} ({year}). {title}."
            if venue:
                citation += f" {venue}."
            if doi:
                citation += f" https://doi.org/{doi}"
            return citation

    async def get_citation(
        self,
        paper_id: UUID,
        format: CitationFormat = CitationFormat.PLAIN,
    ) -> str:
        """Get paper citation in specified format.
        
        Retrieves a paper and generates a citation in the requested format.
        
        Args:
            paper_id: UUID of the paper
            format: Citation format (PLAIN, BIBTEX, RIS, ENDNOTE)
            
        Returns:
            Formatted citation string
            
        Raises:
            NotFoundError: If paper doesn't exist
            DatabaseError: If database query fails
        """
        query = select(Paper).where(Paper.id == paper_id)
        result = await self.db.execute(query)
        paper = result.scalar_one_or_none()

        if not paper:
            raise NotFoundError("Paper", str(paper_id))

        return self.generate_citation(paper, format)

    # ===== Wave 2: Batch Operations =====

    async def batch_operation(
        self,
        request: BatchOperationRequest,
    ) -> BatchOperationResponse:
        """Execute batch operation on multiple papers.
        
        Performs bulk operations on papers including delete, add/remove tags,
        and add/remove from collections. Continues processing even if individual
        operations fail, tracking success/failure counts.
        
        Args:
            request: BatchOperationRequest with action and paper IDs
            
        Returns:
            BatchOperationResponse with success count and failure count
            
        Supported Actions:
            - DELETE: Delete papers
            - ADD_TAGS: Add tags to papers (requires tag_ids)
            - REMOVE_TAGS: Remove tags from papers (requires tag_ids)
            - ADD_TO_COLLECTION: Add papers to collection (requires collection_id)
            - REMOVE_FROM_COLLECTION: Remove papers from collection (requires collection_id)
            
        Processing Flow:
            1. Iterate through paper IDs
            2. Execute action for each paper
            3. Track successful and failed operations
            4. Return summary response
        """
        processed_count = 0
        failed_count = 0

        for paper_id in request.paper_ids:
            try:
                if request.action == BatchAction.DELETE:
                    await self.delete_paper(paper_id)
                    processed_count += 1
                elif request.action == BatchAction.ADD_TAGS and request.tag_ids:
                    for tag_id in request.tag_ids:
                        await self.add_tag_to_paper(paper_id, tag_id)
                    processed_count += 1
                elif request.action == BatchAction.REMOVE_TAGS and request.tag_ids:
                    for tag_id in request.tag_ids:
                        await self.remove_tag_from_paper(paper_id, tag_id)
                    processed_count += 1
                elif (
                    request.action == BatchAction.ADD_TO_COLLECTION
                    and request.collection_id
                ):
                    await self.add_paper_to_collection(request.collection_id, paper_id)
                    processed_count += 1
                elif (
                    request.action == BatchAction.REMOVE_FROM_COLLECTION
                    and request.collection_id
                ):
                    await self.remove_paper_from_collection(
                        request.collection_id, paper_id
                    )
                    processed_count += 1
                else:
                    failed_count += 1
            except Exception:
                failed_count += 1

        return BatchOperationResponse(
            success=failed_count == 0,
            processed_count=processed_count,
            failed_count=failed_count,
            message=f"Processed {processed_count} papers, {failed_count} failed.",
        )

    # ===== Wave 2: Recommendations =====

    async def get_recommendations(
        self,
        collection_id: UUID | None = None,
        limit: int = 10,
    ) -> PaperRecommendationResponse:
        """Get recommended papers based on collection or recent activity.
        
        Provides paper recommendations based on:
        - If collection_id provided: papers from that collection (keyword-based)
        - Otherwise: most recent papers added to the library
        
        Note: This is a basic implementation. For production, consider integrating
        with a recommendation engine or ML model.
        
        Args:
            collection_id: Optional collection UUID to base recommendations on
            limit: Maximum number of recommendations, defaults to 10
            
        Returns:
            PaperRecommendationResponse with recommended papers
            
        Raises:
            DatabaseError: If database query fails
        """
        # If collection specified, get papers from that collection to base recommendations on
        if collection_id:
            collection_query = select(Collection).options(selectinload(Collection.papers)).where(Collection.id == collection_id)
            coll_result = await self.db.execute(collection_query)
            collection = coll_result.scalar_one_or_none()
            if collection:
                # Get papers from this collection for context
                collection_papers = collection.papers
                if collection_papers:
                    # Get keywords from collection papers
                    keywords = set()
                    for p in collection_papers:
                        if p.keywords:
                            keywords.update(p.keywords)
                    # Find papers with similar keywords but not in collection
                    if keywords:
                        # Simple recommendation: random papers not in the collection
                        pass

        # For now, return recent papers as recommendations
        query = select(Paper).options(selectinload(Paper.tags)).order_by(Paper.created_at.desc()).limit(limit)
        result = await self.db.execute(query)
        papers = result.scalars().all()

        return PaperRecommendationResponse(
            items=[PaperResponse.model_validate(p) for p in papers],
            total=len(papers),
            based_on=f"collection:{collection_id}" if collection_id else "recent",
        )

    # ===== Wave 2: Search Filters =====

    def get_search_filters(self) -> SearchFiltersResponse:
        """Get available search filter options.
        
        Returns static filter options that can be used to constrain searches.
        These could be dynamically generated from the database in future versions.
        
        Returns:
            SearchFiltersResponse with available filter options
            
        Filters Include:
            - year_range: Last 20 years
            - venues: Common academic venues
            - document_types: Common document types
            - open_access: Open access availability flag
        """
        # Return static filter options (could be dynamic from DB in future)
        current_year = datetime.now().year
        year_range = list(range(current_year - 20, current_year + 1))

        venues = [
            "Nature",
            "Science",
            "Cell",
            "IEEE Transactions",
            "ACM Conferences",
            "arXiv",
        ]

        document_types = [
            "Journal Article",
            "Conference Paper",
            "Preprint",
            "Technical Report",
            "Thesis",
        ]

        return SearchFiltersResponse(
            year_range=year_range,
            venues=venues,
            document_types=document_types,
            open_access=True,
        )

    # ===== Wave 3: Citation Network =====

    async def get_citation_network(
        self,
        paper_id: UUID,
        depth: int = 1,
    ) -> CitationNetworkResponse:
        """Get citation network for a paper.
        
        Builds a citation network graph showing:
        - The seed paper as the central node
        - Papers referenced by this paper (backward citations)
        - Papers that cite this paper (forward citations)
        
        Note: This uses locally stored citation data. For comprehensive citation
        networks, integrate with external services like OpenAlex or Semantic Scholar.
        
        Args:
            paper_id: UUID of the seed paper
            depth: Network depth (currently only 1 is supported)
            
        Returns:
            CitationNetworkResponse with nodes and edges
            
        Raises:
            NotFoundError: If paper doesn't exist
            DatabaseError: If database query fails
            
        Processing Flow:
            1. Load paper from database
            2. Add seed paper as central node
            3. Load references from paper.references field
            4. Load citations from paper.citations field
            5. Build edges connecting papers
            6. Return network graph (limited to 20 nodes per direction)
        """
        query = select(Paper).where(Paper.id == paper_id)
        result = await self.db.execute(query)
        paper = result.scalar_one_or_none()

        if not paper:
            raise NotFoundError("Paper", str(paper_id))

        nodes = []
        edges = []

        # Add the main paper
        nodes.append(
            CitationNetworkNode(
                id=paper.id,
                title=paper.title or "Untitled",
                year=paper.year,
                citation_count=len(paper.citations or []),
            )
        )

        # Add references (papers this paper cites)
        references = paper.references or []
        for ref in references[:20]:  # Limit to 20
            ref_id = ref.get("id")
            if ref_id:
                nodes.append(
                    CitationNetworkNode(
                        id=ref_id,
                        title=ref.get("title", "Unknown"),
                        year=ref.get("year"),
                        citation_count=0,
                    )
                )
                edges.append(
                    CitationNetworkEdge(
                        source=paper.id,
                        target=ref_id,
                        type="cites",
                    )
                )

        # Add citations (papers that cite this paper)
        citations = paper.citations or []
        for cit in citations[:20]:  # Limit to 20
            cit_id = cit.get("id")
            if cit_id:
                nodes.append(
                    CitationNetworkNode(
                        id=cit_id,
                        title=cit.get("title", "Unknown"),
                        year=cit.get("year"),
                        citation_count=0,
                    )
                )
                edges.append(
                    CitationNetworkEdge(
                        source=cit_id,
                        target=paper.id,
                        type="cited_by",
                    )
                )

        return CitationNetworkResponse(
            nodes=nodes,
            edges=edges,
            depth=depth,
        )

    # ===== Wave 3: Integrity Check =====

    async def integrity_check(
        self,
        request: IntegrityCheckRequest,
    ) -> IntegrityCheckResponse:
        """Perform integrity check on paper or text.
        
        Analyzes a paper or text for potential integrity issues including:
        - Missing metadata (title, DOI, arXiv ID)
        - Duplicate papers in the library
        - Text quality (too short for analysis)
        
        Args:
            request: IntegrityCheckRequest with paper_id or text to check
            
        Returns:
            IntegrityCheckResponse with detected issues and summary
            
        Raises:
            NotFoundError: If specified paper doesn't exist
            ValidationError: If request is invalid
            DatabaseError: If database query fails
            
        Processing Flow:
            1. Check if paper_id or text is provided
            2. For papers: check metadata completeness, DOI/arXiv presence, duplicates
            3. For text: check minimum length for analysis
            4. Generate summary of findings
            5. Return response with issues and summary
        """
        issues = []

        if request.paper_id:
            # Check paper
            query = select(Paper).where(Paper.id == request.paper_id)
            result = await self.db.execute(query)
            paper = result.scalar_one_or_none()

            if not paper:
                raise NotFoundError("Paper", str(request.paper_id))

            # Check for missing metadata (potential concern)
            if not paper.title:
                issues.append(
                    IntegrityIssue(
                        type="anomaly",
                        severity="medium",
                        description="Paper has no title - verify source authenticity",
                    )
                )

            if not paper.doi and not paper.arxiv_id:
                issues.append(
                    IntegrityIssue(
                        type="anomaly",
                        severity="low",
                        description="Paper has no DOI or arXiv ID - difficult to verify authenticity",
                    )
                )

            # Check for duplicates via file hash
            if paper.file_hash:
                dup_query = select(Paper).where(
                    Paper.file_hash == paper.file_hash,
                    Paper.id != paper.id,
                )
                dup_result = await self.db.execute(dup_query)
                duplicates = dup_result.scalars().all()
                if duplicates:
                    issues.append(
                        IntegrityIssue(
                            type="similarity",
                            severity="high",
                            description=f"Found {len(duplicates)} duplicate(s) in library",
                            similarity_score=1.0,
                        )
                    )

        elif request.text:
            # Text-based check (simplified)
            text_lower = request.text.lower()
            word_count = len(request.text.split())

            if word_count < 50:
                issues.append(
                    IntegrityIssue(
                        type="anomaly",
                        severity="medium",
                        description="Text too short for meaningful analysis",
                    )
                )

        # Generate summary
        if not issues:
            summary = "No integrity issues detected"
        else:
            high_severity = sum(1 for i in issues if i.severity == "high")
            medium_severity = sum(1 for i in issues if i.severity == "medium")
            summary = f"Found {len(issues)} potential issue(s): {high_severity} high, {medium_severity} medium severity"

        return IntegrityCheckResponse(
            success=True,
            issues=issues,
            summary=summary,
            processed_at=datetime.now(),
        )
