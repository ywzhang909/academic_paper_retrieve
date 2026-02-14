"""Paper Acquisition Skills - Download Service.

This service provides PDF download functionality using multiple data sources.
"""

from __future__ import annotations

import hashlib
from dataclasses import dataclass
from enum import Enum
from pathlib import Path

import httpx

from paper_acquisition_skills.core.config import get_settings
from paper_acquisition_skills.datasources import (
    DataSourceRegistry,
    DataSourceResult,
)

settings = get_settings()


class DownloadSource(str, Enum):
    """Download source type."""

    UNPAYWALL = "unpaywall"
    ARXIV = "arxiv"
    SEMANTIC_SCHOLAR = "semantic_scholar"
    DIRECT = "direct"


@dataclass
class DownloadResult:
    """Result of a download operation."""

    success: bool
    identifier: str
    source: DownloadSource | None
    local_path: str | None
    error: str | None


class DownloadService:
    """PDF download service.

    This service provides multi-source PDF download with fallback support.
    """

    def __init__(self) -> None:
        """Initialize the download service."""
        self._unpaywall = DataSourceRegistry.get("unpaywall")
        self._arxiv = DataSourceRegistry.get("arxiv")
        self._semantic_scholar = DataSourceRegistry.get("semantic_scholar")
        self._download_dir = Path(settings.upload_dir) / "pdfs"
        self._download_dir.mkdir(parents=True, exist_ok=True)

    async def get_oa_pdf_url(self, doi: str) -> tuple[str | None, DownloadSource | None]:
        """Get open access PDF URL from various sources.

        Args:
            doi: Paper DOI

        Returns:
            Tuple of (PDF URL, source) or (None, None)
        """
        # Try Unpaywall first
        result = await self._unpaywall.get_oa_status(doi)
        if result.success and result.data:
            data = result.data
            if data.get("is_oa") and data.get("best_oa_location"):
                location = data["best_oa_location"]
                if pdf_url := location.get("url_for_pdf"):
                    return pdf_url, DownloadSource.UNPAYWALL

        # Try Semantic Scholar
        result = await self._semantic_scholar.get_oa_status(doi)
        if result.success and result.data:
            data = result.data
            if data.get("is_oa") and data.get("oa_pdf_url"):
                return data["oa_pdf_url"], DownloadSource.SEMANTIC_SCHOLAR

        return None, None

    async def download_from_arxiv(self, arxiv_id: str) -> DownloadResult:
        """Download PDF from arXiv.

        Args:
            arxiv_id: arXiv ID

        Returns:
            DownloadResult
        """
        try:
            # Get PDF URL
            result = await self._arxiv.get_pdf_url(arxiv_id)
            if not result.success or not result.data:
                return DownloadResult(
                    success=False,
                    identifier=arxiv_id,
                    source=DownloadSource.ARXIV,
                    local_path=None,
                    error="Failed to get PDF URL",
                )

            pdf_url = result.data

            # Download the PDF
            async with httpx.AsyncClient() as client:
                response = await client.get(pdf_url)
                response.raise_for_status()

                # Save to file
                file_hash = hashlib.sha256(response.content).hexdigest()
                file_path = self._download_dir / f"{file_hash}.pdf"

                if not file_path.exists():
                    file_path.write_bytes(response.content)

                return DownloadResult(
                    success=True,
                    identifier=arxiv_id,
                    source=DownloadSource.ARXIV,
                    local_path=str(file_path),
                    error=None,
                )

        except Exception as e:
            return DownloadResult(
                success=False,
                identifier=arxiv_id,
                source=DownloadSource.ARXIV,
                local_path=None,
                error=str(e),
            )

    async def download(
        self,
        identifier: str,
        source: str = "auto",
    ) -> DownloadResult:
        """Download PDF from available sources.

        Args:
            identifier: DOI or arXiv ID
            source: Preferred source ("auto", "unpaywall", "arxiv", "semantic")

        Returns:
            DownloadResult
        """
        # Check if it's an arXiv ID
        if identifier.startswith("arXiv:") or identifier.replace(".", "").isdigit():
            return await self.download_from_arxiv(identifier)

        # Try to get OA PDF URL
        pdf_url, detected_source = await self.get_oa_pdf_url(identifier)

        if pdf_url:
            try:
                async with httpx.AsyncClient() as client:
                    response = await client.get(pdf_url)
                    response.raise_for_status()

                    # Save to file
                    file_hash = hashlib.sha256(response.content).hexdigest()
                    file_path = self._download_dir / f"{file_hash}.pdf"

                    if not file_path.exists():
                        file_path.write_bytes(response.content)

                    return DownloadResult(
                        success=True,
                        identifier=identifier,
                        source=detected_source,
                        local_path=str(file_path),
                        error=None,
                    )

            except Exception as e:
                return DownloadResult(
                    success=False,
                    identifier=identifier,
                    source=detected_source,
                    local_path=None,
                    error=str(e),
                )

        return DownloadResult(
            success=False,
            identifier=identifier,
            source=None,
            local_path=None,
            error="No open access PDF available",
        )

    async def batch_download(
        self,
        identifiers: list[str],
    ) -> list[DownloadResult]:
        """Download multiple PDFs.

        Args:
            identifiers: List of DOIs or arXiv IDs

        Returns:
            List of DownloadResults
        """
        import asyncio

        tasks = [self.download(id) for id in identifiers]
        results = await asyncio.gather(*tasks, return_exceptions=True)

        # Handle exceptions
        processed_results = []
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                processed_results.append(
                    DownloadResult(
                        success=False,
                        identifier=identifiers[i],
                        source=None,
                        local_path=None,
                        error=str(result),
                    )
                )
            else:
                processed_results.append(result)

        return processed_results
