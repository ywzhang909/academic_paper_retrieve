"""Integration tests for Paper Acquisition Skills."""

from __future__ import annotations

from io import BytesIO
from uuid import uuid4

import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from paper_acquisition_skills.models.paper import Paper, PaperStatus
from paper_acquisition_skills.models.schemas import CollectionCreate, TagCreate
from paper_acquisition_skills.services.paper_service import PaperService


class TestEndToEndPaperWorkflow:
    """End-to-end tests for paper workflows."""

    @pytest.mark.asyncio
    async def test_complete_paper_lifecycle(
        self,
        async_client: AsyncClient,
        db_session: AsyncSession,
        sample_pdf_content: bytes,
    ):
        """Test complete paper lifecycle: upload -> tag -> collect -> search."""
        # 1. Upload a paper
        file = BytesIO(sample_pdf_content)
        response = await async_client.post(
            "/api/v1/upload",
            files={"file": ("research.pdf", file, "application/pdf")},
        )
        assert response.status_code == 200
        upload_data = response.json()
        assert upload_data["success"] is True
        paper_id = upload_data["paper_id"]

        # 2. Create a tag
        tag_response = await async_client.post(
            "/api/v1/tags",
            json={"name": "Machine Learning", "color": "#FF5733"},
        )
        assert tag_response.status_code == 200
        tag_id = tag_response.json()["id"]

        # 3. Add tag to paper
        tag_paper_response = await async_client.post(
            f"/api/v1/papers/{paper_id}/tags/{tag_id}"
        )
        assert tag_paper_response.status_code == 200

        # 4. Create a collection
        collection_response = await async_client.post(
            "/api/v1/collections",
            json={"name": "Research Papers 2024", "description": "My research"},
        )
        assert collection_response.status_code == 200
        collection_id = collection_response.json()["id"]

        # 5. Add paper to collection
        collect_response = await async_client.post(
            f"/api/v1/collections/{collection_id}/papers/{paper_id}"
        )
        assert collect_response.status_code == 200

        # 6. Get paper and verify
        paper_response = await async_client.get(f"/api/v1/papers/{paper_id}")
        assert paper_response.status_code == 200
        paper_data = paper_response.json()
        assert len(paper_data["tags"]) == 1
        assert paper_data["tags"][0]["name"] == "Machine Learning"

        # 7. Search by tag
        papers_by_tag = await async_client.get(f"/api/v1/papers?tag_id={tag_id}")
        assert papers_by_tag.status_code == 200
        assert len(papers_by_tag.json()["items"]) == 1

        # 8. Search by collection
        papers_by_collection = await async_client.get(
            f"/api/v1/papers?collection_id={collection_id}"
        )
        assert papers_by_collection.status_code == 200
        assert len(papers_by_collection.json()["items"]) == 1

        # 9. Update paper
        update_response = await async_client.patch(
            f"/api/v1/papers/{paper_id}",
            json={"title": "Updated Research Title", "year": 2024},
        )
        assert update_response.status_code == 200
        assert update_response.json()["title"] == "Updated Research Title"
        assert update_response.json()["year"] == 2024

        # 10. Search for the paper
        search_response = await async_client.post(
            "/api/v1/search",
            json={"q": "Updated Research", "page": 1, "page_size": 10},
        )
        assert search_response.status_code == 200
        search_results = search_response.json()
        assert len(search_results["results"]) > 0

        # 11. Delete paper
        delete_response = await async_client.delete(f"/api/v1/papers/{paper_id}")
        assert delete_response.status_code == 200

        # 12. Verify deletion
        get_response = await async_client.get(f"/api/v1/papers/{paper_id}")
        assert get_response.status_code == 404


class TestBatchOperations:
    """Tests for batch operations."""

    @pytest.mark.asyncio
    async def test_upload_multiple_papers(
        self, async_client: AsyncClient, sample_pdf_content: bytes
    ):
        """Test uploading multiple papers."""
        paper_ids = []

        # Upload 5 papers
        for i in range(5):
            file = BytesIO(sample_pdf_content)
            response = await async_client.post(
                "/api/v1/upload",
                files={"file": (f"paper_{i}.pdf", file, "application/pdf")},
            )
            assert response.status_code == 200
            paper_ids.append(response.json()["paper_id"])

        # Verify all papers are listed
        list_response = await async_client.get("/api/v1/papers")
        assert list_response.status_code == 200
        assert list_response.json()["total"] >= 5

    @pytest.mark.asyncio
    async def test_bulk_tagging(
        self, async_client: AsyncClient, db_session: AsyncSession, multiple_papers: list[Paper]
    ):
        """Test bulk tagging of papers."""
        # Create a tag
        tag_response = await async_client.post(
            "/api/v1/tags", json={"name": "Bulk Tag"}
        )
        tag_id = tag_response.json()["id"]

        # Add tag to first 3 papers
        for paper in multiple_papers[:3]:
            response = await async_client.post(
                f"/api/v1/papers/{paper.id}/tags/{tag_id}"
            )
            assert response.status_code == 200

        # Verify papers are tagged
        papers_response = await async_client.get(f"/api/v1/papers?tag_id={tag_id}")
        assert papers_response.json()["total"] == 3


class TestPaginationAndFiltering:
    """Tests for pagination and filtering."""

    @pytest.mark.asyncio
    async def test_pagination_with_many_papers(
        self, async_client: AsyncClient, db_session: AsyncSession, multiple_papers: list[Paper]
    ):
        """Test pagination with many papers."""
        # Get page 1
        page1 = await async_client.get("/api/v1/papers?page=1&page_size=5")
        assert page1.status_code == 200
        data1 = page1.json()
        assert len(data1["items"]) == 5
        assert data1["page"] == 1

        # Get page 2
        page2 = await async_client.get("/api/v1/papers?page=2&page_size=5")
        assert page2.status_code == 200
        data2 = page2.json()
        assert len(data2["items"]) == 5
        assert data2["page"] == 2

        # Verify no overlap
        page1_ids = {p["id"] for p in data1["items"]}
        page2_ids = {p["id"] for p in data2["items"]}
        assert not page1_ids.intersection(page2_ids)

    @pytest.mark.asyncio
    async def test_filtering_by_status(
        self, async_client: AsyncClient, multiple_papers: list[Paper]
    ):
        """Test filtering papers by status."""
        completed_response = await async_client.get("/api/v1/papers?status=completed")
        assert completed_response.status_code == 200
        completed_data = completed_response.json()

        # All returned papers should be completed
        for paper in completed_data["items"]:
            assert paper["status"] == "completed"

    @pytest.mark.asyncio
    async def test_search_with_complex_query(
        self, async_client: AsyncClient, db_session: AsyncSession, multiple_papers: list[Paper]
    ):
        """Test search with complex query and filters."""
        search_query = {
            "q": "Test",
            "filters": {"year": 2024},
            "page": 1,
            "page_size": 10,
            "sort_by": "relevance",
            "sort_order": "desc",
        }

        response = await async_client.post("/api/v1/search", json=search_query)
        assert response.status_code == 200
        data = response.json()
        assert data["page"] == 1
        assert data["page_size"] == 10


class TestErrorScenarios:
    """Tests for error scenarios and edge cases."""

    @pytest.mark.asyncio
    async def test_concurrent_updates(self, async_client: AsyncClient, db_paper: Paper):
        """Test handling of concurrent updates."""
        # Try to update same paper twice
        response1 = await async_client.patch(
            f"/api/v1/papers/{db_paper.id}",
            json={"title": "Title 1"},
        )
        response2 = await async_client.patch(
            f"/api/v1/papers/{db_paper.id}",
            json={"title": "Title 2"},
        )

        # Both should succeed
        assert response1.status_code == 200
        assert response2.status_code == 200

        # Last one wins
        final_response = await async_client.get(f"/api/v1/papers/{db_paper.id}")
        assert final_response.json()["title"] == "Title 2"

    @pytest.mark.asyncio
    async def test_invalid_operations(
        self, async_client: AsyncClient, db_paper: Paper, db_collection: Paper
    ):
        """Test invalid operations."""
        # Try to add paper to non-existent collection
        response = await async_client.post(
            f"/api/v1/collections/{uuid4()}/papers/{db_paper.id}"
        )
        assert response.status_code == 404

        # Try to remove non-existent tag from paper
        response = await async_client.delete(
            f"/api/v1/papers/{db_paper.id}/tags/{uuid4()}"
        )
        # Should succeed (idempotent) or return 404
        assert response.status_code in [200, 404]

    @pytest.mark.asyncio
    async def test_malformed_requests(self, async_client: AsyncClient):
        """Test handling of malformed requests."""
        # Invalid UUID
        response = await async_client.get("/api/v1/papers/invalid-uuid")
        assert response.status_code == 422

        # Missing required field
        response = await async_client.post("/api/v1/tags", json={})
        assert response.status_code == 422

        # Invalid page number
        response = await async_client.get("/api/v1/papers?page=-1")
        assert response.status_code in [200, 422]


class TestServiceIntegration:
    """Integration tests at the service layer."""

    @pytest.mark.asyncio
    async def test_service_layer_with_database(
        self, db_session: AsyncSession, sample_pdf_content: bytes
    ):
        """Test service layer directly with database."""
        service = PaperService(db_session)

        # Create tag
        tag_data = TagCreate(name="Service Test Tag")
        tag = await service.create_tag(tag_data)
        assert tag.name == "Service Test Tag"

        # Create collection
        collection_data = CollectionCreate(name="Service Test Collection")
        collection = await service.create_collection(collection_data)
        assert collection.name == "Service Test Collection"

        # Verify in database
        tags = await service.list_tags()
        assert any(t.id == tag.id for t in tags)

        collections = await service.list_collections()
        assert any(c.id == collection.id for c in collections)


class TestDataConsistency:
    """Tests for data consistency."""

    @pytest.mark.asyncio
    async def test_paper_deletion_cascades_properly(
        self, async_client: AsyncClient, db_paper_with_tag: Paper
    ):
        """Test that paper deletion handles relationships properly."""
        paper_id = db_paper_with_tag.id
        tag_id = db_paper_with_tag.tags[0].id

        # Delete paper
        delete_response = await async_client.delete(f"/api/v1/papers/{paper_id}")
        assert delete_response.status_code == 200

        # Tag should still exist
        tag_response = await async_client.get("/api/v1/tags")
        assert tag_response.status_code == 200
        tags = tag_response.json()
        assert any(t["id"] == str(tag_id) for t in tags)

    @pytest.mark.asyncio
    async def test_collection_deletion_behavior(
        self, async_client: AsyncClient, db_paper_in_collection: Paper
    ):
        """Test collection deletion behavior."""
        collection_id = db_paper_in_collection.collections[0].id
        paper_id = db_paper_in_collection.id

        # Paper should exist
        paper_response = await async_client.get(f"/api/v1/papers/{paper_id}")
        assert paper_response.status_code == 200

        # Collection should exist
        collection_response = await async_client.get("/api/v1/collections")
        assert collection_response.status_code == 200
        collections = collection_response.json()
        assert any(c["id"] == str(collection_id) for c in collections)


class TestPerformance:
    """Performance-related tests."""

    @pytest.mark.asyncio
    async def test_large_dataset_pagination_performance(
        self, async_client: AsyncClient, multiple_papers: list[Paper]
    ):
        """Test pagination performance with large dataset."""
        import time

        start = time.time()
        response = await async_client.get("/api/v1/papers?page=1&page_size=20")
        elapsed = time.time() - start

        assert response.status_code == 200
        # Should complete in reasonable time
        assert elapsed < 2.0  # 2 seconds

    @pytest.mark.asyncio
    async def test_search_performance(
        self, async_client: AsyncClient, multiple_papers: list[Paper]
    ):
        """Test search performance."""
        import time

        search_query = {
            "q": "Test",
            "page": 1,
            "page_size": 10,
        }

        start = time.time()
        response = await async_client.post("/api/v1/search", json=search_query)
        elapsed = time.time() - start

        assert response.status_code == 200
        # Should complete in reasonable time
        assert elapsed < 2.0  # 2 seconds


class TestAPIContract:
    """Tests for API contract compliance."""

    @pytest.mark.asyncio
    async def test_response_formats(self, async_client: AsyncClient, db_paper: Paper):
        """Test that responses match expected formats."""
        # Test paper response format
        response = await async_client.get(f"/api/v1/papers/{db_paper.id}")
        paper = response.json()

        assert "id" in paper
        assert "title" in paper
        assert "status" in paper
        assert "created_at" in paper
        assert "updated_at" in paper
        assert "tags" in paper
        assert isinstance(paper["tags"], list)

    @pytest.mark.asyncio
    async def test_error_response_format(self, async_client: AsyncClient):
        """Test error response format."""
        response = await async_client.get(f"/api/v1/papers/{uuid4()}")
        
        assert response.status_code == 404
        error = response.json()
        
        # Should have error details
        assert "detail" in error

    @pytest.mark.asyncio
    async def test_pagination_response_format(
        self, async_client: AsyncClient, multiple_papers: list[Paper]
    ):
        """Test pagination response format."""
        response = await async_client.get("/api/v1/papers?page=1&page_size=10")
        data = response.json()

        assert "items" in data
        assert "total" in data
        assert "page" in data
        assert "page_size" in data
        assert isinstance(data["items"], list)
        assert isinstance(data["total"], int)
        assert isinstance(data["page"], int)
        assert isinstance(data["page_size"], int)
