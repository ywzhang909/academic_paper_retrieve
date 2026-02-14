"""Paper Acquisition Skills - Paper Service."""

from __future__ import annotations

import hashlib
import shutil
from datetime import datetime
from pathlib import Path
from uuid import UUID

from fastapi import UploadFile
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from paper_acquisition_skills.core.config import get_settings
from paper_acquisition_skills.core.exceptions import NotFoundError, PDFProcessingError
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
        """Update paper."""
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

    async def update_tag(self, tag_id: UUID, tag_update: TagUpdate) -> TagResponse:
        """Update tag."""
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
        """Delete tag."""
        # Check if tag exists
        result = await self.db.execute(select(Tag).where(Tag.id == tag_id))
        db_tag = result.scalar_one_or_none()
        if not db_tag:
            raise NotFoundError("Tag", str(tag_id))

        # Delete tag (cascade will handle associations)
        await self.db.delete(db_tag)
        await self.db.commit()

    async def add_tag_to_paper(self, paper_id: UUID, tag_id: UUID) -> None:
        """Add tag to paper."""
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
        """Remove tag from paper."""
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
        """List all collections with optional search."""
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
        """Get recommended collections based on recent activity."""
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
        """Remove paper from collection."""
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
        """Update collection."""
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
        """Delete collection."""
        query = select(Collection).where(Collection.id == collection_id)
        result = await self.db.execute(query)
        collection = result.scalar_one_or_none()

        if not collection:
            raise NotFoundError("Collection", str(collection_id))

        await self.db.delete(collection)
        await self.db.commit()

    async def list_tags_with_counts(self) -> list[TagResponse]:
        """List all tags with paper counts."""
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
        
        Returns:
            Tuple of (file_path, filename)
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
        """Generate citation in specified format."""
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
        """Get paper citation in specified format."""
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
        """Execute batch operation on papers."""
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
        """Get recommended papers based on collection or recent papers."""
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
        """Get available search filters."""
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
        """Get citation network for a paper."""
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
        """Perform integrity check on paper or text."""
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
