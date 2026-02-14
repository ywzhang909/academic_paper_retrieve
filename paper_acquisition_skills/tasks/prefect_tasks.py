"""Paper Acquisition Skills - Background Tasks with Prefect.

This module provides background task support using Prefect.
Prefect is already configured in pyproject.toml.
"""

from __future__ import annotations

from typing import Any

from prefect import flow, task

from paper_acquisition_skills.core.config import get_settings
from paper_acquisition_skills.services.citation_service import CitationService
from paper_acquisition_skills.services.download_service import DownloadService
from paper_acquisition_skills.services.search_service import SearchService
from paper_acquisition_skills.skills.metadata_extractor import MetadataExtractor

settings = get_settings()


# ============================================================
# Tasks - Individual units of work
# ============================================================


@task(name="extract_metadata", retries=3)
async def extract_metadata_task(file_path: str) -> dict[str, Any]:
    """Extract metadata from a PDF file.

    Args:
        file_path: Path to PDF file

    Returns:
        Extracted metadata
    """
    extractor = MetadataExtractor()
    metadata = await extractor.extract(file_path)
    return metadata


@task(name="download_pdf", retries=3)
async def download_pdf_task(identifier: str) -> dict[str, Any]:
    """Download PDF from available sources.

    Args:
        identifier: DOI or arXiv ID

    Returns:
        Download result
    """
    service = DownloadService()
    result = await service.download(identifier)

    return {
        "success": result.success,
        "identifier": result.identifier,
        "source": result.source.value if result.source else None,
        "local_path": result.local_path,
        "error": result.error,
    }


@task(name="build_citation_network", retries=2)
async def build_citation_network_task(
    doi: str,
    direction: str = "both",
    depth: int = 1,
) -> dict[str, Any]:
    """Build citation network for a paper.

    Args:
        doi: Paper DOI
        direction: forward, backward, or both
        depth: Network depth

    Returns:
        Citation network data
    """
    service = CitationService()
    network = await service.build_network(doi, direction, depth)

    return {
        "seed_doi": network.seed_doi,
        "nodes_count": len(network.nodes),
        "edges_count": len(network.edges),
    }


@task(name="search_external", retries=2)
async def search_external_task(
    query: str,
    filters: dict[str, Any] | None = None,
    limit: int = 20,
) -> list[dict[str, Any]]:
    """Search papers from external sources.

    Args:
        query: Search query
        filters: Optional filters
        limit: Maximum results

    Returns:
        List of search results
    """
    service = SearchService()
    results = await service.search(query, filters, limit)

    return [
        {
            "doi": r.doi,
            "title": r.title,
            "year": r.year,
            "citation_count": r.citation_count,
            "is_oa": r.is_oa,
        }
        for r in results
    ]


@task(name="process_uploaded_pdf", retries=2)
async def process_uploaded_pdf_task(
    paper_id: str,
    file_path: str,
) -> dict[str, Any]:
    """Process an uploaded PDF: extract metadata and optionally download.

    Args:
        paper_id: Paper ID in database
        file_path: Path to uploaded PDF

    Returns:
        Processing result
    """
    # Extract metadata
    metadata = await extract_metadata_task(file_path)

    # Check if we can find a PDF to download
    doi = metadata.get("doi")
    pdf_url = None

    if doi:
        download_service = DownloadService()
        result = await download_service.download(doi)
        if result.success and result.local_path:
            pdf_url = result.local_path

    return {
        "paper_id": paper_id,
        "metadata": metadata,
        "downloaded_pdf": pdf_url,
    }


# ============================================================
# Flows - Compositions of tasks
# ============================================================


@flow(name="process_paper_upload", log_prints=True)
async def process_paper_upload(paper_id: str, file_path: str) -> dict[str, Any]:
    """Process a newly uploaded paper.

    This flow:
    1. Extracts metadata from the PDF
    2. Attempts to download an OA PDF if DOI found
    3. Returns processing results

    Args:
        paper_id: Paper ID
        file_path: Path to uploaded PDF

    Returns:
        Processing result
    """
    result = await process_uploaded_pdf_task(paper_id, file_path)
    return result


@flow(name="build_paper_network", log_prints=True)
async def build_paper_network(doi: str) -> dict[str, Any]:
    """Build a comprehensive paper network.

    This flow:
    1. Gets paper metadata
    2. Builds citation network
    3. Returns comprehensive results

    Args:
        doi: Paper DOI

    Returns:
        Network data
    """
    # Build citation network
    network_result = await build_citation_network_task(doi, direction="both", depth=1)

    return {
        "doi": doi,
        "network": network_result,
    }


@flow(name="batch_search_papers", log_prints=True)
async def batch_search_papers(
    queries: list[str],
    filters: dict[str, Any] | None = None,
) -> list[dict[str, Any]]:
    """Search multiple queries in parallel.

    Args:
        queries: List of search queries
        filters: Optional filters

    Returns:
        Combined search results
    """
    import asyncio

    # Run searches in parallel
    tasks = [
        search_external_task(query, filters)
        for query in queries
    ]

    results = await asyncio.gather(*tasks)

    # Flatten results
    combined = []
    for result in results:
        combined.extend(result)

    return combined


# ============================================================
# Prefect Configuration
# ============================================================

def get_prefect_config() -> dict[str, Any]:
    """Get Prefect configuration."""
    return {
        "work_queue_name": "default",
        "flow_run_name": "{flow_name}-{user_name}-{timestamp}",
        "task_defaults": {
            "retries": 3,
            "retry_delay_seconds": 60,
        },
    }


# ============================================================
# Example: Running tasks directly (without Prefect server)
# ============================================================

async def run_task_locally():
    """Example: Run a task locally without Prefect server."""
    result = await extract_metadata_task("path/to/paper.pdf")
    print(result)


async def run_flow_locally():
    """Example: Run a flow locally without Prefect server."""
    result = await process_paper_upload(
        paper_id="123",
        file_path="path/to/paper.pdf"
    )
    print(result)


if __name__ == "__main__":
    import asyncio

    asyncio.run(run_task_locally())
    asyncio.run(run_flow_locally())
