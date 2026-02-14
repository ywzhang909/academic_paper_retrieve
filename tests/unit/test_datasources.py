"""Tests for Data Sources module."""

from __future__ import annotations

import pytest

from paper_acquisition_skills.datasources import (
    BaseDataSource,
    DataSourceCapability,
    DataSourceRegistry,
    DataSourceResult,
)


class TestDataSourceCapability:
    """Tests for DataSourceCapability enum."""

    def test_capability_values(self):
        """Test capability enum values."""
        assert DataSourceCapability.REFERENCES == "references"
        assert DataSourceCapability.CITATIONS == "citations"
        assert DataSourceCapability.METADATA == "metadata"
        assert DataSourceCapability.FULLTEXT == "fulltext"
        assert DataSourceCapability.OA_STATUS == "oa_status"
        assert DataSourceCapability.AUTHOR_PROFILE == "author_profile"


class TestDataSourceResult:
    """Tests for DataSourceResult class."""

    def test_create_successful_result(self):
        """Test creating a successful result."""
        result = DataSourceResult.ok({"key": "value"}, "test_source")

        assert result.success is True
        assert result.data == {"key": "value"}
        assert result.source == "test_source"
        assert result.error is None

    def test_create_error_result(self):
        """Test creating an error result."""
        result = DataSourceResult.err("Error message", "test_source")

        assert result.success is False
        assert result.data is None
        assert result.error == "Error message"
        assert result.source == "test_source"


class TestBaseDataSource:
    """Tests for BaseDataSource class."""

    def test_base_class_has_required_attributes(self):
        """Test that base class defines required attributes."""
        # Create a minimal concrete implementation for testing
        class MinimalSource(BaseDataSource):
            name = "minimal"
            capabilities = [DataSourceCapability.METADATA]
            rate_limit = 60

            async def get_metadata(self, identifier: str) -> DataSourceResult[dict]:
                pass

            async def get_references(self, doi: str) -> DataSourceResult[list[dict]]:
                pass

            async def get_citations(self, doi: str) -> DataSourceResult[list[dict]]:
                pass

            async def search(
                self, query: str, filters: dict | None = None, limit: int = 20, **kwargs
            ) -> DataSourceResult[list[dict]]:
                pass

        source = MinimalSource()

        assert source.name == "minimal"
        assert DataSourceCapability.METADATA in source.capabilities
        assert source.rate_limit == 60

    def test_base_class_default_capabilities(self):
        """Test that base class has empty default capabilities."""

        class EmptySource(BaseDataSource):
            name = "empty"
            capabilities = []
            rate_limit = 60

            async def get_metadata(self, identifier: str) -> DataSourceResult[dict]:
                pass

            async def get_references(self, doi: str) -> DataSourceResult[list[dict]]:
                pass

            async def get_citations(self, doi: str) -> DataSourceResult[list[dict]]:
                pass

            async def search(
                self, query: str, filters: dict | None = None, limit: int = 20, **kwargs
            ) -> DataSourceResult[list[dict]]:
                pass

        source = EmptySource()
        assert source.capabilities == []


class TestDataSourceRegistry:
    """Tests for DataSourceRegistry class."""

    def test_register_source(self):
        """Test registering a data source."""

        class TestSource(BaseDataSource):
            name = "test_register"
            capabilities = [DataSourceCapability.METADATA]
            rate_limit = 60

            async def get_metadata(self, identifier: str) -> DataSourceResult[dict]:
                return DataSourceResult.ok({}, "test_register")

            async def get_references(self, doi: str) -> DataSourceResult[list[dict]]:
                return DataSourceResult.ok([], "test_register")

            async def get_citations(self, doi: str) -> DataSourceResult[list[dict]]:
                return DataSourceResult.ok([], "test_register")

            async def search(
                self, query: str, filters: dict | None = None, limit: int = 20, **kwargs
            ) -> DataSourceResult[list[dict]]:
                return DataSourceResult.ok([], "test_register")

        # Register the source
        DataSourceRegistry.register("test_source", TestSource, enabled=True)

        # Verify registration
        assert "test_source" in DataSourceRegistry.list_sources()

    def test_get_source(self):
        """Test getting a registered data source."""
        # This will use already registered sources from imports
        source = DataSourceRegistry.get("openalex")

        assert source is not None
        assert source.name == "openalex"

    def test_get_unregistered_source_raises(self):
        """Test that getting an unregistered source raises ValueError."""
        with pytest.raises(ValueError) as exc_info:
            DataSourceRegistry.get("nonexistent_source")

        assert "not registered" in str(exc_info.value)

    def test_list_sources(self):
        """Test listing registered sources."""
        sources = DataSourceRegistry.list_sources()

        # Should have at least the default sources
        assert "openalex" in sources
        assert "semantic_scholar" in sources
        assert "unpaywall" in sources
        assert "arxiv" in sources

    def test_enable_disable_source(self):
        """Test enabling and disabling sources."""

        class TestSource(BaseDataSource):
            name = "test_toggle"
            capabilities = []
            rate_limit = 60

            async def get_metadata(self, identifier: str) -> DataSourceResult[dict]:
                pass

            async def get_references(self, doi: str) -> DataSourceResult[list[dict]]:
                pass

            async def get_citations(self, doi: str) -> DataSourceResult[list[dict]]:
                pass

            async def search(
                self, query: str, filters: dict | None = None, limit: int = 20, **kwargs
            ) -> DataSourceResult[list[dict]]:
                pass

        DataSourceRegistry.register("test_toggle", TestSource, enabled=False)

        assert DataSourceRegistry.is_enabled("test_toggle") is False

        DataSourceRegistry.enable("test_toggle")
        assert DataSourceRegistry.is_enabled("test_toggle") is True

        DataSourceRegistry.disable("test_toggle")
        assert DataSourceRegistry.is_enabled("test_toggle") is False

    def test_unregister_source(self):
        """Test unregistering a source."""

        class TestSource(BaseDataSource):
            name = "test_unregister"
            capabilities = []
            rate_limit = 60

            async def get_metadata(self, identifier: str) -> DataSourceResult[dict]:
                pass

            async def get_references(self, doi: str) -> DataSourceResult[list[dict]]:
                pass

            async def get_citations(self, doi: str) -> DataSourceResult[list[dict]]:
                pass

            async def search(
                self, query: str, filters: dict | None = None, limit: int = 20, **kwargs
            ) -> DataSourceResult[list[dict]]:
                pass

        DataSourceRegistry.register("test_unreg", TestSource)
        assert "test_unreg" in DataSourceRegistry.list_sources()

        DataSourceRegistry.unregister("test_unreg")
        assert "test_unreg" not in DataSourceRegistry.list_sources()


class TestDataSourceImplementations:
    """Tests for individual data source implementations."""

    def test_openalex_source_exists(self):
        """Test that OpenAlex source is registered."""
        from paper_acquisition_skills.datasources.openalex import OpenAlexDataSource

        source = DataSourceRegistry.get("openalex")
        assert isinstance(source, OpenAlexDataSource)

    def test_openalex_capabilities(self):
        """Test OpenAlex source capabilities."""
        source = DataSourceRegistry.get("openalex")

        assert DataSourceCapability.METADATA in source.capabilities
        assert DataSourceCapability.REFERENCES in source.capabilities
        assert DataSourceCapability.CITATIONS in source.capabilities
        assert DataSourceCapability.AUTHOR_PROFILE in source.capabilities

    def test_semantic_scholar_source_exists(self):
        """Test that Semantic Scholar source is registered."""
        from paper_acquisition_skills.datasources.semantic_scholar import (
            SemanticScholarDataSource,
        )

        source = DataSourceRegistry.get("semantic_scholar")
        assert isinstance(source, SemanticScholarDataSource)

    def test_unpaywall_source_exists(self):
        """Test that Unpaywall source is registered."""
        from paper_acquisition_skills.datasources.unpaywall import UnpaywallDataSource

        source = DataSourceRegistry.get("unpaywall")
        assert isinstance(source, UnpaywallDataSource)

    def test_unpaywall_capabilities(self):
        """Test Unpaywall source capabilities."""
        source = DataSourceRegistry.get("unpaywall")

        assert DataSourceCapability.OA_STATUS in source.capabilities
        assert len(source.capabilities) == 1

    def test_arxiv_source_exists(self):
        """Test that arXiv source is registered."""
        from paper_acquisition_skills.datasources.arxiv import ArxivDataSource

        source = DataSourceRegistry.get("arxiv")
        assert isinstance(source, ArxivDataSource)

    def test_arxiv_capabilities(self):
        """Test arXiv source capabilities."""
        source = DataSourceRegistry.get("arxiv")

        assert DataSourceCapability.METADATA in source.capabilities
        assert DataSourceCapability.FULLTEXT in source.capabilities
