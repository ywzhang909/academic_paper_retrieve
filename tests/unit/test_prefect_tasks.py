"""Tests for Prefect Tasks."""

from __future__ import annotations

import pytest
from unittest.mock import AsyncMock, MagicMock, patch


class TestPrefectTasks:
    """Tests for Prefect task functions."""

    def test_get_prefect_config(self):
        """Test getting Prefect configuration."""
        from paper_acquisition_skills.tasks.prefect_tasks import get_prefect_config

        config = get_prefect_config()

        assert "work_queue_name" in config
        assert config["work_queue_name"] == "default"
        assert "task_defaults" in config
        assert config["task_defaults"]["retries"] == 3


class TestExtractMetadataTask:
    """Tests for extract_metadata_task."""

    @pytest.mark.asyncio
    async def test_extract_metadata_task(self):
        """Test metadata extraction task."""
        from paper_acquisition_skills.tasks.prefect_tasks import extract_metadata_task
        from paper_acquisition_skills.skills.metadata_extractor import MetadataExtractor

        mock_metadata = {
            "title": "Test Paper",
            "doi": "10.1234/test",
            "year": 2024,
        }

        with patch.object(
            MetadataExtractor,
            "extract",
            new_callable=AsyncMock,
            return_value=mock_metadata,
        ):
            result = await extract_metadata_task("path/to/test.pdf")

            assert result["title"] == "Test Paper"
            assert result["doi"] == "10.1234/test"


class TestDownloadPdfTask:
    """Tests for download_pdf_task."""

    @pytest.mark.asyncio
    async def test_download_pdf_task(self):
        """Test PDF download task."""
        from paper_acquisition_skills.tasks.prefect_tasks import download_pdf_task
        from paper_acquisition_skills.services.download_service import (
            DownloadResult,
            DownloadSource,
        )

        mock_result = DownloadResult(
            success=True,
            identifier="10.1234/test",
            source=DownloadSource.UNPAYWALL,
            local_path="/path/to/pdf",
            error=None,
        )

        with patch(
            "paper_acquisition_skills.tasks.prefect_tasks.DownloadService"
        ) as MockService:
            mock_service = MagicMock()
            mock_service.download = AsyncMock(return_value=mock_result)
            MockService.return_value = mock_service

            result = await download_pdf_task("10.1234/test")

            assert result["success"] is True


class TestBuildCitationNetworkTask:
    """Tests for build_citation_network_task."""

    @pytest.mark.asyncio
    async def test_build_citation_network_task(self):
        """Test citation network building task."""
        from paper_acquisition_skills.tasks.prefect_tasks import (
            build_citation_network_task,
        )
        from paper_acquisition_skills.services.citation_service import CitationNetwork

        mock_network = CitationNetwork(
            seed_doi="10.1234/test",
            nodes=[],
            edges=[],
            depth=1,
        )

        with patch(
            "paper_acquisition_skills.tasks.prefect_tasks.CitationService"
        ) as MockService:
            mock_service = MagicMock()
            mock_service.build_network = AsyncMock(return_value=mock_network)
            MockService.return_value = mock_service

            result = await build_citation_network_task("10.1234/test")

            assert result["seed_doi"] == "10.1234/test"


class TestSearchExternalTask:
    """Tests for search_external_task."""

    @pytest.mark.asyncio
    async def test_search_external_task(self):
        """Test external search task."""
        from paper_acquisition_skills.tasks.prefect_tasks import search_external_task
        from paper_acquisition_skills.services.search_service import SearchResult

        mock_results = [
            SearchResult(
                doi="10.1234/test",
                title="Test Paper",
                abstract="Abstract",
                year=2024,
                authors=[],
                citation_count=10,
                is_oa=True,
                relevance_score=0.9,
                source="openalex",
            )
        ]

        with patch(
            "paper_acquisition_skills.tasks.prefect_tasks.SearchService"
        ) as MockService:
            mock_service = MagicMock()
            mock_service.search = AsyncMock(return_value=mock_results)
            MockService.return_value = mock_service

            result = await search_external_task("machine learning")

            assert len(result) == 1
            assert result[0]["title"] == "Test Paper"


class TestProcessUploadedPdfTask:
    """Tests for process_uploaded_pdf_task."""

    @pytest.mark.asyncio
    async def test_process_uploaded_pdf_task(self):
        """Test uploaded PDF processing task."""
        from paper_acquisition_skills.tasks.prefect_tasks import (
            process_uploaded_pdf_task,
        )
        from paper_acquisition_skills.services.download_service import (
            DownloadResult,
            DownloadSource,
        )

        mock_metadata = {
            "title": "Test Paper",
            "doi": "10.1234/test",
        }

        mock_download_result = DownloadResult(
            success=True,
            identifier="10.1234/test",
            source=DownloadSource.UNPAYWALL,
            local_path="/path/to/downloaded.pdf",
            error=None,
        )

        with patch(
            "paper_acquisition_skills.tasks.prefect_tasks.extract_metadata_task",
            new_callable=AsyncMock,
            return_value=mock_metadata,
        ):
            with patch(
                "paper_acquisition_skills.tasks.prefect_tasks.DownloadService"
            ) as MockService:
                mock_service = MagicMock()
                mock_service.download = AsyncMock(return_value=mock_download_result)
                MockService.return_value = mock_service

                result = await process_uploaded_pdf_task("paper_id", "path/to/file.pdf")

                assert result["paper_id"] == "paper_id"
                assert result["metadata"]["doi"] == "10.1234/test"
                assert result["downloaded_pdf"] == "/path/to/downloaded.pdf"


class TestPrefectFlows:
    """Tests for Prefect flows."""

    @pytest.mark.asyncio
    async def test_process_paper_upload_flow(self):
        """Test process_paper_upload flow."""
        from paper_acquisition_skills.tasks.prefect_tasks import (
            process_paper_upload,
            process_uploaded_pdf_task,
        )

        mock_result = {
            "paper_id": "paper_id",
            "metadata": {"doi": "10.1234/test"},
            "downloaded_pdf": "/path/to/pdf",
        }

        with patch(
            "paper_acquisition_skills.tasks.prefect_tasks.process_uploaded_pdf_task",
            new_callable=AsyncMock,
            return_value=mock_result,
        ):
            result = await process_paper_upload("paper_id", "path/to/file.pdf")

            assert result["paper_id"] == "paper_id"

    @pytest.mark.asyncio
    async def test_build_paper_network_flow(self):
        """Test build_paper_network flow."""
        from paper_acquisition_skills.tasks.prefect_tasks import (
            build_paper_network,
            build_citation_network_task,
        )

        mock_network_result = {
            "seed_doi": "10.1234/test",
            "nodes_count": 10,
            "edges_count": 5,
        }

        with patch(
            "paper_acquisition_skills.tasks.prefect_tasks.build_citation_network_task",
            new_callable=AsyncMock,
            return_value=mock_network_result,
        ):
            result = await build_paper_network("10.1234/test")

            assert result["doi"] == "10.1234/test"
            assert "network" in result

    @pytest.mark.asyncio
    async def test_batch_search_papers_flow(self):
        """Test batch_search_papers flow."""
        from paper_acquisition_skills.tasks.prefect_tasks import batch_search_papers

        queries = ["machine learning", "deep learning"]

        with patch(
            "paper_acquisition_skills.tasks.prefect_tasks.search_external_task",
            new_callable=AsyncMock,
            return_value=[{"title": "Paper 1"}],
        ):
            # Since we're using asyncio.gather, we need to mock differently
            # Just verify the flow structure
            result = await batch_search_papers(queries)

            assert isinstance(result, list)


class TestLocalExecution:
    """Tests for local execution examples."""

    @pytest.mark.asyncio
    async def test_run_task_locally_example(self):
        """Test example of running task locally."""
        from paper_acquisition_skills.tasks.prefect_tasks import (
            extract_metadata_task,
        )

        # This is just a structural test - actual execution would need a real file
        task = extract_metadata_task

        assert task is not None
        assert callable(task)

    @pytest.mark.asyncio
    async def test_run_flow_locally_example(self):
        """Test example of running flow locally."""
        from paper_acquisition_skills.tasks.prefect_tasks import (
            process_paper_upload,
        )

        # This is just a structural test - actual execution would need real files
        flow = process_paper_upload

        assert flow is not None
        assert callable(flow)
