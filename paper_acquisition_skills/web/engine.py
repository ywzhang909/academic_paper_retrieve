"""Search engine that aggregates results from all platforms."""

from typing import Any

from paper_acquisition_skills.web.models import Paper
from paper_acquisition_skills.web.platforms.arxiv import ArxivSearcher
from paper_acquisition_skills.web.platforms.biorxiv import BioRxivSearcher
from paper_acquisition_skills.web.platforms.crossref import CrossRefSearcher
from paper_acquisition_skills.web.platforms.iacr import IACRSearcher
from paper_acquisition_skills.web.platforms.medrxiv import MedRxivSearcher
from paper_acquisition_skills.web.platforms.pubmed import PubMedSearcher
from paper_acquisition_skills.web.platforms.semantic import SemanticSearcher


class SearchEngine:
    """Aggregated search engine for academic papers."""

    def __init__(self) -> None:
        self.platforms = {
            "arxiv": ArxivSearcher(),
            "pubmed": PubMedSearcher(),
            "biorxiv": BioRxivSearcher(),
            "medrxiv": MedRxivSearcher(),
            "semantic": SemanticSearcher(),
            "crossref": CrossRefSearcher(),
            "iacr": IACRSearcher(),
        }

    def get_available_platforms(self) -> dict[str, dict[str, str]]:
        """Get list of available search platforms."""
        return {
            key: {"name": platform.name, "icon": platform.icon}
            for key, platform in self.platforms.items()
        }

    def search(
        self,
        query: str,
        platforms: list[str] | None = None,
        max_results: int = 10,
        **kwargs: Any,
    ) -> dict[str, list[Paper]]:
        """Search across multiple platforms.

        Args:
            query: Search query string
            platforms: List of platform keys to search (None = all)
            max_results: Maximum results per platform
            **kwargs: Additional platform-specific parameters

        Returns:
            Dictionary mapping platform key to list of papers
        """
        if platforms is None:
            platforms = list(self.platforms.keys())

        results = {}
        for platform_key in platforms:
            if platform_key not in self.platforms:
                continue
            try:
                platform = self.platforms[platform_key]
                papers = platform.search(query, max_results=max_results, **kwargs)
                results[platform_key] = papers
            except Exception as e:
                print(f"Error searching {platform_key}: {e}")
                results[platform_key] = []

        return results

    def search_all(
        self, query: str, max_results: int = 10, **kwargs: Any
    ) -> list[Paper]:
        """Search across all platforms and return combined results."""
        all_results = []
        for platform in self.platforms.values():
            try:
                papers = platform.search(query, max_results=max_results, **kwargs)
                all_results.extend(papers)
            except Exception:
                continue
        return all_results

    def get_platform(self, platform_key: str):
        """Get a specific platform by key."""
        return self.platforms.get(platform_key)
