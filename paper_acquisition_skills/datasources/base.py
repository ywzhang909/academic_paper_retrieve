"""Paper Acquisition Skills - Data Sources Base Classes.

This module defines the abstract base classes for external data sources.
Users can implement custom data sources by extending BaseDataSource.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Generic, TypeVar

import httpx

from paper_acquisition_skills.core.config import get_settings
from paper_acquisition_skills.core.exceptions import DataSourceError

T = TypeVar("T")

settings = get_settings()


class DataSourceCapability(str, Enum):
    """Data source capability enum."""

    REFERENCES = "references"  # References (backward citations)
    CITATIONS = "citations"  # Forward citations
    METADATA = "metadata"  # Paper metadata
    FULLTEXT = "fulltext"  # Full text content
    OA_STATUS = "oa_status"  # Open access status
    AUTHOR_PROFILE = "author_profile"  # Author profile
    INSTITUTION_PROFILE = "institution_profile"  # Institution profile
    SEARCH = "search"  # Semantic search
    VENUE_INFO = "venue_info"  # Venue information


@dataclass
class DataSourceResult(Generic[T]):
    """Data source result wrapper.

    Attributes:
        success: Whether the request was successful
        data: The returned data
        error: Error message if failed
        source: Name of the data source
    """

    success: bool
    data: T | None = None
    error: str | None = None
    source: str | None = None

    @classmethod
    def ok(cls, data: T, source: str) -> DataSourceResult[T]:
        """Create a successful result."""
        return cls(success=True, data=data, source=source)

    @classmethod
    def err(cls, error: str, source: str) -> DataSourceResult[T]:
        """Create an error result."""
        return cls(success=False, error=error, source=source)


class BaseDataSource(ABC):
    """Abstract base class for data sources.

    Users can extend this class to implement custom data sources.

    Example:
        ```python
        from paper_acquisition_skills.datasources import (
            BaseDataSource,
            DataSourceCapability,
            DataSourceResult,
            DataSourceRegistry,
        )

        class MyCustomDataSource(BaseDataSource):
            name = "my_custom"
            capabilities = [DataSourceCapability.METADATA]
            rate_limit = 60  # requests per minute

            async def get_metadata(self, identifier: str) -> DataSourceResult[dict]:
                # Your implementation
                pass

            async def get_references(self, doi: str) -> DataSourceResult[list[dict]]:
                pass

            async def get_citations(self, doi: str) -> DataSourceResult[list[dict]]:
                pass

            async def search(self, query: str, **kwargs) -> DataSourceResult[list[dict]]:
                pass

        # Register your data source
        DataSourceRegistry.register("my_custom", MyCustomDataSource)
        ```
    """

    # Subclasses must define these class attributes
    name: str = "base"
    capabilities: list[DataSourceCapability] = []
    rate_limit: int = 60  # requests per minute
    base_url: str = ""

    def __init__(self) -> None:
        """Initialize the data source with HTTP client."""
        self._client: httpx.AsyncClient | None = None
        self._request_count = 0

    async def _get_client(self) -> httpx.AsyncClient:
        """Get or create HTTP client."""
        if self._client is None:
            self._client = httpx.AsyncClient(
                base_url=self.base_url,
                timeout=30.0,
                limits=httpx.Limits(max_keepalive_connections=10, max_connections=100),
            )
        return self._client

    async def close(self) -> None:
        """Close the HTTP client."""
        if self._client is not None:
            await self._client.aclose()
            self._client = None

    async def _request(
        self,
        method: str,
        url: str,
        **kwargs: Any,
    ) -> httpx.Response:
        """Make an HTTP request with error handling.

        Args:
            method: HTTP method
            url: Request URL
            **kwargs: Additional request parameters

        Returns:
            Response object

        Raises:
            DataSourceError: If request fails
        """
        client = await self._get_client()
        try:
            response = await client.request(method, url, **kwargs)
            response.raise_for_status()
            self._request_count += 1
            return response
        except httpx.HTTPStatusError as e:
            raise DataSourceError(
                f"HTTP error {e.response.status_code}: {e.response.text}"
            ) from e
        except httpx.RequestError as e:
            raise DataSourceError(f"Request failed: {str(e)}") from e

    # ============================================================
    # Abstract methods - must be implemented by subclasses
    # ============================================================

    @abstractmethod
    async def get_metadata(self, identifier: str) -> DataSourceResult[dict]:
        """Get paper metadata by identifier (DOI, arXiv ID, etc.).

        Args:
            identifier: Paper identifier (DOI, arXiv ID, PMID, etc.)

        Returns:
            DataSourceResult containing paper metadata
        """
        pass

    @abstractmethod
    async def get_references(self, doi: str) -> DataSourceResult[list[dict]]:
        """Get references (papers cited by this paper).

        Args:
            doi: Paper DOI

        Returns:
            DataSourceResult containing list of references
        """
        pass

    @abstractmethod
    async def get_citations(self, doi: str) -> DataSourceResult[list[dict]]:
        """Get citations (papers citing this paper).

        Args:
            doi: Paper DOI

        Returns:
            DataSourceResult containing list of citations
        """
        pass

    @abstractmethod
    async def search(
        self,
        query: str,
        filters: dict[str, Any] | None = None,
        limit: int = 20,
        **kwargs: Any,
    ) -> DataSourceResult[list[dict]]:
        """Search for papers.

        Args:
            query: Search query
            filters: Optional filters (year, venue, etc.)
            limit: Maximum results
            **kwargs: Additional parameters

        Returns:
            DataSourceResult containing list of papers
        """
        pass

    # ============================================================
    # Optional methods - can be overridden by subclasses
    # ============================================================

    async def get_oa_status(self, doi: str) -> DataSourceResult[dict]:
        """Get open access status for a paper.

        Args:
            doi: Paper DOI

        Returns:
            DataSourceResult containing OA status
        """
        return DataSourceResult.err("Not supported", self.name)

    async def get_author_profile(self, author_id: str) -> DataSourceResult[dict]:
        """Get author profile.

        Args:
            author_id: Author identifier (ORCID, author name, etc.)

        Returns:
            DataSourceResult containing author profile
        """
        return DataSourceResult.err("Not supported", self.name)

    async def get_institution_profile(self, institution_name: str) -> DataSourceResult[dict]:
        """Get institution profile.

        Args:
            institution_name: Institution name

        Returns:
            DataSourceResult containing institution profile
        """
        return DataSourceResult.err("Not supported", self.name)

    async def get_venue_info(self, venue_name: str) -> DataSourceResult[dict]:
        """Get venue (journal/conference) information.

        Args:
            venue_name: Venue name

        Returns:
            DataSourceResult containing venue information
        """
        return DataSourceResult.err("Not supported", self.name)


class DataSourceRegistry:
    """Registry for data source implementations.

    Allows registering and retrieving data source instances.

    Example:
        ```python
        from paper_acquisition_skills.datasources import DataSourceRegistry

        # Get a data source
        source = DataSourceRegistry.get("openalex")

        # List all available sources
        print(DataSourceRegistry.list_sources())
        ```
    """

    _sources: dict[str, type[BaseDataSource]] = {}
    _instances: dict[str, BaseDataSource] = {}
    _enabled: dict[str, bool] = {}

    @classmethod
    def register(
        cls,
        name: str,
        source_class: type[BaseDataSource],
        enabled: bool = True,
    ) -> None:
        """Register a data source class.

        Args:
            name: Data source name
            source_class: Data source class
            enabled: Whether the source is enabled by default
        """
        cls._sources[name] = source_class
        cls._enabled[name] = enabled

    @classmethod
    def unregister(cls, name: str) -> None:
        """Unregister a data source.

        Args:
            name: Data source name
        """
        cls._sources.pop(name, None)
        cls._instances.pop(name, None)
        cls._enabled.pop(name, None)

    @classmethod
    def get(cls, name: str) -> BaseDataSource:
        """Get a data source instance.

        Args:
            name: Data source name

        Returns:
            Data source instance

        Raises:
            ValueError: If data source is not registered
        """
        if name not in cls._sources:
            raise ValueError(f"Data source '{name}' is not registered")

        if name not in cls._instances:
            cls._instances[name] = cls._sources[name]()

        return cls._instances[name]

    @classmethod
    def list_sources(cls) -> list[str]:
        """List all registered data source names.

        Returns:
            List of data source names
        """
        return list(cls._sources.keys())

    @classmethod
    def list_enabled_sources(cls) -> list[str]:
        """List all enabled data source names.

        Returns:
            List of enabled data source names
        """
        return [name for name in cls._sources.keys() if cls._enabled.get(name, False)]

    @classmethod
    def is_enabled(cls, name: str) -> bool:
        """Check if a data source is enabled.

        Args:
            name: Data source name

        Returns:
            True if enabled
        """
        return cls._enabled.get(name, False)

    @classmethod
    def enable(cls, name: str) -> None:
        """Enable a data source.

        Args:
            name: Data source name
        """
        cls._enabled[name] = True

    @classmethod
    def disable(cls, name: str) -> None:
        """Disable a data source.

        Args:
            name: Data source name
        """
        cls._enabled[name] = False

    @classmethod
    async def close_all(cls) -> None:
        """Close all data source instances."""
        for instance in cls._instances.values():
            await instance.close()
