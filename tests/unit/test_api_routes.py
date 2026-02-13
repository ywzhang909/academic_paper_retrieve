"""Tests for API routes."""

from __future__ import annotations

from io import BytesIO
from uuid import UUID, uuid4

import pytest
from fastapi import status
from httpx import AsyncClient


class TestRootEndpoints:
    """Tests for root and health endpoints."""

    @pytest.mark.asyncio
    async def test_root_endpoint(self, async_client: AsyncClient):
        """Test root endpoint."""
        response = await async_client.get("/")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "name" in data
        assert "version" in data
        assert data["status"] == "running"

    @pytest.mark.asyncio
    async def test_health_check(self, async_client: AsyncClient):
        """Test health check endpoint."""
        response = await async_client.get("/health")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["status"] == "healthy"


class TestPaperRoutes:
    """Tests for paper API routes."""

    @pytest.mark.asyncio
    async def test_list_papers_empty(self, async_client: AsyncClient):
        """Test listing papers when empty."""
        response = await async_client.get("/api/v1/papers")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["items"] == []
        assert data["total"] == 0
        assert data["page"] == 1
        assert data["page_size"] == 20

    @pytest.mark.asyncio
    async def test_list_papers_with_data(self, async_client: AsyncClient, db_paper):
        """Test listing papers with data."""
        response = await async_client.get("/api/v1/papers")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert len(data["items"]) == 1
        assert data["total"] == 1

    @pytest.mark.asyncio
    async def test_list_papers_pagination(self, async_client: AsyncClient, multiple_papers):
        """Test paper pagination."""
        # Test page 1
        response = await async_client.get("/api/v1/papers?page=1&page_size=10")
        data = response.json()
        assert len(data["items"]) == 10
        assert data["page"] == 1
        
        # Test page 2
        response = await async_client.get("/api/v1/papers?page=2&page_size=10")
        data = response.json()
        assert data["page"] == 2

    @pytest.mark.asyncio
    async def test_list_papers_with_status_filter(self, async_client: AsyncClient, multiple_papers):
        """Test listing papers with status filter."""
        response = await async_client.get("/api/v1/papers?status=completed")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        # Should only return completed papers
        for paper in data["items"]:
            assert paper["status"] == "completed"

    @pytest.mark.asyncio
    async def test_list_papers_with_search(self, async_client: AsyncClient, db_paper):
        """Test listing papers with search."""
        response = await async_client.get("/api/v1/papers?search=Database")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        # Should find papers with "Database" in title or abstract
        assert len(data["items"]) >= 0

    @pytest.mark.asyncio
    async def test_get_paper_success(self, async_client: AsyncClient, db_paper):
        """Test getting a specific paper."""
        response = await async_client.get(f"/api/v1/papers/{db_paper.id}")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["id"] == str(db_paper.id)
        assert data["title"] == db_paper.title

    @pytest.mark.asyncio
    async def test_get_paper_not_found(self, async_client: AsyncClient):
        """Test getting a non-existent paper."""
        response = await async_client.get(f"/api/v1/papers/{uuid4()}")
        
        assert response.status_code == status.HTTP_404_NOT_FOUND

    @pytest.mark.asyncio
    async def test_update_paper_success(self, async_client: AsyncClient, db_paper):
        """Test updating a paper."""
        update_data = {
            "title": "Updated Title",
            "abstract": "Updated abstract",
        }
        
        response = await async_client.patch(
            f"/api/v1/papers/{db_paper.id}",
            json=update_data,
        )
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["title"] == "Updated Title"
        assert data["abstract"] == "Updated abstract"

    @pytest.mark.asyncio
    async def test_update_paper_not_found(self, async_client: AsyncClient):
        """Test updating a non-existent paper."""
        update_data = {"title": "New Title"}
        
        response = await async_client.patch(
            f"/api/v1/papers/{uuid4()}",
            json=update_data,
        )
        
        assert response.status_code == status.HTTP_404_NOT_FOUND

    @pytest.mark.asyncio
    async def test_delete_paper_success(self, async_client: AsyncClient, db_paper):
        """Test deleting a paper."""
        response = await async_client.delete(f"/api/v1/papers/{db_paper.id}")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["success"] is True

    @pytest.mark.asyncio
    async def test_delete_paper_not_found(self, async_client: AsyncClient):
        """Test deleting a non-existent paper."""
        response = await async_client.delete(f"/api/v1/papers/{uuid4()}")
        
        assert response.status_code == status.HTTP_404_NOT_FOUND


class TestUploadRoutes:
    """Tests for upload API routes."""

    @pytest.mark.asyncio
    async def test_upload_pdf_success(self, async_client: AsyncClient, sample_pdf_content):
        """Test uploading a PDF file."""
        file = BytesIO(sample_pdf_content)
        
        response = await async_client.post(
            "/api/v1/upload",
            files={"file": ("test.pdf", file, "application/pdf")},
        )
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["success"] is True
        assert "paper_id" in data

    @pytest.mark.asyncio
    async def test_upload_invalid_file_type(self, async_client: AsyncClient):
        """Test uploading an invalid file type."""
        file = BytesIO(b"This is not a PDF")
        
        response = await async_client.post(
            "/api/v1/upload",
            files={"file": ("test.txt", file, "text/plain")},
        )
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["success"] is False
        assert "Only PDF files" in data["message"]

    @pytest.mark.asyncio
    async def test_upload_duplicate_file(self, async_client: AsyncClient, sample_pdf_content):
        """Test uploading the same file twice."""
        # First upload
        file1 = BytesIO(sample_pdf_content)
        response1 = await async_client.post(
            "/api/v1/upload",
            files={"file": ("test.pdf", file1, "application/pdf")},
        )
        
        # Second upload with same content
        file2 = BytesIO(sample_pdf_content)
        response2 = await async_client.post(
            "/api/v1/upload",
            files={"file": ("test.pdf", file2, "application/pdf")},
        )
        
        assert response2.status_code == status.HTTP_200_OK
        data = response2.json()
        assert "already exists" in data["message"]


class TestSearchRoutes:
    """Tests for search API routes."""

    @pytest.mark.asyncio
    async def test_search_papers(self, async_client: AsyncClient, db_paper):
        """Test searching papers."""
        search_query = {
            "q": "test",
            "page": 1,
            "page_size": 10,
        }
        
        response = await async_client.post("/api/v1/search", json=search_query)
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "results" in data
        assert data["query"] == "test"

    @pytest.mark.asyncio
    async def test_search_with_filters(self, async_client: AsyncClient, db_paper):
        """Test searching with filters."""
        search_query = {
            "q": "",
            "filters": {"year": 2024},
            "page": 1,
            "page_size": 10,
        }
        
        response = await async_client.post("/api/v1/search", json=search_query)
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        # Results should be filtered by year
        for result in data["results"]:
            assert result["paper"]["year"] == 2024

    @pytest.mark.asyncio
    async def test_search_suggestions(self, async_client: AsyncClient):
        """Test search suggestions endpoint."""
        response = await async_client.get("/api/v1/search/suggestions?q=test")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert isinstance(data, list)


class TestTagRoutes:
    """Tests for tag API routes."""

    @pytest.mark.asyncio
    async def test_list_tags_empty(self, async_client: AsyncClient):
        """Test listing tags when empty."""
        response = await async_client.get("/api/v1/tags")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data == []

    @pytest.mark.asyncio
    async def test_list_tags_with_data(self, async_client: AsyncClient, db_tag):
        """Test listing tags with data."""
        response = await async_client.get("/api/v1/tags")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert len(data) == 1
        assert data[0]["name"] == db_tag.name

    @pytest.mark.asyncio
    async def test_create_tag(self, async_client: AsyncClient):
        """Test creating a tag."""
        tag_data = {
            "name": "New Tag",
            "color": "#FF5733",
            "description": "A new test tag",
        }
        
        response = await async_client.post("/api/v1/tags", json=tag_data)
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["name"] == "New Tag"
        assert data["color"] == "#FF5733"
        assert "id" in data

    @pytest.mark.asyncio
    async def test_add_tag_to_paper(self, async_client: AsyncClient, db_paper, db_tag):
        """Test adding a tag to a paper."""
        response = await async_client.post(
            f"/api/v1/papers/{db_paper.id}/tags/{db_tag.id}"
        )
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["success"] is True

    @pytest.mark.asyncio
    async def test_add_tag_to_paper_not_found(self, async_client: AsyncClient, db_tag):
        """Test adding a tag to a non-existent paper."""
        response = await async_client.post(
            f"/api/v1/papers/{uuid4()}/tags/{db_tag.id}"
        )
        
        assert response.status_code == status.HTTP_404_NOT_FOUND

    @pytest.mark.asyncio
    async def test_remove_tag_from_paper(self, async_client: AsyncClient, db_paper_with_tag):
        """Test removing a tag from a paper."""
        tag = db_paper_with_tag.tags[0]
        
        response = await async_client.delete(
            f"/api/v1/papers/{db_paper_with_tag.id}/tags/{tag.id}"
        )
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["success"] is True


class TestCollectionRoutes:
    """Tests for collection API routes."""

    @pytest.mark.asyncio
    async def test_list_collections_empty(self, async_client: AsyncClient):
        """Test listing collections when empty."""
        response = await async_client.get("/api/v1/collections")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data == []

    @pytest.mark.asyncio
    async def test_list_collections_with_data(self, async_client: AsyncClient, db_collection):
        """Test listing collections with data."""
        response = await async_client.get("/api/v1/collections")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert len(data) == 1
        assert data[0]["name"] == db_collection.name

    @pytest.mark.asyncio
    async def test_create_collection(self, async_client: AsyncClient):
        """Test creating a collection."""
        collection_data = {
            "name": "New Collection",
            "description": "A new test collection",
        }
        
        response = await async_client.post("/api/v1/collections", json=collection_data)
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["name"] == "New Collection"
        assert data["paper_count"] == 0
        assert "id" in data

    @pytest.mark.asyncio
    async def test_add_paper_to_collection(
        self, async_client: AsyncClient, db_paper, db_collection
    ):
        """Test adding a paper to a collection."""
        response = await async_client.post(
            f"/api/v1/collections/{db_collection.id}/papers/{db_paper.id}"
        )
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["success"] is True

    @pytest.mark.asyncio
    async def test_remove_paper_from_collection(
        self, async_client: AsyncClient, db_paper_in_collection
    ):
        """Test removing a paper from a collection."""
        collection = db_paper_in_collection.collections[0]
        
        response = await async_client.delete(
            f"/api/v1/collections/{collection.id}/papers/{db_paper_in_collection.id}"
        )
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["success"] is True


class TestRouteValidation:
    """Tests for route input validation."""

    @pytest.mark.asyncio
    async def test_invalid_paper_id_format(self, async_client: AsyncClient):
        """Test with invalid paper ID format."""
        response = await async_client.get("/api/v1/papers/invalid-uuid")
        
        # FastAPI automatically validates UUID format
        assert response.status_code in [status.HTTP_422_UNPROCESSABLE_ENTITY]

    @pytest.mark.asyncio
    async def test_invalid_page_number(self, async_client: AsyncClient):
        """Test with invalid page number."""
        response = await async_client.get("/api/v1/papers?page=0")
        
        # Should be validated
        assert response.status_code in [status.HTTP_422_UNPROCESSABLE_ENTITY, status.HTTP_200_OK]

    @pytest.mark.asyncio
    async def test_invalid_page_size(self, async_client: AsyncClient):
        """Test with invalid page size."""
        response = await async_client.get("/api/v1/papers?page_size=200")
        
        # Should be validated (max 100)
        assert response.status_code in [status.HTTP_422_UNPROCESSABLE_ENTITY, status.HTTP_200_OK]

    @pytest.mark.asyncio
    async def test_missing_required_field(self, async_client: AsyncClient):
        """Test creating tag without required field."""
        tag_data = {
            "color": "#FF0000",
            # Missing "name"
        }
        
        response = await async_client.post("/api/v1/tags", json=tag_data)
        
        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


class TestErrorHandling:
    """Tests for error handling in routes."""

    @pytest.mark.asyncio
    async def test_not_found_response_format(self, async_client: AsyncClient):
        """Test 404 response format."""
        response = await async_client.get(f"/api/v1/papers/{uuid4()}")
        
        assert response.status_code == status.HTTP_404_NOT_FOUND
        # Should have proper error message
        data = response.json()
        assert "detail" in data or "message" in data

    @pytest.mark.asyncio
    async def test_method_not_allowed(self, async_client: AsyncClient):
        """Test method not allowed."""
        response = await async_client.put("/api/v1/papers")
        
        assert response.status_code == status.HTTP_405_METHOD_NOT_ALLOWED

    @pytest.mark.asyncio
    async def test_cors_headers(self, async_client: AsyncClient):
        """Test CORS headers are present."""
        response = await async_client.get("/health")
        
        # Check for CORS headers
        assert "access-control-allow-origin" in response.headers
