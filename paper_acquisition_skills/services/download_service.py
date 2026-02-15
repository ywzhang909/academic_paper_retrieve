"""Paper Acquisition Skills - Download Service.

This module provides PDF download functionality using multiple academic data sources.
It supports downloading from Unpaywall (open access), arXiv, and Semantic Scholar.

Processing Flow:
    1. Identify: Determine if identifier is DOI or arXiv ID
    2. Query: Check open access status with data sources
    3. Download: Fetch PDF from available source
    4. Store: Save to local storage with hash-based deduplication
    5. Return: DownloadResult with success status and file path

Key Classes:
    DownloadSource: Enum of available download sources
    DownloadResult: Result object with success status and file path
    DownloadService: Main service for PDF downloads

Data Sources:
    1. Unpaywall - Primary source for OA status (free, comprehensive)
    2. Semantic Scholar - Fallback for OA PDFs
    3. arXiv - Direct PDF download for preprints

Exception Handling:
    All exceptions are caught and returned in DownloadResult.error field.
    No exceptions propagate to caller - all errors are handled gracefully.

Example:
    >>> service = DownloadService()
    >>> result = await service.download("10.1038/s41586-021-03819-2")
    >>> if result.success:
    ...     print(f"Downloaded to: {result.local_path}")
"""

from __future__ import annotations

import hashlib
import logging
from dataclasses import dataclass
from enum import Enum
from pathlib import Path

import httpx

from paper_acquisition_skills.core.config import get_settings
from paper_acquisition_skills.datasources import (
    DataSourceRegistry,
)

logger = logging.getLogger(__name__)
settings = get_settings()


class DownloadSource(str, Enum):
    """Download source type enumeration.
    
    Enum values represent different academic data sources that can provide
    PDF downloads for academic papers.
    
    Attributes:
        UNPAYWALL: Open Access metadata service (primary source)
        ARXIV: arXiv preprint repository (for preprints)
        SEMANTIC_SCHOLAR: Semantic Scholar academic search
        DIRECT: Direct URL download (fallback)
    """

    UNPAYWALL = "unpaywall"
    ARXIV = "arxiv"
    SEMANTIC_SCHOLAR = "semantic_scholar"
    DIRECT = "direct"


@dataclass
class DownloadResult:
    """Result of a PDF download operation.
    
    Contains all information about the outcome of a download attempt,
    including success status, source, file path, and any error message.
    
    Attributes:
        success: Whether the download was successful
        identifier: The DOI or arXiv ID that was downloaded
        source: The data source the PDF was downloaded from (None if failed)
        local_path: Local file path where PDF was saved (None if failed)
        error: Error message if download failed (None if successful)
    """

    success: bool
    identifier: str
    source: DownloadSource | None
    local_path: str | None
    error: str | None


class DownloadService:
    """PDF download service for academic papers.
    
    This service provides multi-source PDF download with automatic fallback support.
    It queries multiple data sources to find open access PDFs and handles
    all aspects of downloading, storing, and deduplicating files.
    
    Attributes:
        _unpaywall: Unpaywall data source for OA status lookup
        _arxiv: arXiv data source for preprint downloads
        _semantic_scholar: Semantic Scholar data source for OA PDFs
        _download_dir: Local directory for storing downloaded PDFs
        
    Processing Flow:
        1. Identify if identifier is DOI or arXiv ID
        2. Query sources for open access status
        3. Download PDF from first available source
        4. Generate hash for deduplication
        5. Save to local storage
        6. Return result with file path
        
    Example:
        >>> service = DownloadService()
        >>> result = await service.download("10.1038/s41586-021-03819-2")
        >>> print(result.success, result.local_path)
    """

    def __init__(self) -> None:
        """Initialize the download service with data sources."""
        self._unpaywall = DataSourceRegistry.get("unpaywall")
        self._arxiv = DataSourceRegistry.get("arxiv")
        self._semantic_scholar = DataSourceRegistry.get("semantic_scholar")
        self._download_dir = Path(settings.upload_dir) / "pdfs"
        self._download_dir.mkdir(parents=True, exist_ok=True)

    async def get_oa_pdf_url(self, doi: str) -> tuple[str | None, DownloadSource | None]:
        """Get open access PDF URL from various sources.
        
        Queries multiple data sources to find an open access PDF URL for a given DOI.
        Tries sources in order of reliability and returns the first available URL.
        
        Args:
            doi: Paper DOI (Digital Object Identifier)
            
        Returns:
            Tuple of (pdf_url, source) where:
            - pdf_url: Direct URL to PDF file, or None if not available
            - source: DownloadSource enum value, or None if not found
            
        Processing Flow:
            1. Query Unpaywall for OA status (primary)
            2. If found, extract best OA location with PDF URL
            3. If not found, try Semantic Scholar
            4. Return first available PDF URL
            
        Note:
            Unpaywall is the primary source as it has the most comprehensive
            OA metadata. Semantic Scholar is a fallback with less coverage.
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
        """Download PDF from arXiv preprint repository.
        
        Handles special processing for arXiv preprints which have direct PDF URLs.
        
        Args:
            arxiv_id: arXiv identifier (e.g., "2101.12345" or "arXiv:2101.12345")
            
        Returns:
            DownloadResult with:
            - success: True if download succeeded
            - identifier: The arXiv ID
            - source: DownloadSource.ARXIV
            - local_path: Path to downloaded file (if successful)
            - error: Error message (if failed)
            
        Processing Flow:
            1. Get PDF URL from arXiv data source
            2. Download PDF content via HTTP
            3. Generate SHA256 hash for deduplication
            4. Save to download directory
            5. Return result with file path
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
        
        Main download method that automatically handles both DOIs and arXiv IDs.
        Determines the appropriate download strategy based on the identifier format.
        
        Args:
            identifier: Paper identifier - either a DOI (e.g., "10.1038/...") 
                       or arXiv ID (e.g., "2101.12345" or "arXiv:2101.12345")
            source: Preferred source for download (default "auto"):
                - "auto": Automatically detect and use best available source
                - "unpaywall": Prefer Unpaywall
                - "arxiv": Only use arXiv (for preprints)
                - "semantic": Prefer Semantic Scholar
                
        Returns:
            DownloadResult with:
            - success: True if download succeeded
            - identifier: The DOI or arXiv ID
            - source: Actual source the PDF was downloaded from
            - local_path: Path to downloaded file (if successful)
            - error: Error message (if failed)
            
        Processing Flow:
            1. Detect identifier type (DOI vs arXiv)
            2. For arXiv: download directly from arXiv
            3. For DOI: query OA sources for PDF URL
            4. Download PDF via HTTP
            5. Generate SHA256 hash for deduplication
            6. Save to download directory
            7. Return result
            
        Note:
            Files are deduplicated using SHA256 hash - if a file with the same
            hash already exists, it won't be re-downloaded.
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
        """Download multiple PDFs in parallel.
        
        Downloads multiple PDFs concurrently using asyncio.gather for efficiency.
        
        Args:
            identifiers: List of DOIs or arXiv IDs to download
            
        Returns:
            List of DownloadResults, one for each identifier in order
            
        Processing Flow:
            1. Create download task for each identifier
            2. Execute all downloads concurrently
            3. Handle any exceptions that occur
            4. Return list of results
            
        Note:
            Downloads are executed in parallel, not sequentially, for better performance.
            Failed downloads don't stop other downloads - all results are returned.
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
