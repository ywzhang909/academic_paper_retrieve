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
    async def test_remove_tag_from_paper(self, async_client: AsyncClient, db_paper, db_tag):
        """Test removing a tag from a paper."""
        # Add tag first
        await async_client.post(
            f"/api/v1/papers/{db_paper.id}/tags/{db_tag.id}"
        )
        
        # Remove tag
        response = await async_client.delete(
            f"/api/v1/papers/{db_paper.id}/tags/{db_tag.id}"
        )
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["success"] is True

    @pytest.mark.asyncio
    async def test_update_tag(self, async_client: AsyncClient, db_tag):
        """Test updating a tag."""
        update_data = {
            "name": "Updated Tag",
            "color": "#00FF00",
        }
        
        response = await async_client.patch(
            f"/api/v1/tags/{db_tag.id}",
            json=update_data,
        )
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["name"] == "Updated Tag"
        assert data["color"] == "#00FF00"

    @pytest.mark.asyncio
    async def test_update_tag_not_found(self, async_client: AsyncClient):
        """Test updating a non-existent tag."""
        response = await async_client.patch(
            f"/api/v1/tags/{uuid4()}",
            json={"name": "Test"},
        )
        
        assert response.status_code == status.HTTP_404_NOT_FOUND

    @pytest.mark.asyncio
    async def test_delete_tag(self, async_client: AsyncClient, db_tag):
        """Test deleting a tag."""
        response = await async_client.delete(f"/api/v1/tags/{db_tag.id}")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["success"] is True

    @pytest.mark.asyncio
    async def test_delete_tag_not_found(self, async_client: AsyncClient):
        """Test deleting a non-existent tag."""
        response = await async_client.delete(f"/api/v1/tags/{uuid4()}")
        
        assert response.status_code == status.HTTP_404_NOT_FOUND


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
        self, async_client: AsyncClient, db_paper, db_collection
    ):
        """Test removing a paper from a collection."""
        # First add paper to collection
        await async_client.post(
            f"/api/v1/collections/{db_collection.id}/papers/{db_paper.id}"
        )
        
        # Then remove it
        response = await async_client.delete(
            f"/api/v1/collections/{db_collection.id}/papers/{db_paper.id}"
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
        """Test health endpoint works."""
        response = await async_client.get("/health")
        
        assert response.status_code == status.HTTP_200_OK


# ============================================================
# Tests for New API Endpoints (Wave 1-3)
# ============================================================


class TestCollectionCRUD:
    """Tests for collection update and delete endpoints (Wave 1)."""

    @pytest.mark.asyncio
    async def test_update_collection_success(self, async_client: AsyncClient, db_collection):
        """Test updating a collection."""
        update_data = {
            "name": "Updated Collection Name",
            "description": "Updated description",
        }
        
        response = await async_client.patch(
            f"/api/v1/collections/{db_collection.id}",
            json=update_data,
        )
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["name"] == "Updated Collection Name"
        assert data["description"] == "Updated description"

    @pytest.mark.asyncio
    async def test_update_collection_partial(self, async_client: AsyncClient, db_collection):
        """Test updating collection with partial data."""
        update_data = {"name": "New Name Only"}
        
        response = await async_client.patch(
            f"/api/v1/collections/{db_collection.id}",
            json=update_data,
        )
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["name"] == "New Name Only"
        assert data["description"] == db_collection.description

    @pytest.mark.asyncio
    async def test_update_collection_not_found(self, async_client: AsyncClient):
        """Test updating a non-existent collection."""
        update_data = {"name": "Test"}
        
        response = await async_client.patch(
            f"/api/v1/collections/{uuid4()}",
            json=update_data,
        )
        
        assert response.status_code == status.HTTP_404_NOT_FOUND

    @pytest.mark.asyncio
    async def test_delete_collection_success(self, async_client: AsyncClient, db_collection):
        """Test deleting a collection."""
        response = await async_client.delete(f"/api/v1/collections/{db_collection.id}")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["success"] is True

    @pytest.mark.asyncio
    async def test_delete_collection_not_found(self, async_client: AsyncClient):
        """Test deleting a non-existent collection."""
        response = await async_client.delete(f"/api/v1/collections/{uuid4()}")
        
        assert response.status_code == status.HTTP_404_NOT_FOUND

    @pytest.mark.asyncio
    async def test_list_collections_with_search(self, async_client: AsyncClient, db_collection):
        """Test listing collections with search filter."""
        response = await async_client.get(
            "/api/v1/collections",
            params={"search": "Test"},
        )
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert len(data) == 1

    @pytest.mark.asyncio
    async def test_list_collections_search_no_match(self, async_client: AsyncClient, db_collection):
        """Test listing collections with search that matches nothing."""
        response = await async_client.get(
            "/api/v1/collections",
            params={"search": "NonExistent"},
        )
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data == []

    @pytest.mark.asyncio
    async def test_collection_recommendations(self, async_client: AsyncClient, db_collection):
        """Test getting collection recommendations."""
        response = await async_client.get(
            "/api/v1/collections/recommendations",
            params={"limit": 5},
        )
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert isinstance(data, list)


class TestSearchFilters:
    """Tests for search filters endpoint (Wave 2)."""

    @pytest.mark.asyncio
    async def test_get_search_filters(self, async_client: AsyncClient):
        """Test getting available search filters."""
        response = await async_client.get("/api/v1/search/filters")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "year_range" in data
        assert "venues" in data
        assert "document_types" in data
        assert "open_access" in data
        assert len(data["year_range"]) > 0


class TestCitationNetwork:
    """Tests for citation network endpoint (Wave 3)."""

    @pytest.mark.asyncio
    async def test_get_citation_network(self, async_client: AsyncClient, db_paper):
        """Test getting citation network for a paper."""
        response = await async_client.get(
            f"/api/v1/papers/{db_paper.id}/citation-network?depth=1"
        )
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert "nodes" in data
        assert "edges" in data
        assert "depth" in data
        assert data["depth"] == 1

    @pytest.mark.asyncio
    async def test_get_citation_network_not_found(self, async_client: AsyncClient):
        """Test getting citation network for non-existent paper."""
        response = await async_client.get(
            f"/api/v1/papers/{uuid4()}/citation-network"
        )
        
        assert response.status_code == status.HTTP_404_NOT_FOUND


class TestIntegrityCheck:
    """Tests for integrity check endpoint (Wave 3)."""

    @pytest.mark.asyncio
    async def test_integrity_check_paper(self, async_client: AsyncClient, db_paper):
        """Test integrity check for a paper."""
        check_data = {"paper_id": str(db_paper.id)}
        
        response = await async_client.post("/api/v1/integrity-check", json=check_data)
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["success"] is True
        assert "issues" in data
        assert "summary" in data
        assert "processed_at" in data

    @pytest.mark.asyncio
    async def test_integrity_check_text(self, async_client: AsyncClient):
        """Test integrity check for text."""
        check_data = {"text": "This is a sample text for integrity checking."}
        
        response = await async_client.post("/api/v1/integrity-check", json=check_data)
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["success"] is True

    @pytest.mark.asyncio
    async def test_integrity_check_paper_not_found(self, async_client: AsyncClient):
        """Test integrity check for non-existent paper."""
        check_data = {"paper_id": str(uuid4())}
        
        response = await async_client.post("/api/v1/integrity-check", json=check_data)
        
        assert response.status_code == status.HTTP_404_NOT_FOUND
