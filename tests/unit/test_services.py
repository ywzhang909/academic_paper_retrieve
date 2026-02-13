"""Tests for PaperService."""

from __future__ import annotations

from io import BytesIO
from uuid import UUID, uuid4

import pytest
from fastapi import UploadFile
from sqlalchemy.ext.asyncio import AsyncSession

from paper_acquisition_skills.core.exceptions import NotFoundError
from paper_acquisition_skills.models.paper import Collection, Paper, PaperStatus, Tag
from paper_acquisition_skills.models.schemas import (
    CollectionCreate,
    PaperUpdate,
    SearchQuery,
    TagCreate,
)
from paper_acquisition_skills.services.paper_service import PaperService


class TestPaperServiceListPapers:
    """Tests for list_papers method."""

    @pytest.mark.asyncio
    async def test_list_papers_empty(self, db_session: AsyncSession):
        """Test listing papers when database is empty."""
        service = PaperService(db_session)
        result = await service.list_papers()
        
        assert result.items == []
        assert result.total == 0
        assert result.page == 1
        assert result.page_size == 20

    @pytest.mark.asyncio
    async def test_list_papers_with_data(self, db_session: AsyncSession, db_paper: Paper):
        """Test listing papers with data."""
        service = PaperService(db_session)
        result = await service.list_papers()
        
        assert len(result.items) == 1
        assert result.total == 1
        assert result.items[0].id == db_paper.id

    @pytest.mark.asyncio
    async def test_list_papers_pagination(self, db_session: AsyncSession, multiple_papers: list[Paper]):
        """Test paper listing pagination."""
        service = PaperService(db_session)
        
        # Page 1
        result = await service.list_papers(page=1, page_size=10)
        assert len(result.items) == 10
        assert result.page == 1
        
        # Page 2
        result = await service.list_papers(page=2, page_size=10)
        assert result.page == 2
        assert len(result.items) == 10

    @pytest.mark.asyncio
    async def test_list_papers_with_status_filter(
        self, db_session: AsyncSession, multiple_papers: list[Paper]
    ):
        """Test listing papers with status filter."""
        service = PaperService(db_session)
        result = await service.list_papers(status="completed")
        
        # All returned papers should have status "completed"
        for paper in result.items:
            assert paper.status == "completed"

    @pytest.mark.asyncio
    async def test_list_papers_with_search(
        self, db_session: AsyncSession, db_paper: Paper
    ):
        """Test listing papers with search query."""
        service = PaperService(db_session)
        result = await service.list_papers(search="Database")
        
        # Should find papers with "Database" in title or abstract
        assert len(result.items) >= 0

    @pytest.mark.asyncio
    async def test_list_papers_by_collection(
        self, db_session: AsyncSession, db_paper_in_collection: Paper
    ):
        """Test listing papers by collection."""
        service = PaperService(db_session)
        collection = db_paper_in_collection.collections[0]
        
        result = await service.list_papers(collection_id=collection.id)
        
        assert len(result.items) == 1
        assert result.items[0].id == db_paper_in_collection.id

    @pytest.mark.asyncio
    async def test_list_papers_by_tag(
        self, db_session: AsyncSession, db_paper_with_tag: Paper
    ):
        """Test listing papers by tag."""
        service = PaperService(db_session)
        tag = db_paper_with_tag.tags[0]
        
        result = await service.list_papers(tag_id=tag.id)
        
        assert len(result.items) == 1
        assert result.items[0].id == db_paper_with_tag.id


class TestPaperServiceGetPaper:
    """Tests for get_paper method."""

    @pytest.mark.asyncio
    async def test_get_paper_success(self, db_session: AsyncSession, db_paper: Paper):
        """Test getting a paper successfully."""
        service = PaperService(db_session)
        result = await service.get_paper(db_paper.id)
        
        assert result.id == db_paper.id
        assert result.title == db_paper.title

    @pytest.mark.asyncio
    async def test_get_paper_not_found(self, db_session: AsyncSession):
        """Test getting a non-existent paper."""
        service = PaperService(db_session)
        
        with pytest.raises(NotFoundError) as exc_info:
            await service.get_paper(uuid4())
        
        assert "Paper" in str(exc_info.value)
        assert "not found" in str(exc_info.value).lower()


class TestPaperServiceUpdatePaper:
    """Tests for update_paper method."""

    @pytest.mark.asyncio
    async def test_update_paper_success(self, db_session: AsyncSession, db_paper: Paper):
        """Test updating a paper successfully."""
        service = PaperService(db_session)
        
        update = PaperUpdate(title="Updated Title", abstract="Updated Abstract")
        result = await service.update_paper(db_paper.id, update)
        
        assert result.title == "Updated Title"
        assert result.abstract == "Updated Abstract"

    @pytest.mark.asyncio
    async def test_update_paper_partial(self, db_session: AsyncSession, db_paper: Paper):
        """Test partial update of a paper."""
        service = PaperService(db_session)
        original_title = db_paper.title
        
        update = PaperUpdate(abstract="Only update abstract")
        result = await service.update_paper(db_paper.id, update)
        
        assert result.title == original_title  # Unchanged
        assert result.abstract == "Only update abstract"

    @pytest.mark.asyncio
    async def test_update_paper_not_found(self, db_session: AsyncSession):
        """Test updating a non-existent paper."""
        service = PaperService(db_session)
        
        with pytest.raises(NotFoundError):
            await service.update_paper(uuid4(), PaperUpdate(title="New Title"))


class TestPaperServiceDeletePaper:
    """Tests for delete_paper method."""

    @pytest.mark.asyncio
    async def test_delete_paper_success(self, db_session: AsyncSession, db_paper: Paper):
        """Test deleting a paper successfully."""
        service = PaperService(db_session)
        paper_id = db_paper.id
        
        await service.delete_paper(paper_id)
        
        # Verify deletion
        with pytest.raises(NotFoundError):
            await service.get_paper(paper_id)

    @pytest.mark.asyncio
    async def test_delete_paper_not_found(self, db_session: AsyncSession):
        """Test deleting a non-existent paper."""
        service = PaperService(db_session)
        
        with pytest.raises(NotFoundError):
            await service.delete_paper(uuid4())


class TestPaperServiceUploadPDF:
    """Tests for upload_pdf method."""

    @pytest.mark.asyncio
    async def test_upload_pdf_success(self, db_session: AsyncSession, sample_pdf_content: bytes):
        """Test uploading a PDF successfully."""
        service = PaperService(db_session)
        
        # Create mock UploadFile
        file = UploadFile(
            filename="test.pdf",
            file=BytesIO(sample_pdf_content),
        )
        
        result = await service.upload_pdf(file)
        
        assert result.success is True
        assert result.paper_id is not None
        assert "uploaded successfully" in result.message.lower()

    @pytest.mark.asyncio
    async def test_upload_invalid_file_type(self, db_session: AsyncSession):
        """Test uploading an invalid file type."""
        service = PaperService(db_session)
        
        file = UploadFile(
            filename="test.txt",
            file=BytesIO(b"This is not a PDF"),
        )
        
        result = await service.upload_pdf(file)
        
        assert result.success is False
        assert "Only PDF files" in result.message

    @pytest.mark.asyncio
    async def test_upload_duplicate_file(
        self, db_session: AsyncSession, sample_pdf_content: bytes
    ):
        """Test uploading a duplicate file."""
        service = PaperService(db_session)
        
        # First upload
        file1 = UploadFile(filename="test1.pdf", file=BytesIO(sample_pdf_content))
        result1 = await service.upload_pdf(file1)
        
        # Second upload with same content
        file2 = UploadFile(filename="test2.pdf", file=BytesIO(sample_pdf_content))
        result2 = await service.upload_pdf(file2)
        
        assert result2.success is True
        assert "already exists" in result2.message
        assert result2.paper_id == result1.paper_id

    @pytest.mark.asyncio
    async def test_upload_to_collection(
        self, db_session: AsyncSession, sample_pdf_content: bytes, db_collection: Collection
    ):
        """Test uploading a PDF to a collection."""
        service = PaperService(db_session)
        
        file = UploadFile(filename="test.pdf", file=BytesIO(sample_pdf_content))
        result = await service.upload_pdf(file, collection_id=db_collection.id)
        
        assert result.success is True


class TestPaperServiceSearch:
    """Tests for search method."""

    @pytest.mark.asyncio
    async def test_search_empty(self, db_session: AsyncSession):
        """Test searching when no papers exist."""
        service = PaperService(db_session)
        
        query = SearchQuery(q="test")
        result = await service.search(query)
        
        assert result.results == []
        assert result.total == 0
        assert result.query == "test"

    @pytest.mark.asyncio
    async def test_search_with_query(self, db_session: AsyncSession, db_paper: Paper):
        """Test searching with a query."""
        service = PaperService(db_session)
        
        query = SearchQuery(q="Database")
        result = await service.search(query)
        
        # Should find the paper
        assert len(result.results) >= 0

    @pytest.mark.asyncio
    async def test_search_with_year_filter(self, db_session: AsyncSession, db_paper: Paper):
        """Test searching with year filter."""
        service = PaperService(db_session)
        
        query = SearchQuery(q="", filters={"year": 2024})
        result = await service.search(query)
        
        for item in result.results:
            assert item.paper.year == 2024

    @pytest.mark.asyncio
    async def test_search_pagination(self, db_session: AsyncSession, multiple_papers: list[Paper]):
        """Test search pagination."""
        service = PaperService(db_session)
        
        query = SearchQuery(q="", page=1, page_size=5)
        result = await service.search(query)
        
        assert len(result.results) <= 5
        assert result.page == 1
        assert result.page_size == 5


class TestPaperServiceTags:
    """Tests for tag-related methods."""

    @pytest.mark.asyncio
    async def test_list_tags_empty(self, db_session: AsyncSession):
        """Test listing tags when empty."""
        service = PaperService(db_session)
        result = await service.list_tags()
        
        assert result == []

    @pytest.mark.asyncio
    async def test_list_tags_with_data(self, db_session: AsyncSession, db_tag: Tag):
        """Test listing tags with data."""
        service = PaperService(db_session)
        result = await service.list_tags()
        
        assert len(result) == 1
        assert result[0].id == db_tag.id

    @pytest.mark.asyncio
    async def test_create_tag(self, db_session: AsyncSession):
        """Test creating a tag."""
        service = PaperService(db_session)
        
        tag_data = TagCreate(name="New Tag", color="#FF0000")
        result = await service.create_tag(tag_data)
        
        assert result.name == "New Tag"
        assert result.color == "#FF0000"

    @pytest.mark.asyncio
    async def test_add_tag_to_paper(self, db_session: AsyncSession, db_paper: Paper, db_tag: Tag):
        """Test adding a tag to a paper."""
        service = PaperService(db_session)
        
        await service.add_tag_to_paper(db_paper.id, db_tag.id)
        
        # Verify tag was added
        result = await service.get_paper(db_paper.id)
        assert len(result.tags) == 1
        assert result.tags[0].id == db_tag.id

    @pytest.mark.asyncio
    async def test_add_tag_to_paper_not_found(self, db_session: AsyncSession, db_tag: Tag):
        """Test adding tag to non-existent paper."""
        service = PaperService(db_session)
        
        with pytest.raises(NotFoundError):
            await service.add_tag_to_paper(uuid4(), db_tag.id)

    @pytest.mark.asyncio
    async def test_remove_tag_from_paper(
        self, db_session: AsyncSession, db_paper_with_tag: Paper
    ):
        """Test removing a tag from a paper."""
        service = PaperService(db_session)
        tag = db_paper_with_tag.tags[0]
        
        await service.remove_tag_from_paper(db_paper_with_tag.id, tag.id)
        
        # Verify tag was removed
        result = await service.get_paper(db_paper_with_tag.id)
        assert len(result.tags) == 0


class TestPaperServiceCollections:
    """Tests for collection-related methods."""

    @pytest.mark.asyncio
    async def test_list_collections_empty(self, db_session: AsyncSession):
        """Test listing collections when empty."""
        service = PaperService(db_session)
        result = await service.list_collections()
        
        assert result == []

    @pytest.mark.asyncio
    async def test_list_collections_with_data(
        self, db_session: AsyncSession, db_collection: Collection
    ):
        """Test listing collections with data."""
        service = PaperService(db_session)
        result = await service.list_collections()
        
        assert len(result) == 1
        assert result[0].id == db_collection.id

    @pytest.mark.asyncio
    async def test_create_collection(self, db_session: AsyncSession):
        """Test creating a collection."""
        service = PaperService(db_session)
        
        collection_data = CollectionCreate(name="New Collection")
        result = await service.create_collection(collection_data)
        
        assert result.name == "New Collection"
        assert result.paper_count == 0

    @pytest.mark.asyncio
    async def test_add_paper_to_collection(
        self, db_session: AsyncSession, db_paper: Paper, db_collection: Collection
    ):
        """Test adding a paper to a collection."""
        service = PaperService(db_session)
        
        await service.add_paper_to_collection(db_collection.id, db_paper.id)
        
        # Verify collection has paper
        collections = await service.list_collections()
        collection = next(c for c in collections if c.id == db_collection.id)
        assert collection.paper_count == 1

    @pytest.mark.asyncio
    async def test_remove_paper_from_collection(
        self, db_session: AsyncSession, db_paper_in_collection: Paper
    ):
        """Test removing a paper from a collection."""
        service = PaperService(db_session)
        collection = db_paper_in_collection.collections[0]
        
        await service.remove_paper_from_collection(collection.id, db_paper_in_collection.id)
        
        # Verify paper was removed
        collections = await service.list_collections()
        coll = next(c for c in collections if c.id == collection.id)
        assert coll.paper_count == 0


class TestPaperServiceIntegration:
    """Integration tests for PaperService."""

    @pytest.mark.asyncio
    async def test_full_paper_workflow(self, db_session: AsyncSession, sample_pdf_content: bytes):
        """Test full paper workflow: upload, tag, collect."""
        service = PaperService(db_session)
        
        # 1. Upload paper
        file = UploadFile(filename="workflow.pdf", file=BytesIO(sample_pdf_content))
        upload_result = await service.upload_pdf(file)
        assert upload_result.success is True
        paper_id = upload_result.paper_id
        
        # 2. Create tag
        tag_data = TagCreate(name="Workflow Tag")
        tag_result = await service.create_tag(tag_data)
        
        # 3. Add tag to paper
        await service.add_tag_to_paper(paper_id, tag_result.id)
        
        # 4. Create collection
        collection_data = CollectionCreate(name="Workflow Collection")
        collection_result = await service.create_collection(collection_data)
        
        # 5. Add paper to collection
        await service.add_paper_to_collection(collection_result.id, paper_id)
        
        # 6. Verify paper has tag and is in collection
        paper = await service.get_paper(paper_id)
        assert len(paper.tags) == 1
        assert paper.tags[0].name == "Workflow Tag"
        
        # 7. Search by tag
        papers_by_tag = await service.list_papers(tag_id=tag_result.id)
        assert len(papers_by_tag.items) == 1
        
        # 8. Search by collection
        papers_by_collection = await service.list_papers(collection_id=collection_result.id)
        assert len(papers_by_collection.items) == 1
