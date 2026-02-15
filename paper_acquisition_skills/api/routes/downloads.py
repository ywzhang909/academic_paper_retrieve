"""Paper Acquisition Skills - Downloads API Routes."""

from __future__ import annotations

from fastapi import APIRouter
from pydantic import BaseModel

from paper_acquisition_skills.services.download_service import DownloadService

router = APIRouter(prefix="/download", tags=["Downloads"])


# ============================================================
# Download Request Model
# ============================================================


class DownloadRequest(BaseModel):
    """Download request."""

    identifier: str  # DOI or arXiv ID
    source: str = "auto"  # auto, unpaywall, arxiv


# ============================================================
# Download Routes
# ============================================================


@router.post("")
async def download_pdf(
    request: DownloadRequest,
) -> dict:
    """Download PDF from available sources."""
    service = DownloadService()
    result = await service.download(
        identifier=request.identifier,
        source=request.source,
    )
    return {
        "success": result.success,
        "identifier": result.identifier,
        "source": result.source.value if result.source else None,
        "local_path": result.local_path,
        "error": result.error,
    }


@router.post("/batch")
async def batch_download(
    identifiers: list[str],
) -> list[dict]:
    """Batch download multiple PDFs."""
    service = DownloadService()
    results = await service.batch_download(identifiers)
    return [
        {
            "success": r.success,
            "identifier": r.identifier,
            "source": r.source.value if r.source else None,
            "local_path": r.local_path,
            "error": r.error,
        }
        for r in results
    ]
