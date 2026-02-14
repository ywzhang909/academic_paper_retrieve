"""Tests for CitationService."""

from __future__ import annotations

import pytest
from unittest.mock import AsyncMock, MagicMock, patch

from paper_acquisition_skills.services.citation_service import (
    CitationEdge,
    CitationNetwork,
    CitationNode,
    CitationService,
)


class TestCitationServiceInitialization:
    """Tests for CitationService initialization."""

    def test_create_citation_service(self):
        """Test creating a CitationService instance."""
        service = CitationService()

        assert service is not None
        assert service._openalex is not None
        assert service._semantic_scholar is not None


class TestCitationServiceGetReferences:
    """Tests for get_references method."""

    @pytest.mark.asyncio
    async def test_get_references_success(self):
        """Test getting references successfully."""
        service = CitationService()

        # Mock the OpenAlex response
        mock_data = [
            {"doi": "10.1234/ref1", "title": "Reference 1"},
            {"doi": "10.1234/ref2", "title": "Reference 2"},
        ]

        with patch.object(
            service._openalex,
            "get_references",
            new_callable=AsyncMock,
            return_value=MagicMock(success=True, data=mock_data),
        ):
            result = await service.get_references("10.1234/test")

            assert len(result) == 2
            assert result[0]["doi"] == "10.1234/ref1"

    @pytest.mark.asyncio
    async def test_get_references_fallback(self):
        """Test fallback to Semantic Scholar when OpenAlex fails."""
        service = CitationService()

        mock_data = [{"doi": "10.1234/ref1", "title": "Reference 1"}]

        # OpenAlex fails
        with patch.object(
            service._openalex,
            "get_references",
            new_callable=AsyncMock,
            return_value=MagicMock(success=False, data=None),
        ):
            # Semantic Scholar succeeds
            with patch.object(
                service._semantic_scholar,
                "get_references",
                new_callable=AsyncMock,
                return_value=MagicMock(success=True, data=mock_data),
            ):
                result = await service.get_references("10.1234/test")

                assert len(result) == 1
                assert result[0]["doi"] == "10.1234/ref1"

    @pytest.mark.asyncio
    async def test_get_references_empty(self):
        """Test when no references are found."""
        service = CitationService()

        with patch.object(
            service._openalex,
            "get_references",
            new_callable=AsyncMock,
            return_value=MagicMock(success=True, data=None),
        ):
            result = await service.get_references("10.1234/test")

            assert result == []


class TestCitationServiceGetCitations:
    """Tests for get_citations method."""

    @pytest.mark.asyncio
    async def test_get_citations_success(self):
        """Test getting citations successfully."""
        service = CitationService()

        mock_data = [
            {"doi": "10.1234/cit1", "title": "Citation 1"},
            {"doi": "10.1234/cit2", "title": "Citation 2"},
        ]

        with patch.object(
            service._openalex,
            "get_citations",
            new_callable=AsyncMock,
            return_value=MagicMock(success=True, data=mock_data),
        ):
            result = await service.get_citations("10.1234/test")

            assert len(result) == 2
            assert result[0]["doi"] == "10.1234/cit1"

    @pytest.mark.asyncio
    async def test_get_citations_empty(self):
        """Test when no citations are found."""
        service = CitationService()

        with patch.object(
            service._openalex,
            "get_citations",
            new_callable=AsyncMock,
            return_value=MagicMock(success=True, data=None),
        ):
            result = await service.get_citations("10.1234/test")

            assert result == []


class TestCitationServiceBuildNetwork:
    """Tests for build_network method."""

    @pytest.mark.asyncio
    async def test_build_network_basic(self):
        """Test building a basic citation network."""
        service = CitationService()

        # Mock metadata response
        mock_metadata = {
            "doi": "10.1234/test",
            "title": "Test Paper",
            "publication_year": 2024,
            "cited_by_count": 10,
            "referenced_works": ["ref1", "ref2"],
            "is_oa": True,
        }

        # Mock references
        mock_references = [
            {
                "doi": "10.1234/ref1",
                "title": "Reference 1",
                "publication_year": 2023,
                "cited_by_count": 5,
                "referenced_works": [],
                "is_oa": True,
            }
        ]

        # Mock citations
        mock_citations = [
            {
                "doi": "10.1234/cit1",
                "title": "Citation 1",
                "publication_year": 2024,
                "cited_by_count": 3,
                "referenced_works": [],
                "is_oa": False,
            }
        ]

        with patch.object(
            service._openalex,
            "get_metadata",
            new_callable=AsyncMock,
            return_value=MagicMock(success=True, data=mock_metadata),
        ):
            with patch.object(
                service._openalex,
                "get_references",
                new_callable=AsyncMock,
                return_value=MagicMock(success=True, data=mock_references),
            ):
                with patch.object(
                    service._openalex,
                    "get_citations",
                    new_callable=AsyncMock,
                    return_value=MagicMock(success=True, data=mock_citations),
                ):
                    network = await service.build_network(
                        "10.1234/test", direction="both", depth=1
                    )

                    assert network.seed_doi == "10.1234/test"
                    # Should have seed + references + citations
                    assert len(network.nodes) >= 1

    @pytest.mark.asyncio
    async def test_build_network_forward_only(self):
        """Test building network with forward citations only."""
        service = CitationService()

        mock_metadata = {
            "doi": "10.1234/test",
            "title": "Test Paper",
            "publication_year": 2024,
            "cited_by_count": 10,
            "referenced_works": [],
            "is_oa": True,
        }

        mock_citations = [
            {
                "doi": "10.1234/cit1",
                "title": "Citation 1",
                "publication_year": 2024,
                "cited_by_count": 3,
                "referenced_works": [],
                "is_oa": False,
            }
        ]

        with patch.object(
            service._openalex,
            "get_metadata",
            new_callable=AsyncMock,
            return_value=MagicMock(success=True, data=mock_metadata),
        ):
            with patch.object(
                service._openalex,
                "get_citations",
                new_callable=AsyncMock,
                return_value=MagicMock(success=True, data=mock_citations),
            ):
                network = await service.build_network(
                    "10.1234/test", direction="forward", depth=1
                )

                assert network.seed_doi == "10.1234/test"

    @pytest.mark.asyncio
    async def test_build_network_backward_only(self):
        """Test building network with backward references only."""
        service = CitationService()

        mock_metadata = {
            "doi": "10.1234/test",
            "title": "Test Paper",
            "publication_year": 2024,
            "cited_by_count": 0,
            "referenced_works": [],
            "is_oa": True,
        }

        mock_references = [
            {
                "doi": "10.1234/ref1",
                "title": "Reference 1",
                "publication_year": 2023,
                "cited_by_count": 5,
                "referenced_works": [],
                "is_oa": True,
            }
        ]

        with patch.object(
            service._openalex,
            "get_metadata",
            new_callable=AsyncMock,
            return_value=MagicMock(success=True, data=mock_metadata),
        ):
            with patch.object(
                service._openalex,
                "get_references",
                new_callable=AsyncMock,
                return_value=MagicMock(success=True, data=mock_references),
            ):
                network = await service.build_network(
                    "10.1234/test", direction="backward", depth=1
                )

                assert network.seed_doi == "10.1234/test"


class TestCitationServiceGetNetworkStats:
    """Tests for get_network_stats method."""

    @pytest.mark.asyncio
    async def test_get_network_stats(self):
        """Test getting network statistics."""
        service = CitationService()

        mock_references = [{"doi": f"10.1234/ref{i}"} for i in range(5)]
        mock_citations = [{"doi": f"10.1234/cit{i}"} for i in range(3)]

        with patch.object(
            service._openalex,
            "get_references",
            new_callable=AsyncMock,
            return_value=MagicMock(success=True, data=mock_references),
        ):
            with patch.object(
                service._openalex,
                "get_citations",
                new_callable=AsyncMock,
                return_value=MagicMock(success=True, data=mock_citations),
            ):
                stats = await service.get_network_stats("10.1234/test")

                assert stats["doi"] == "10.1234/test"
                assert stats["references_count"] == 5
                assert stats["citations_count"] == 3
                assert stats["total_connected"] == 8


class TestCitationDataClasses:
    """Tests for Citation data classes."""

    def test_citation_node(self):
        """Test CitationNode creation."""
        node = CitationNode(
            doi="10.1234/test",
            title="Test Paper",
            year=2024,
            citations_count=10,
            references_count=5,
            is_oa=True,
        )

        assert node.doi == "10.1234/test"
        assert node.title == "Test Paper"
        assert node.year == 2024
        assert node.citations_count == 10
        assert node.references_count == 5
        assert node.is_oa is True

    def test_citation_edge(self):
        """Test CitationEdge creation."""
        edge = CitationEdge(
            source_doi="10.1234/test",
            target_doi="10.1234/ref1",
            edge_type="references",
        )

        assert edge.source_doi == "10.1234/test"
        assert edge.target_doi == "10.1234/ref1"
        assert edge.edge_type == "references"

    def test_citation_network(self):
        """Test CitationNetwork creation."""
        nodes = [
            CitationNode(
                doi="10.1234/test",
                title="Test",
                year=2024,
                citations_count=0,
                references_count=0,
                is_oa=True,
            )
        ]
        edges = []

        network = CitationNetwork(
            seed_doi="10.1234/test",
            nodes=nodes,
            edges=edges,
            depth=1,
        )

        assert network.seed_doi == "10.1234/test"
        assert len(network.nodes) == 1
        assert network.depth == 1
