"""Tests for database models."""

from __future__ import annotations

from datetime import datetime
from uuid import UUID, uuid4

import pytest
import pytest_asyncio
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from paper_acquisition_skills.models.paper import (
    Collection,
    CollectionPaper,
    Paper,
    PaperStatus,
    PaperTag,
    Tag,
)


class TestPaperModel:
    """Tests for Paper model."""

    @pytest.mark.asyncio
    async def test_create_paper(self, db_session: AsyncSession):
        """Test creating a paper."""
        paper = Paper(
            id=uuid4(),
            title="Test Paper",
            abstract="Test abstract",
            doi="10.1234/test",
            year=2024,
            venue="Test Journal",
            status=PaperStatus.COMPLETED,
            authors=[{"name": "Author 1"}, {"name": "Author 2"}],
            keywords=["test", "paper"],
        )
        
        db_session.add(paper)
        await db_session.commit()
        await db_session.refresh(paper)
        
        assert paper.id is not None
        assert isinstance(paper.id, UUID)
        assert paper.title == "Test Paper"
        assert paper.status == PaperStatus.COMPLETED
        assert isinstance(paper.created_at, datetime)
        assert isinstance(paper.updated_at, datetime)

    @pytest.mark.asyncio
    async def test_paper_default_status(self, db_session: AsyncSession):
        """Test paper default status."""
        paper = Paper(
            id=uuid4(),
            title="Pending Paper",
        )
        
        db_session.add(paper)
        await db_session.commit()
        
        assert paper.status == PaperStatus.PENDING

    @pytest.mark.asyncio
    async def test_paper_doi_unique(self, db_session: AsyncSession):
        """Test that DOI must be unique."""
        from sqlalchemy.exc import IntegrityError
        
        paper1 = Paper(
            id=uuid4(),
            title="Paper 1",
            doi="10.1234/unique",
        )
        paper2 = Paper(
            id=uuid4(),
            title="Paper 2",
            doi="10.1234/unique",
        )

        db_session.add(paper1)
        db_session.add(paper2)
        
        # Should raise IntegrityError for duplicate DOI
        with pytest.raises(IntegrityError):
            await db_session.commit()

    @pytest.mark.asyncio
    async def test_paper_optional_fields(self, db_session: AsyncSession):
        """Test paper with minimal fields."""
        paper = Paper(
            id=uuid4(),
            title="Minimal Paper",
        )
        
        db_session.add(paper)
        await db_session.commit()
        
        assert paper.abstract is None
        assert paper.doi is None
        assert paper.year is None
        assert paper.venue is None

    @pytest.mark.asyncio
    async def test_paper_relationships(self, db_session: AsyncSession, db_paper: Paper):
        """Test paper relationships."""
        # In async SQLAlchemy, relationships are not loaded by default
        # Test that the relationship attributes exist on the class
        assert hasattr(Paper, 'tags')
        assert hasattr(Paper, 'collections')
        # Test that we can query associations through the association tables
        result = await db_session.execute(
            select(PaperTag).where(PaperTag.paper_id == db_paper.id)
        )
        tags = result.scalars().all()
        assert isinstance(tags, list)
        
        result = await db_session.execute(
            select(CollectionPaper).where(CollectionPaper.paper_id == db_paper.id)
        )
        collections = result.scalars().all()
        assert isinstance(collections, list)

    @pytest.mark.asyncio
    async def test_paper_str_representation(self, db_paper: Paper):
        """Test paper string representation."""
        str_repr = repr(db_paper)
        assert "Paper" in str_repr
        assert str(db_paper.id) in str_repr

    @pytest.mark.asyncio
    async def test_paper_authors_json(self, db_session: AsyncSession):
        """Test paper authors as JSON."""
        paper = Paper(
            id=uuid4(),
            title="Authors Test",
            authors=[
                {"name": "John Doe", "affiliation": "University A"},
                {"name": "Jane Smith", "orcid": "0000-0000-0000-0001"},
            ],
        )
        
        db_session.add(paper)
        await db_session.commit()
        await db_session.refresh(paper)
        
        assert len(paper.authors) == 2
        assert paper.authors[0]["name"] == "John Doe"
        assert paper.authors[1].get("orcid") == "0000-0000-0000-0001"


class TestTagModel:
    """Tests for Tag model."""

    @pytest.mark.asyncio
    async def test_create_tag(self, db_session: AsyncSession):
        """Test creating a tag."""
        tag = Tag(
            id=uuid4(),
            name="Machine Learning",
            color="#FF5733",
            description="ML related papers",
        )
        
        db_session.add(tag)
        await db_session.commit()
        await db_session.refresh(tag)
        
        assert tag.id is not None
        assert tag.name == "Machine Learning"
        assert tag.color == "#FF5733"
        assert isinstance(tag.created_at, datetime)

    @pytest.mark.asyncio
    async def test_tag_optional_fields(self, db_session: AsyncSession):
        """Test tag with minimal fields."""
        tag = Tag(
            id=uuid4(),
            name="Simple Tag",
        )
        
        db_session.add(tag)
        await db_session.commit()
        
        assert tag.color is None
        assert tag.description is None

    @pytest.mark.asyncio
    async def test_tag_papers_relationship(self, db_session: AsyncSession, db_paper_with_tag: Paper, db_tag: Tag):
        """Test tag-papers relationship."""
        # Query the association table directly to verify the relationship exists
        result = await db_session.execute(
            select(PaperTag).where(
                PaperTag.paper_id == db_paper_with_tag.id,
                PaperTag.tag_id == db_tag.id
            )
        )
        association = result.scalar_one_or_none()
        assert association is not None


class TestCollectionModel:
    """Tests for Collection model."""

    @pytest.mark.asyncio
    async def test_create_collection(self, db_session: AsyncSession):
        """Test creating a collection."""
        collection = Collection(
            id=uuid4(),
            name="Research Papers 2024",
            description="My research papers from 2024",
        )
        
        db_session.add(collection)
        await db_session.commit()
        await db_session.refresh(collection)
        
        assert collection.id is not None
        assert collection.name == "Research Papers 2024"
        assert isinstance(collection.created_at, datetime)
        assert isinstance(collection.updated_at, datetime)

    @pytest.mark.asyncio
    async def test_collection_parent_child(self, db_session: AsyncSession):
        """Test collection parent-child relationship."""
        parent = Collection(
            id=uuid4(),
            name="Parent Collection",
        )
        
        child = Collection(
            id=uuid4(),
            name="Child Collection",
            parent_id=parent.id,
        )
        
        db_session.add(parent)
        db_session.add(child)
        await db_session.commit()
        
        assert child.parent_id == parent.id

    @pytest.mark.asyncio
    async def test_collection_papers_relationship(self, db_session: AsyncSession, db_paper_in_collection: Paper, db_collection: Collection):
        """Test collection-papers relationship."""
        # Query the association table directly to verify the relationship exists
        result = await db_session.execute(
            select(CollectionPaper).where(
                CollectionPaper.paper_id == db_paper_in_collection.id,
                CollectionPaper.collection_id == db_collection.id
            )
        )
        association = result.scalar_one_or_none()
        assert association is not None


class TestPaperTagAssociation:
    """Tests for Paper-Tag association."""

    @pytest.mark.asyncio
    async def test_add_tag_to_paper(self, db_session: AsyncSession, db_paper: Paper, db_tag: Tag):
        """Test adding tag to paper."""
        # Use association table directly for async compatibility
        association = PaperTag(paper_id=db_paper.id, tag_id=db_tag.id)
        db_session.add(association)
        await db_session.commit()
        
        # Verify association
        result = await db_session.execute(
            select(PaperTag).where(
                PaperTag.paper_id == db_paper.id,
                PaperTag.tag_id == db_tag.id,
            )
        )
        association = result.scalar_one_or_none()
        assert association is not None

    @pytest.mark.asyncio
    async def test_remove_tag_from_paper(self, db_session: AsyncSession, db_paper_with_tag: Paper, db_tag: Tag):
        """Test removing tag from paper."""
        # Remove association directly
        result = await db_session.execute(
            select(PaperTag).where(
                PaperTag.paper_id == db_paper_with_tag.id,
                PaperTag.tag_id == db_tag.id,
            )
        )
        association = result.scalar_one_or_none()
        if association:
            await db_session.delete(association)
            await db_session.commit()
        
        # Verify association is removed
        result = await db_session.execute(
            select(PaperTag).where(
                PaperTag.paper_id == db_paper_with_tag.id,
            )
        )
        associations = result.scalars().all()
        assert len(associations) == 0

    @pytest.mark.asyncio
    async def test_multiple_tags_per_paper(self, db_session: AsyncSession, db_paper: Paper):
        """Test adding multiple tags to a paper."""
        tag1 = Tag(id=uuid4(), name="Tag 1")
        tag2 = Tag(id=uuid4(), name="Tag 2")
        tag3 = Tag(id=uuid4(), name="Tag 3")

        db_session.add_all([tag1, tag2, tag3])
        await db_session.flush()  # Flush to get tag IDs

        # Create associations directly
        associations = [
            PaperTag(paper_id=db_paper.id, tag_id=tag1.id),
            PaperTag(paper_id=db_paper.id, tag_id=tag2.id),
            PaperTag(paper_id=db_paper.id, tag_id=tag3.id),
        ]
        db_session.add_all(associations)
        await db_session.commit()

        # Verify associations
        result = await db_session.execute(
            select(PaperTag).where(PaperTag.paper_id == db_paper.id)
        )
        associations = result.scalars().all()
        assert len(associations) == 3


class TestCollectionPaperAssociation:
    """Tests for Collection-Paper association."""

    @pytest.mark.asyncio
    async def test_add_paper_to_collection(
        self, db_session: AsyncSession, db_paper: Paper, db_collection: Collection
    ):
        """Test adding paper to collection."""
        # Use association table directly for async compatibility
        association = CollectionPaper(
            paper_id=db_paper.id,
            collection_id=db_collection.id,
        )
        db_session.add(association)
        await db_session.commit()

        result = await db_session.execute(
            select(CollectionPaper).where(
                CollectionPaper.paper_id == db_paper.id,
                CollectionPaper.collection_id == db_collection.id,
            )
        )
        association = result.scalar_one_or_none()
        assert association is not None
        assert isinstance(association.added_at, datetime)

    @pytest.mark.asyncio
    async def test_collection_paper_with_notes(
        self, db_session: AsyncSession, db_paper: Paper, db_collection: Collection
    ):
        """Test collection-paper association with notes."""
        # Add paper to collection directly via association table
        association = CollectionPaper(
            paper_id=db_paper.id,
            collection_id=db_collection.id,
            notes="Important paper for review"
        )
        db_session.add(association)
        await db_session.commit()

        # Verify notes
        result = await db_session.execute(
            select(CollectionPaper).where(
                CollectionPaper.paper_id == db_paper.id,
                CollectionPaper.collection_id == db_collection.id,
            )
        )
        association = result.scalar_one()

        assert association.notes == "Important paper for review"


class TestPaperStatusEnum:
    """Tests for PaperStatus enum."""

    def test_status_values(self):
        """Test status enum values."""
        assert PaperStatus.PENDING == "pending"
        assert PaperStatus.PROCESSING == "processing"
        assert PaperStatus.COMPLETED == "completed"
        assert PaperStatus.FAILED == "failed"

    def test_status_comparison(self):
        """Test status comparison."""
        assert PaperStatus.PENDING == "pending"
        assert PaperStatus.COMPLETED != "pending"

    @pytest.mark.asyncio
    async def test_status_in_query(self, db_session: AsyncSession):
        """Test using status in database queries."""
        paper1 = Paper(id=uuid4(), title="Pending", status=PaperStatus.PENDING)
        paper2 = Paper(id=uuid4(), title="Completed", status=PaperStatus.COMPLETED)
        
        db_session.add_all([paper1, paper2])
        await db_session.commit()
        
        # Query by status
        result = await db_session.execute(
            select(Paper).where(Paper.status == PaperStatus.COMPLETED)
        )
        papers = result.scalars().all()
        
        assert len(papers) == 1
        assert papers[0].title == "Completed"


class TestModelQueries:
    """Tests for common database queries."""

    @pytest.mark.asyncio
    async def test_query_paper_by_doi(self, db_session: AsyncSession, db_paper: Paper):
        """Test querying paper by DOI."""
        result = await db_session.execute(
            select(Paper).where(Paper.doi == db_paper.doi)
        )
        paper = result.scalar_one_or_none()
        
        assert paper is not None
        assert paper.id == db_paper.id

    @pytest.mark.asyncio
    async def test_query_papers_by_year(self, db_session: AsyncSession, multiple_papers: list[Paper]):
        """Test querying papers by year."""
        result = await db_session.execute(
            select(Paper).where(Paper.year == 2024)
        )
        papers = result.scalars().all()
        
        assert len(papers) > 0
        for paper in papers:
            assert paper.year == 2024

    @pytest.mark.asyncio
    async def test_query_papers_with_pagination(self, db_session: AsyncSession, multiple_papers: list[Paper]):
        """Test paper pagination."""
        page = 1
        page_size = 10
        
        result = await db_session.execute(
            select(Paper)
            .offset((page - 1) * page_size)
            .limit(page_size)
        )
        papers = result.scalars().all()
        
        assert len(papers) <= page_size

    @pytest.mark.asyncio
    async def test_count_papers(self, db_session: AsyncSession, multiple_papers: list[Paper]):
        """Test counting papers."""
        from sqlalchemy import func
        
        result = await db_session.execute(select(func.count()).select_from(Paper))
        count = result.scalar()
        
        assert count >= len(multiple_papers)
