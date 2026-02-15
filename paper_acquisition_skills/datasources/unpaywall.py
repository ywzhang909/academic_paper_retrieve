"""Paper Acquisition Skills - Unpaywall Data Source.

Unpaywall is a database of open access status for scholarly papers.
This module provides integration with the Unpaywall API.

API Documentation: https://unpaywall.org/products/v2
Rate Limit: 100,000 requests/day (free, no API key required)
"""

from __future__ import annotations

from paper_acquisition_skills.datasources.base import (
    BaseDataSource,
    DataSourceCapability,
    DataSourceRegistry,
    DataSourceResult,
)


class UnpaywallDataSource(BaseDataSource):
    """Unpaywall data source implementation.

    Provides access to:
    - Open access status for papers
    - OA PDF locations
    - License information
    """

    name = "unpaywall"
    base_url = "https://api.unpaywall.org/v2"
    capabilities = [
        DataSourceCapability.OA_STATUS,
    ]
    rate_limit = 100000  # requests per day

    def __init__(self) -> None:
        """Initialize Unpaywall data source."""
        super().__init__()
        # Unpaywall requires an email address
        self._email = "pas@example.com"  # TODO: Make configurable

    async def get_metadata(self, identifier: str) -> DataSourceResult[dict]:
        """Get paper metadata from Unpaywall.

        Note: Unpaywall doesn't provide full metadata, use get_oa_status instead.

        Args:
            identifier: DOI

        Returns:
            DataSourceResult containing OA status
        """
        return await self.get_oa_status(identifier)

    async def get_references(self, doi: str) -> DataSourceResult[list[dict]]:
        """Get references - not supported by Unpaywall.

        Args:
            doi: Paper DOI

        Returns:
            Error result
        """
        return DataSourceResult.err("Not supported", self.name)

    async def get_citations(self, doi: str) -> DataSourceResult[list[dict]]:
        """Get citations - not supported by Unpaywall.

        Args:
            doi: Paper DOI

        Returns:
            Error result
        """
        return DataSourceResult.err("Not supported", self.name)

    async def search(
        self,
        query: str,
        filters: dict | None = None,
        limit: int = 20,
        **kwargs,
    ) -> DataSourceResult[list[dict]]:
        """Search - not supported by Unpaywall.

        Args:
            query: Search query
            filters: Optional filters
            limit: Maximum results
            **kwargs: Additional parameters

        Returns:
            Error result
        """
        return DataSourceResult.err("Search not supported", self.name)

    async def get_oa_status(self, doi: str) -> DataSourceResult[dict]:
        """Get open access status for a paper.

        Args:
            doi: Paper DOI

        Returns:
            DataSourceResult containing OA status
        """
        # Clean DOI
        doi = doi.strip()
        if doi.startswith("https://doi.org/"):
            doi = doi.replace("https://doi.org/", "")
        elif doi.startswith("http://doi.org/"):
            doi = doi.replace("http://doi.org/", "")

        try:
            response = await self._request(
                "GET",
                f"/{doi}",
                params={"email": self._email},
            )
            data = response.json()
            return DataSourceResult.ok(self._transform_oa_status(data), self.name)
        except Exception as e:
            return DataSourceResult.err(str(e), self.name)

    # ============================================================
    # Helper methods
    # ============================================================

    def _transform_oa_status(self, data: dict) -> dict:
        """Transform Unpaywall response to standard format."""
        # Get the best OA location
        best_oa_location = None
        locations = data.get("oa_locations", [])

        if locations:
            # Prefer PDF locations
            pdf_locations = [loc for loc in locations if loc.get("url_for_pdf")]
            if pdf_locations:
                best_oa_location = pdf_locations[0]
            else:
                best_oa_location = locations[0]

        return {
            "doi": data.get("doi"),
            "title": data.get("title"),
            "is_oa": data.get("is_oa", False),
            "oa_status": data.get("oa_status"),  # gold, green, bronze, closed
            "oa_locations": [
                self._transform_location(loc)
                for loc in locations
            ],
            "best_oa_location": (
                self._transform_location(best_oa_location)
                if best_oa_location
                else None
            ),
            "journal_issnl": data.get("journal_issnl"),
            "publisher": data.get("publisher"),
            "published_date": data.get("published_date"),
            "updated_date": data.get("updated_date"),
            "published_version": data.get("published_version"),
            "has_repository_copy": data.get("has_repository_copy", False),
        }

    def _transform_location(self, location: dict) -> dict:
        """Transform OA location to standard format."""
        return {
            "url": location.get("url"),
            "url_for_pdf": location.get("url_for_pdf"),
            "url_for_landing_page": location.get("url_for_landing_page"),
            "version": location.get("version"),  # publishedVersion, acceptedVersion, submittedVersion
            "host_type": location.get("host_type"),  # publisher, repository
            "is_best": location.get("is_best", False),
            "license": location.get("license"),
            "repository_name": location.get("repository_name"),
            "repository_id": location.get("repository_id"),
        }


# Register the data source
DataSourceRegistry.register("unpaywall", UnpaywallDataSource, enabled=True)
