"""Tests for Pydantic schemas."""

from __future__ import annotations

from uuid import UUID, uuid4

import pytest
from pydantic import ValidationError

from paper_acquisition_skills.models.schemas import (
    Author,
    CollectionBase,
    CollectionCreate,
    CollectionResponse,
    PaperBase,
    PaperCreate,
    PaperInDB,
    PaperListResponse,
    PaperResponse,
    PaperUpdate,
    SearchQuery,
    SearchResponse,
    SearchResult,
    TagBase,
    TagCreate,
    TagResponse,
    UploadResponse,
    WorkflowStatus,
    WorkflowStep,
)


class TestAuthorSchema:
    """Tests for Author schema."""

    def test_create_author(self):
        """Test creating an author."""
        author = Author(name="John Doe")
        assert author.name == "John Doe"
        assert author.orcid is None
        assert author.affiliation is None
        assert author.email is None

    def test_create_author_with_all_fields(self):
        """Test creating author with all fields."""
        author = Author(
            name="John Doe",
            orcid="0000-0000-0000-0000",
            affiliation="Test University",
            email="john@example.com",
        )
        assert author.name == "John Doe"
        assert author.orcid == "0000-0000-0000-0000"
        assert author.affiliation == "Test University"
        assert author.email == "john@example.com"

    def test_author_name_required(self):
        """Test that name is required."""
        with pytest.raises(ValidationError):
            Author()


class TestPaperSchemas:
    """Tests for Paper schemas."""

    def test_paper_base(self):
        """Test PaperBase schema."""
        paper = PaperBase(
            title="Test Title",
            abstract="Test abstract",
            doi="10.1234/test",
        )
        assert paper.title == "Test Title"
        assert paper.abstract == "Test abstract"
        assert paper.doi == "10.1234/test"
        assert paper.authors == []
        assert paper.keywords == []

    def test_paper_create(self):
        """Test PaperCreate schema."""
        paper = PaperCreate(
            title="Test Title",
            authors=[Author(name="Author 1")],
            year=2024,
        )
        assert paper.title == "Test Title"
        assert len(paper.authors) == 1

    def test_paper_update(self):
        """Test PaperUpdate schema."""
        update = PaperUpdate(title="New Title")
        assert update.title == "New Title"
        assert update.authors is None

    def test_paper_update_empty(self):
        """Test PaperUpdate with no fields."""
        update = PaperUpdate()
        assert update.title is None
        assert update.abstract is None

    def test_paper_in_db(self):
        """Test PaperInDB schema."""
        paper_id = uuid4()
        paper = PaperInDB(
            id=paper_id,
            title="Test",
            status="completed",
            created_at="2024-01-01T00:00:00",
            updated_at="2024-01-01T00:00:00",
        )
        assert paper.id == paper_id
        assert paper.status == "completed"

    def test_paper_response(self):
        """Test PaperResponse schema."""
        paper = PaperResponse(
            id=uuid4(),
            title="Test",
            status="pending",
            created_at="2024-01-01T00:00:00",
            updated_at="2024-01-01T00:00:00",
            tags=[],
        )
        assert paper.tags == []

    def test_paper_list_response(self):
        """Test PaperListResponse schema."""
        response = PaperListResponse(
            items=[],
            total=0,
            page=1,
            page_size=20,
        )
        assert response.total == 0
        assert response.page == 1


class TestTagSchemas:
    """Tests for Tag schemas."""

    def test_tag_base(self):
        """Test TagBase schema."""
        tag = TagBase(name="Test Tag")
        assert tag.name == "Test Tag"
        assert tag.color is None
        assert tag.description is None

    def test_tag_create(self):
        """Test TagCreate schema."""
        tag = TagCreate(
            name="ML",
            color="#FF0000",
            description="Machine Learning",
        )
        assert tag.name == "ML"
        assert tag.color == "#FF0000"

    def test_tag_response(self):
        """Test TagResponse schema."""
        tag = TagResponse(
            id=uuid4(),
            name="Test",
            created_at="2024-01-01T00:00:00",
        )
        assert isinstance(tag.id, UUID)


class TestCollectionSchemas:
    """Tests for Collection schemas."""

    def test_collection_base(self):
        """Test CollectionBase schema."""
        collection = CollectionBase(name="My Collection")
        assert collection.name == "My Collection"
        assert collection.description is None
        assert collection.parent_id is None

    def test_collection_create(self):
        """Test CollectionCreate schema."""
        collection = CollectionCreate(
            name="Research",
            description="Research papers",
            parent_id=uuid4(),
        )
        assert collection.name == "Research"
        assert collection.parent_id is not None

    def test_collection_response(self):
        """Test CollectionResponse schema."""
        collection = CollectionResponse(
            id=uuid4(),
            name="Test",
            created_at="2024-01-01T00:00:00",
            updated_at="2024-01-01T00:00:00",
            paper_count=5,
        )
        assert collection.paper_count == 5


class TestSearchSchemas:
    """Tests for Search schemas."""

    def test_search_query(self):
        """Test SearchQuery schema."""
        query = SearchQuery(q="machine learning")
        assert query.q == "machine learning"
        assert query.filters == {}
        assert query.page == 1
        assert query.page_size == 20
        assert query.sort_by == "relevance"

    def test_search_query_custom_params(self):
        """Test SearchQuery with custom parameters."""
        query = SearchQuery(
            q="test",
            filters={"year": 2024},
            page=2,
            page_size=50,
            sort_by="date",
            sort_order="asc",
        )
        assert query.page == 2
        assert query.page_size == 50
        assert query.filters["year"] == 2024

    def test_search_query_page_size_validation(self):
        """Test SearchQuery page_size validation."""
        with pytest.raises(ValidationError):
            SearchQuery(q="test", page_size=0)
        
        with pytest.raises(ValidationError):
            SearchQuery(q="test", page_size=101)

    def test_search_result(self):
        """Test SearchResult schema."""
        from datetime import datetime
        result = SearchResult(
            paper={
                "id": str(uuid4()),
                "title": "Test",
                "status": "completed",
                "created_at": datetime.now(),
                "updated_at": datetime.now(),
            },
            score=0.95,
        )
        assert result.score == 0.95
        assert result.highlights is None

    def test_search_response(self):
        """Test SearchResponse schema."""
        response = SearchResponse(
            query="test",
            results=[],
            total=0,
            page=1,
            page_size=20,
            processing_time_ms=123.45,
        )
        assert response.query == "test"
        assert response.processing_time_ms == 123.45


class TestUploadResponse:
    """Tests for UploadResponse schema."""

    def test_upload_response_success(self):
        """Test successful upload response."""
        response = UploadResponse(
            success=True,
            paper_id=uuid4(),
            message="Upload successful",
        )
        assert response.success is True
        assert response.paper_id is not None
        assert response.error is None

    def test_upload_response_error(self):
        """Test error upload response."""
        response = UploadResponse(
            success=False,
            message="Upload failed",
            error="Invalid file type",
        )
        assert response.success is False
        assert response.paper_id is None
        assert response.error == "Invalid file type"


class TestWorkflowSchemas:
    """Tests for Workflow schemas."""

    def test_workflow_step(self):
        """Test WorkflowStep schema."""
        step = WorkflowStep(
            id="step-1",
            name="Extract Metadata",
            status="completed",
            progress=100.0,
        )
        assert step.id == "step-1"
        assert step.progress == 100.0

    def test_workflow_step_progress_validation(self):
        """Test WorkflowStep progress validation."""
        with pytest.raises(ValidationError):
            WorkflowStep(id="1", name="Test", status="running", progress=-1)
        
        with pytest.raises(ValidationError):
            WorkflowStep(id="1", name="Test", status="running", progress=101)

    def test_workflow_status(self):
        """Test WorkflowStatus schema."""
        workflow = WorkflowStatus(
            workflow_id=uuid4(),
            name="Test Workflow",
            status="running",
            steps=[],
            created_at="2024-01-01T00:00:00",
            updated_at="2024-01-01T00:00:00",
        )
        assert workflow.status == "running"
        assert workflow.steps == []


class TestSchemaValidation:
    """Tests for schema validation edge cases."""

    def test_empty_string_validation(self):
        """Test empty string handling."""
        # Empty strings are generally allowed
        author = Author(name="")
        assert author.name == ""

    def test_whitespace_handling(self):
        """Test whitespace in strings."""
        author = Author(name="  John Doe  ")
        # Pydantic doesn't strip by default unless configured
        assert author.name == "  John Doe  "

    def test_uuid_validation(self):
        """Test UUID field validation."""
        with pytest.raises(ValidationError):
            TagResponse(id="invalid-uuid", name="Test", created_at="2024-01-01T00:00:00")

    def test_datetime_format(self):
        """Test datetime field format."""
        # Should accept ISO format
        paper = PaperInDB(
            id=uuid4(),
            title="Test",
            status="completed",
            created_at="2024-01-15T10:30:00+00:00",
            updated_at="2024-01-15T10:30:00Z",
        )
        assert paper.created_at is not None

    def test_invalid_datetime(self):
        """Test invalid datetime format."""
        with pytest.raises(ValidationError):
            PaperInDB(
                id=uuid4(),
                title="Test",
                status="completed",
                created_at="invalid-date",
                updated_at="2024-01-01T00:00:00",
            )

    def test_extra_fields_allowed(self):
        """Test that extra fields are ignored by default in Pydantic v2."""
        # Pydantic v2 ignores extra fields by default (extra='ignore')
        author = Author(name="Test", extra_field="ignored")
        assert author.name == "Test"
        # Extra fields are silently ignored

    def test_nested_validation(self):
        """Test nested schema validation."""
        with pytest.raises(ValidationError):
            PaperCreate(
                title="Test",
                authors=[{"invalid": "author"}],  # Missing required 'name'
            )
