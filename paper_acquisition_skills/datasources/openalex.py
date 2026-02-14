"""Paper Acquisition Skills - OpenAlex Data Source.

OpenAlex is a free and open catalog of scholarly papers, authors, institutions,
and other research artifacts. This module provides integration with the OpenAlex API.

API Documentation: https://docs.openalex.org/
Rate Limit: 100,000 requests/day (free, no API key required)
"""

from __future__ import annotations

from typing import Any

from paper_acquisition_skills.core.config import get_settings
from paper_acquisition_skills.datasources.base import (
    BaseDataSource,
    DataSourceCapability,
    DataSourceResult,
    DataSourceRegistry,
)

settings = get_settings()


class OpenAlexDataSource(BaseDataSource):
    """OpenAlex data source implementation.

    Provides access to:
    - Paper metadata
    - References and citations
    - Author profiles
    - Institution profiles
    - Semantic search
    """

    name = "openalex"
    base_url = "https://api.openalex.org"
    capabilities = [
        DataSourceCapability.METADATA,
        DataSourceCapability.REFERENCES,
        DataSourceCapability.CITATIONS,
        DataSourceCapability.AUTHOR_PROFILE,
        DataSourceCapability.INSTITUTION_PROFILE,
        DataSourceCapability.SEARCH,
    ]
    rate_limit = 100000  # requests per day

    def __init__(self) -> None:
        """Initialize OpenAlex data source."""
        super().__init__()
        self._api_key = settings.openalex_api_key

    def _get_headers(self) -> dict[str, str]:
        """Get request headers."""
        headers = {"Accept": "application/json"}
        if self._api_key:
            headers["Authorization"] = f"Bearer {self._api_key}"
        return headers

    async def get_metadata(self, identifier: str) -> DataSourceResult[dict]:
        """Get paper metadata from OpenAlex.

        Args:
            identifier: DOI, OpenAlex work ID, or other identifier

        Returns:
            DataSourceResult containing paper metadata
        """
        # Normalize identifier
        work_id = self._normalize_identifier(identifier)

        try:
            response = await self._request(
                "GET",
                f"/works/{work_id}",
                headers=self._get_headers(),
            )
            data = response.json()
            return DataSourceResult.ok(self._transform_work(data), self.name)
        except Exception as e:
            return DataSourceResult.err(str(e), self.name)

    async def get_references(self, doi: str) -> DataSourceResult[list[dict]]:
        """Get references (papers cited by this paper).

        Args:
            doi: Paper DOI

        Returns:
            DataSourceResult containing list of references
        """
        work_id = self._doi_to_work_id(doi)

        try:
            response = await self._request(
                "GET",
                f"/works/{work_id}/references",
                headers=self._get_headers(),
                params={"per-page": 200},
            )
            data = response.json()
            references = [self._transform_work(r) for r in data.get("results", [])]
            return DataSourceResult.ok(references, self.name)
        except Exception as e:
            return DataSourceResult.err(str(e), self.name)

    async def get_citations(self, doi: str) -> DataSourceResult[list[dict]]:
        """Get citations (papers citing this paper).

        Args:
            doi: Paper DOI

        Returns:
            DataSourceResult containing list of citations
        """
        work_id = self._doi_to_work_id(doi)

        try:
            response = await self._request(
                "GET",
                f"/works/{work_id}/cited_by",
                headers=self._get_headers(),
                params={"per-page": 200},
            )
            data = response.json()
            citations = [self._transform_work(r) for r in data.get("results", [])]
            return DataSourceResult.ok(citations, self.name)
        except Exception as e:
            return DataSourceResult.err(str(e), self.name)

    async def search(
        self,
        query: str,
        filters: dict[str, Any] | None = None,
        limit: int = 20,
        **kwargs: Any,
    ) -> DataSourceResult[list[dict]]:
        """Search for papers using OpenAlex.

        Args:
            query: Search query
            filters: Optional filters (year, venue, etc.)
            limit: Maximum results
            **kwargs: Additional parameters

        Returns:
            DataSourceResult containing list of papers
        """
        params: dict[str, Any] = {
            "search": query,
            "per-page": min(limit, 200),
        }

        # Add filters
        if filters:
            filter_parts = []
            if year := filters.get("year"):
                filter_parts.append(f"publication_year:{year}")
            if year_min := filters.get("year_min"):
                filter_parts.append(f"publication_year:>={year_min}")
            if year_max := filters.get("year_max"):
                filter_parts.append(f"publication_year:<={year_max}")
            if venue := filters.get("venue"):
                filter_parts.append(f"host_venue.display_name:{venue}")
            if doi := filters.get("doi"):
                filter_parts.append(f"doi:{doi}")

            if filter_parts:
                params["filter"] = ",".join(filter_parts)

        # Sort by relevance (default)
        sort = kwargs.get("sort", "relevance_score:desc")
        params["sort"] = sort

        try:
            response = await self._request(
                "GET",
                "/works",
                headers=self._get_headers(),
                params=params,
            )
            data = response.json()
            results = [self._transform_work(r) for r in data.get("results", [])]
            return DataSourceResult.ok(results, self.name)
        except Exception as e:
            return DataSourceResult.err(str(e), self.name)

    async def get_author_profile(self, author_id: str) -> DataSourceResult[dict]:
        """Get author profile from OpenAlex.

        Args:
            author_id: Author ID or ORCID

        Returns:
            DataSourceResult containing author profile
        """
        author_id_normalized = self._normalize_author_id(author_id)

        try:
            response = await self._request(
                "GET",
                f"/authors/{author_id_normalized}",
                headers=self._get_headers(),
            )
            data = response.json()
            return DataSourceResult.ok(self._transform_author(data), self.name)
        except Exception as e:
            return DataSourceResult.err(str(e), self.name)

    async def get_institution_profile(
        self, institution_name: str
    ) -> DataSourceResult[dict]:
        """Get institution profile from OpenAlex.

        Args:
            institution_name: Institution name

        Returns:
            DataSourceResult containing institution profile
        """
        # First, search for the institution
        try:
            response = await self._request(
                "GET",
                "/institutions",
                headers=self._get_headers(),
                params={
                    "search": institution_name,
                    "per-page": 1,
                },
            )
            data = response.json()
            results = data.get("results", [])
            if not results:
                return DataSourceResult.err(
                    f"Institution not found: {institution_name}", self.name
                )
            return DataSourceResult.ok(self._transform_institution(results[0]), self.name)
        except Exception as e:
            return DataSourceResult.err(str(e), self.name)

    async def get_venue_info(self, venue_name: str) -> DataSourceResult[dict]:
        """Get venue (journal/conference) information from OpenAlex.

        Args:
            venue_name: Venue name

        Returns:
            DataSourceResult containing venue information
        """
        try:
            response = await self._request(
                "GET",
                "/venues",
                headers=self._get_headers(),
                params={
                    "search": venue_name,
                    "per-page": 1,
                },
            )
            data = response.json()
            results = data.get("results", [])
            if not results:
                return DataSourceResult.err(f"Venue not found: {venue_name}", self.name)
            return DataSourceResult.ok(self._transform_venue(results[0]), self.name)
        except Exception as e:
            return DataSourceResult.err(str(e), self.name)

    # ============================================================
    # Helper methods
    # ============================================================

    def _normalize_identifier(self, identifier: str) -> str:
        """Normalize paper identifier to OpenAlex work ID."""
        identifier = identifier.strip()

        # Already an OpenAlex ID
        if identifier.startswith("W"):
            return identifier

        # DOI
        if identifier.startswith("10."):
            return f"https://doi.org/{identifier}"

        # arXiv
        if identifier.startswith("arXiv:"):
            return f"arXiv:{identifier[6:]}"

        return identifier

    def _doi_to_work_id(self, doi: str) -> str:
        """Convert DOI to OpenAlex work ID."""
        doi = doi.strip()
        if not doi.startswith("10."):
            raise ValueError(f"Invalid DOI: {doi}")
        return f"https://doi.org/{doi}"

    def _normalize_author_id(self, author_id: str) -> str:
        """Normalize author identifier to OpenAlex author ID."""
        author_id = author_id.strip()

        # Already an OpenAlex ID
        if author_id.startswith("A"):
            return author_id

        # ORCID
        if author_id.startswith("http://orcid.org") or author_id.startswith(
            "https://orcid.org"
        ):
            return author_id.replace("http://orcid.org/", "").replace(
                "https://orcid.org/", ""
            )

        # Assume it's an ORCID if it looks like one
        if len(author_id) == 19 and author_id.count("-") == 4:
            return author_id

        # Search by name - return as-is and let API handle it
        return author_id

    def _transform_work(self, work: dict) -> dict:
        """Transform OpenAlex work to standard format."""
        return {
            "id": work.get("id"),
            "doi": work.get("doi"),
            "title": work.get("title"),
            "abstract": work.get("abstract"),
            "publication_year": work.get("publication_year"),
            "publication_date": work.get("publication_date"),
            "authors": [
                {"name": a.get("author", {}).get("display_name")}
                for a in work.get("authorships", [])
            ],
            "authorships": work.get("authorships", []),
            "cited_by_count": work.get("cited_by_count", 0),
            "referenced_works": work.get("referenced_works", []),
            "cited_by_api_url": work.get("cited_by_api_url"),
            "references_api_url": work.get("references_api_url"),
            "host_venue": work.get("host_venue", {}),
            "concepts": work.get("concepts", []),
            "keywords": [
                k.get("display_name")
                for k in work.get("keywords", [])
            ],
            "is_oa": work.get("open_access", {}).get("is_oa", False),
            "oa_url": work.get("open_access", {}).get("oa_url"),
        }

    def _transform_author(self, author: dict) -> dict:
        """Transform OpenAlex author to standard format."""
        return {
            "id": author.get("id"),
            "orcid": author.get("orcid"),
            "display_name": author.get("display_name"),
            "display_name_alternatives": author.get("display_name_alternatives", []),
            "works_count": author.get("works_count", 0),
            "cited_by_count": author.get("cited_by_count", 0),
            "last_known_institution": author.get("last_known_institution"),
            "institutions": author.get("institutions", []),
            "x_concepts": author.get("x_concepts", []),
            "works_api_url": author.get("works_api_url"),
        }

    def _transform_institution(self, institution: dict) -> dict:
        """Transform OpenAlex institution to standard format."""
        return {
            "id": institution.get("id"),
            "display_name": institution.get("display_name"),
            "country_code": institution.get("country_code"),
            "type": institution.get("type"),
            "works_count": institution.get("works_count", 0),
            "cited_by_count": institution.get("cited_by_count", 0),
        }

    def _transform_venue(self, venue: dict) -> dict:
        """Transform OpenAlex venue to standard format."""
        return {
            "id": venue.get("id"),
            "display_name": venue.get("display_name"),
            "type": venue.get("type"),
            "issn": venue.get("issn"),
            "is_oa": venue.get("is_oa"),
            "works_count": venue.get("works_count", 0),
            "cited_by_count": venue.get("cited_by_count", 0),
        }


# Register the data source
DataSourceRegistry.register("openalex", OpenAlexDataSource, enabled=True)
