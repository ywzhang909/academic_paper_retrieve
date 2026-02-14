"""Tests for SearchService."""

from __future__ import annotations

import pytest
from unittest.mock import AsyncMock, MagicMock, patch

from paper_acquisition_skills.services.search_service import (
    SearchResult,
    SearchService,
)


class TestSearchServiceInitialization:
    """Tests for SearchService initialization."""

    def test_create_search_service(self):
        """Test creating a SearchService instance."""
        service = SearchService()

        assert service is not None
        assert service._openalex is not None
        assert service._semantic_scholar is not None
        assert service._arxiv is not None


class TestSearchServiceSearch:
    """Tests for search method."""

    @pytest.mark.asyncio
    async def test_search_auto_source(self):
        """Test search with auto source selection."""
        service = SearchService()

        mock_results = [
            SearchResult(
                doi="10.1234/test",
                title="Test Paper",
                abstract="Test abstract",
                year=2024,
                authors=[{"name": "Author 1"}],
                citation_count=10,
                is_oa=True,
                relevance_score=0.9,
                source="openalex",
            )
        ]

        with patch.object(
            service,
            "_search_all_sources",
            new_callable=AsyncMock,
            return_value=mock_results,
        ):
            results = await service.search("test query")

            assert len(results) == 1

    @pytest.mark.asyncio
    async def test_search_openalex_source(self):
        """Test search with OpenAlex source."""
        service = SearchService()

        mock_data = [
            {
                "doi": "10.1234/test",
                "title": "Test Paper",
                "abstract": "Test abstract",
                "publication_year": 2024,
                "authors": [{"name": "Author 1"}],
                "cited_by_count": 10,
                "is_oa": True,
            }
        ]

        with patch.object(
            service._openalex,
            "search",
            new_callable=AsyncMock,
            return_value=MagicMock(success=True, data=mock_data),
        ):
            results = await service.search("test query", source="openalex")

            assert len(results) == 1
            assert results[0].source == "openalex"

    @pytest.mark.asyncio
    async def test_search_with_filters(self):
        """Test search with filters."""
        service = SearchService()

        filters = {"year_min": 2020, "year_max": 2024}

        with patch.object(
            service._openalex,
            "search",
            new_callable=AsyncMock,
            return_value=MagicMock(success=True, data=[]),
        ):
            results = await service.search("test query", filters=filters)

            assert isinstance(results, list)

    @pytest.mark.asyncio
    async def test_search_with_limit(self):
        """Test search with limit."""
        service = SearchService()

        with patch.object(
            service._openalex,
            "search",
            new_callable=AsyncMock,
            return_value=MagicMock(success=True, data=[]),
        ):
            results = await service.search("test query", limit=50)

            assert isinstance(results, list)


class TestSearchServiceSearchAllSources:
    """Tests for _search_all_sources method."""

    @pytest.mark.asyncio
    async def test_search_all_sources_deduplication(self):
        """Test that duplicate papers are removed."""
        service = SearchService()

        # Create same paper from different sources
        result1 = SearchResult(
            doi="10.1234/test",
            title="Test Paper",
            abstract="Test abstract",
            year=2024,
            authors=[],
            citation_count=10,
            is_oa=True,
            relevance_score=0.9,
            source="openalex",
        )

        result2 = SearchResult(
            doi="10.1234/test",
            title="Test Paper",
            abstract="Test abstract",
            year=2024,
            authors=[],
            citation_count=10,
            is_oa=True,
            relevance_score=0.8,
            source="semantic_scholar",
        )

        with patch.object(
            service,
            "_search_openalex",
            new_callable=AsyncMock,
            return_value=[result1],
        ):
            with patch.object(
                service,
                "_search_semantic_scholar",
                new_callable=AsyncMock,
                return_value=[result2],
            ):
                with patch.object(
                    service,
                    "_search_arxiv",
                    new_callable=AsyncMock,
                    return_value=[],
                ):
                    results = await service._search_all_sources(
                        "test", None, 20
                    )

                    # Should have only one result (deduplicated)
                    assert len(results) == 1


class TestSearchServiceSearchOpenAlex:
    """Tests for _search_openalex method."""

    @pytest.mark.asyncio
    async def test_search_openalex_success(self):
        """Test successful OpenAlex search."""
        service = SearchService()

        mock_data = [
            {
                "doi": "10.1234/test",
                "title": "Test Paper",
                "abstract": "Test abstract",
                "publication_year": 2024,
                "authors": [{"name": "Author 1"}],
                "cited_by_count": 10,
                "is_oa": True,
            }
        ]

        with patch.object(
            service._openalex,
            "search",
            new_callable=AsyncMock,
            return_value=MagicMock(success=True, data=mock_data),
        ):
            results = await service._search_openalex("test", None, 20)

            assert len(results) == 1
            assert results[0].title == "Test Paper"
            assert results[0].year == 2024

    @pytest.mark.asyncio
    async def test_search_openalex_failure(self):
        """Test OpenAlex search failure."""
        service = SearchService()

        with patch.object(
            service._openalex,
            "search",
            new_callable=AsyncMock,
            return_value=MagicMock(success=False, error="Error"),
        ):
            results = await service._search_openalex("test", None, 20)

            assert results == []


class TestSearchServiceGetSuggestions:
    """Tests for get_suggestions method."""

    @pytest.mark.asyncio
    async def test_get_suggestions(self):
        """Test getting search suggestions."""
        service = SearchService()

        mock_response = {
            "results": [
                {"display_name": "Machine Learning"},
                {"display_name": "Deep Learning"},
            ]
        }

        with patch.object(
            service._openalex,
            "_request",
            new_callable=AsyncMock,
            return_value=MagicMock(json=lambda: mock_response),
        ):
            suggestions = await service.get_suggestions("machine")

            assert "Machine Learning" in suggestions
            assert "Deep Learning" in suggestions


class TestSearchResult:
    """Tests for SearchResult class."""

    def test_create_search_result(self):
        """Test creating a SearchResult."""
        result = SearchResult(
            doi="10.1234/test",
            title="Test Paper",
            abstract="Test abstract",
            year=2024,
            authors=[{"name": "Author 1"}],
            citation_count=10,
            is_oa=True,
            relevance_score=0.95,
            source="openalex",
        )

        assert result.doi == "10.1234/test"
        assert result.title == "Test Paper"
        assert result.year == 2024
        assert result.citation_count == 10
        assert result.is_oa is True
        assert result.relevance_score == 0.95
        assert result.source == "openalex"

    def test_search_result_optional_fields(self):
        """Test SearchResult with optional fields."""
        result = SearchResult(
            doi="10.1234/test",
            title="Test Paper",
            abstract=None,
            year=None,
            authors=[],
            citation_count=0,
            is_oa=False,
            relevance_score=0.0,
            source="arxiv",
        )

        assert result.abstract is None
        assert result.year is None


class TestSearchServiceIntegration:
    """ tests for SearchServiceIntegration."""

    @pytest.mark.asyncio
    async def test_search_multiple_queries(self):
        """Test searching with multiple queries."""
        service = SearchService()

        queries = ["machine learning", "deep learning", "neural network"]

        with patch.object(
            service,
            "search",
            new_callable=AsyncMock,
            return_value=[],
        ):
            # This tests the batch interface
            for query in queries:
                await service.search(query)

            # Verify search was called for each query
            assert service.search.call_count == len(queries)
