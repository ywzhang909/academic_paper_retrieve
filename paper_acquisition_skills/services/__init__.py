"""Paper Acquisition Skills - Services Module Init."""

from paper_acquisition_skills.services.citation_service import (
    CitationNetwork,
    CitationNode,
    CitationService,
)
from paper_acquisition_skills.services.download_service import (
    DownloadResult,
    DownloadService,
    DownloadSource,
)
from paper_acquisition_skills.services.search_service import (
    SearchResult,
    SearchService,
)

__all__ = [
    # Citation service
    "CitationService",
    "CitationNetwork",
    "CitationNode",
    # Download service
    "DownloadService",
    "DownloadResult",
    "DownloadSource",
    # Search service
    "SearchService",
    "SearchResult",
]
