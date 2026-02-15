"""Base class for paper search platforms."""

from abc import ABC, abstractmethod
from typing import Any

from paper_acquisition_skills.web.models import Paper


class SearchPlatform(ABC):
    """Abstract base class for paper search platforms."""

    name: str = ""
    icon: str = ""

    @abstractmethod
    def search(self, query: str, max_results: int = 10, **kwargs: Any) -> list[Paper]:
        """Search for papers.

        Args:
            query: Search query string
            max_results: Maximum number of results
            **kwargs: Additional platform-specific parameters

        Returns:
            List of Paper objects
        """
        raise NotImplementedError

    @abstractmethod
    def download_pdf(self, paper_id: str, save_path: str = "./downloads") -> str:
        """Download PDF of a paper.

        Args:
            paper_id: Paper identifier
            save_path: Directory to save PDF

        Returns:
            Path to downloaded file or error message
        """
        raise NotImplementedError

    def read_paper(self, paper_id: str, save_path: str = "./downloads") -> str:
        """Read and extract text from paper PDF.

        Args:
            paper_id: Paper identifier
            save_path: Directory where PDF is/will be saved

        Returns:
            Extracted text or error message
        """
        raise NotImplementedError
