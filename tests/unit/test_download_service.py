"""Tests for DownloadService."""

from __future__ import annotations

import pytest
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

from paper_acquisition_skills.services.download_service import (
    DownloadResult,
    DownloadService,
    DownloadSource,
)


class TestDownloadServiceInitialization:
    """Tests for DownloadService initialization."""

    def test_create_download_service(self):
        """Test creating a DownloadService instance."""
        service = DownloadService()

        assert service is not None
        assert service._unpaywall is not None
        assert service._arxiv is not None
        assert service._semantic_scholar is not None
        assert service._download_dir is not None


class TestDownloadServiceGetOAPdfUrl:
    """Tests for get_oa_pdf_url method."""

    @pytest.mark.asyncio
    async def test_get_oa_pdf_url_from_unpaywall(self):
        """Test getting OA PDF URL from Unpaywall."""
        service = DownloadService()

        mock_oa_status = {
            "is_oa": True,
            "best_oa_location": {
                "url_for_pdf": "https://example.com/pdf",
            },
        }

        with patch.object(
            service._unpaywall,
            "get_oa_status",
            new_callable=AsyncMock,
            return_value=MagicMock(success=True, data=mock_oa_status),
        ):
            url, source = await service.get_oa_pdf_url("10.1234/test")

            assert url == "https://example.com/pdf"
            assert source == DownloadSource.UNPAYWALL

    @pytest.mark.asyncio
    async def test_get_oa_pdf_url_from_semantic_scholar(self):
        """Test getting OA PDF URL from Semantic Scholar when Unpaywall fails."""
        service = DownloadService()

        mock_oa_status_ss = {
            "is_oa": True,
            "oa_pdf_url": "https://ss.com/pdf",
        }

        # Unpaywall fails
        with patch.object(
            service._unpaywall,
            "get_oa_status",
            new_callable=AsyncMock,
            return_value=MagicMock(success=False, data=None),
        ):
            # Semantic Scholar succeeds
            with patch.object(
                service._semantic_scholar,
                "get_oa_status",
                new_callable=AsyncMock,
                return_value=MagicMock(success=True, data=mock_oa_status_ss),
            ):
                url, source = await service.get_oa_pdf_url("10.1234/test")

                assert url == "https://ss.com/pdf"
                assert source == DownloadSource.SEMANTIC_SCHOLAR

    @pytest.mark.asyncio
    async def test_get_oa_pdf_url_not_found(self):
        """Test when no OA PDF is available."""
        service = DownloadService()

        with patch.object(
            service._unpaywall,
            "get_oa_status",
            new_callable=AsyncMock,
            return_value=MagicMock(success=True, data={"is_oa": False}),
        ):
            with patch.object(
                service._semantic_scholar,
                "get_oa_status",
                new_callable=AsyncMock,
                return_value=MagicMock(success=True, data={"is_oa": False}),
            ):
                url, source = await service.get_oa_pdf_url("10.1234/test")

                assert url is None
                assert source is None


class TestDownloadServiceDownload:
    """Tests for download method."""

    @pytest.mark.asyncio
    async def test_download_from_url(self):
        """Test downloading PDF from URL."""
        service = DownloadService()

        mock_oa_status = {
            "is_oa": True,
            "best_oa_location": {
                "url_for_pdf": "https://example.com/test.pdf",
            },
        }

        with patch.object(
            service._unpaywall,
            "get_oa_status",
            new_callable=AsyncMock,
            return_value=MagicMock(success=True, data=mock_oa_status),
        ):
            with patch("httpx.AsyncClient.get") as mock_get:
                mock_response = MagicMock()
                mock_response.status_code = 200
                mock_response.content = b"PDF content"
                mock_get.return_value = mock_response

                result = await service.download("10.1234/test")

                assert result.success is True

    @pytest.mark.asyncio
    async def test_download_not_found(self):
        """Test when no PDF is available."""
        service = DownloadService()

        with patch.object(
            service._unpaywall,
            "get_oa_status",
            new_callable=AsyncMock,
            return_value=MagicMock(success=True, data={"is_oa": False}),
        ):
            with patch.object(
                service._semantic_scholar,
                "get_oa_status",
                new_callable=AsyncMock,
                return_value=MagicMock(success=True, data={"is_oa": False}),
            ):
                result = await service.download("10.1234/test")

                assert result.success is False
                assert "No open access" in result.error


class TestDownloadServiceDownloadFromArxiv:
    """Tests for download_from_arxiv method."""

    @pytest.mark.asyncio
    async def test_download_from_arxiv(self):
        """Test downloading from arXiv."""
        service = DownloadService()

        with patch.object(
            service._arxiv,
            "get_pdf_url",
            new_callable=AsyncMock,
            return_value=MagicMock(success=True, data="https://arxiv.org/pdf/2301.00001.pdf"),
        ):
            with patch("httpx.AsyncClient.get") as mock_get:
                mock_response = MagicMock()
                mock_response.status_code = 200
                mock_response.content = b"PDF content"
                mock_get.return_value = mock_response

                result = await service.download_from_arxiv("2301.00001")

                assert result.success is True
                assert result.source == DownloadSource.ARXIV


class TestDownloadServiceBatchDownload:
    """Tests for batch_download method."""

    @pytest.mark.asyncio
    async def test_batch_download(self):
        """Test batch downloading."""
        service = DownloadService()

        identifiers = ["10.1234/test1", "10.1234/test2"]

        with patch.object(service, "download", new_callable=AsyncMock) as mock_download:
            mock_download.return_value = DownloadResult(
                success=True,
                identifier="test",
                source=DownloadSource.UNPAYWALL,
                local_path="/path/to/pdf",
                error=None,
            )

            results = await service.batch_download(identifiers)

            assert len(results) == 2


class TestDownloadResult:
    """Tests for DownloadResult class."""

    def test_create_successful_result(self):
        """Test creating a successful result."""
        result = DownloadResult(
            success=True,
            identifier="10.1234/test",
            source=DownloadSource.UNPAYWALL,
            local_path="/path/to/pdf",
            error=None,
        )

        assert result.success is True
        assert result.identifier == "10.1234/test"
        assert result.source == DownloadSource.UNPAYWALL

    def test_create_error_result(self):
        """Test creating an error result."""
        result = DownloadResult(
            success=False,
            identifier="10.1234/test",
            source=None,
            local_path=None,
            error="Not found",
        )

        assert result.success is False
        assert result.error == "Not found"


class TestDownloadSource:
    """Tests for DownloadSource enum."""

    def test_source_values(self):
        """Test DownloadSource enum values."""
        assert DownloadSource.UNPAYWALL == "unpaywall"
        assert DownloadSource.ARXIV == "arxiv"
        assert DownloadSource.SEMANTIC_SCHOLAR == "semantic_scholar"
        assert DownloadSource.DIRECT == "direct"
