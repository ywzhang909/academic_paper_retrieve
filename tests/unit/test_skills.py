"""Tests for MetadataExtractor skill."""

from __future__ import annotations

from pathlib import Path
from uuid import uuid4

import pytest

from paper_acquisition_skills.core.exceptions import PDFProcessingError
from paper_acquisition_skills.skills.metadata_extractor import MetadataExtractor


class TestMetadataExtractorInitialization:
    """Tests for MetadataExtractor initialization."""

    def test_create_extractor(self):
        """Test creating a MetadataExtractor instance."""
        extractor = MetadataExtractor()
        assert extractor is not None


class TestMetadataExtractorDOI:
    """Tests for DOI extraction."""

    def test_extract_doi_from_text(self):
        """Test extracting DOI from text."""
        extractor = MetadataExtractor()
        
        text = "This paper has DOI: 10.1234/example.doi"
        doi = extractor._extract_doi(text)
        
        assert doi == "10.1234/example.doi"

    def test_extract_doi_with_doi_org(self):
        """Test extracting DOI with doi.org prefix."""
        extractor = MetadataExtractor()
        
        text = "Available at doi.org/10.1234/test"
        doi = extractor._extract_doi(text)
        
        assert doi == "10.1234/test"

    def test_extract_doi_not_found(self):
        """Test when no DOI is present."""
        extractor = MetadataExtractor()
        
        text = "This text has no DOI"
        doi = extractor._extract_doi(text)
        
        assert doi is None

    def test_extract_doi_multiple_patterns(self):
        """Test extracting DOI with various patterns."""
        extractor = MetadataExtractor()
        
        patterns = [
            ("DOI:10.1000/xyz123", "10.1000/xyz123"),
            ("DOI: 10.1000/xyz123", "10.1000/xyz123"),
            ("doi: 10.1000/xyz123", "10.1000/xyz123"),
            ("https://doi.org/10.1000/xyz123", "10.1000/xyz123"),
        ]
        
        for text, expected in patterns:
            doi = extractor._extract_doi(text)
            assert doi == expected, f"Failed for: {text}"

    def test_extract_doi_strips_trailing_punctuation(self):
        """Test that DOI extraction strips trailing punctuation."""
        extractor = MetadataExtractor()
        
        text = "DOI: 10.1234/test."
        doi = extractor._extract_doi(text)
        
        assert doi == "10.1234/test"


class TestMetadataExtractorYear:
    """Tests for year extraction."""

    def test_extract_year_from_text(self):
        """Test extracting year from text."""
        extractor = MetadataExtractor()
        
        text = "Published in 2024, this paper..."
        year = extractor._extract_year(text)
        
        assert year == 2024

    def test_extract_year_returns_most_recent(self):
        """Test that most recent year is returned."""
        extractor = MetadataExtractor()
        
        text = "Studies from 2019 and 2023 and 2020"
        year = extractor._extract_year(text)
        
        assert year == 2023

    def test_extract_year_old_papers(self):
        """Test extracting year from old papers."""
        extractor = MetadataExtractor()
        
        text = "Published in 1995"
        year = extractor._extract_year(text)
        
        assert year == 1995

    def test_extract_year_not_found(self):
        """Test when no valid year is present."""
        extractor = MetadataExtractor()
        
        text = "No year here, just 123 or 3000"
        year = extractor._extract_year(text)
        
        assert year is None

    def test_extract_year_ignores_invalid_years(self):
        """Test that invalid years are ignored."""
        extractor = MetadataExtractor()

        text = "Years: 1899, 2100, 2024"
        year = extractor._extract_year(text)

        # Should only consider 1900-current_year
        # 1899 is too old, 2100 is in the future, so 2024 should be returned
        assert year == 2024


class TestMetadataExtractorAbstract:
    """Tests for abstract extraction."""

    def test_extract_abstract_with_label(self):
        """Test extracting abstract with "Abstract" label."""
        extractor = MetadataExtractor()
        
        text = """Title

Abstract: This is the abstract of the paper. It describes the research.

Introduction: This is the introduction."""
        
        abstract = extractor._extract_abstract(text)
        
        assert "This is the abstract" in abstract

    def test_extract_abstract_chinese(self):
        """Test extracting Chinese abstract."""
        extractor = MetadataExtractor()
        
        text = """标题

摘要：这是论文的摘要。它描述了研究内容。

引言：这是引言部分。"""
        
        abstract = extractor._extract_abstract(text)
        
        assert abstract is not None
        assert "摘要" in abstract or "这是论文" in abstract

    def test_extract_abstract_fallback(self):
        """Test fallback abstract extraction."""
        extractor = MetadataExtractor()
        
        # No "Abstract" label, but a long paragraph
        text = """This is a long paragraph that could be an abstract. """ * 20
        
        abstract = extractor._extract_abstract(text)
        
        assert abstract is not None

    def test_extract_abstract_not_found(self):
        """Test when no abstract is found."""
        extractor = MetadataExtractor()
        
        text = "Short text. No abstract here."
        abstract = extractor._extract_abstract(text)
        
        assert abstract is None

    def test_extract_abstract_length_limit(self):
        """Test that abstract is limited to 2000 characters."""
        extractor = MetadataExtractor()
        
        text = f"Abstract: {'A' * 3000}\n\nIntroduction"
        abstract = extractor._extract_abstract(text)
        
        assert len(abstract) <= 2000


class TestMetadataExtractorAuthors:
    """Tests for author extraction."""

    def test_parse_single_author(self):
        """Test parsing a single author."""
        extractor = MetadataExtractor()
        
        authors = extractor._parse_authors("John Doe")
        
        assert len(authors) == 1
        assert authors[0]["name"] == "John Doe"

    def test_parse_multiple_authors_comma(self):
        """Test parsing multiple authors with commas."""
        extractor = MetadataExtractor()
        
        authors = extractor._parse_authors("John Doe, Jane Smith, Bob Johnson")
        
        assert len(authors) == 3
        assert authors[0]["name"] == "John Doe"
        assert authors[1]["name"] == "Jane Smith"
        assert authors[2]["name"] == "Bob Johnson"

    def test_parse_authors_semicolon(self):
        """Test parsing authors with semicolons."""
        extractor = MetadataExtractor()
        
        authors = extractor._parse_authors("John Doe; Jane Smith")
        
        assert len(authors) == 2

    def test_parse_authors_filters_short_names(self):
        """Test that very short names are filtered out."""
        extractor = MetadataExtractor()
        
        authors = extractor._parse_authors("AB, John Doe")
        
        # "AB" is too short (<= 2 chars)
        assert len(authors) == 1
        assert authors[0]["name"] == "John Doe"

    def test_parse_authors_empty(self):
        """Test parsing empty author string."""
        extractor = MetadataExtractor()
        
        authors = extractor._parse_authors("")
        
        assert authors == []


class TestMetadataExtractorKeywords:
    """Tests for keyword extraction."""

    def test_parse_keywords_comma(self):
        """Test parsing keywords with commas."""
        extractor = MetadataExtractor()
        
        keywords = extractor._parse_keywords("machine learning, NLP, AI")
        
        assert keywords == ["machine learning", "NLP", "AI"]

    def test_parse_keywords_semicolon(self):
        """Test parsing keywords with semicolons."""
        extractor = MetadataExtractor()
        
        keywords = extractor._parse_keywords("keyword1; keyword2")
        
        assert keywords == ["keyword1", "keyword2"]

    def test_parse_keywords_whitespace(self):
        """Test that whitespace is stripped."""
        extractor = MetadataExtractor()
        
        keywords = extractor._parse_keywords("  keyword1  ,  keyword2  ")
        
        assert keywords == ["keyword1", "keyword2"]

    def test_parse_keywords_empty(self):
        """Test parsing empty keyword string."""
        extractor = MetadataExtractor()
        
        keywords = extractor._parse_keywords("")
        
        assert keywords == []

    def test_parse_keywords_none(self):
        """Test parsing None keyword string."""
        extractor = MetadataExtractor()
        
        keywords = extractor._parse_keywords(None)
        
        assert keywords == []


class TestMetadataExtractorExtract:
    """Tests for the main extract method."""

    @pytest.mark.asyncio
    async def test_extract_metadata_from_pdf(self, tmp_path: Path):
        """Test extracting metadata from a real PDF file."""
        # Create a minimal PDF for testing
        pdf_content = b"\n".join([
            b"%PDF-1.4",
            b"1 0 obj",
            b"<<",
            b"/Type /Catalog",
            b"/Pages 2 0 R",
            b">>",
            b"endobj",
            b"2 0 obj",
            b"<<",
            b"/Type /Pages",
            b"/Kids [3 0 R]",
            b"/Count 1",
            b">>",
            b"endobj",
            b"3 0 obj",
            b"<<",
            b"/Type /Page",
            b"/Parent 2 0 R",
            b"/MediaBox [0 0 612 792]",
            b"/Contents 4 0 R",
            b">>",
            b"endobj",
            b"4 0 obj",
            b"<<",
            b"/Length 44",
            b">>",
            b"stream",
            b"BT",
            b"/F1 12 Tf",
            b"100 700 Td",
            b"(DOI: 10.1234/test) Tj",
            b"ET",
            b"endstream",
            b"endobj",
            b"xref",
            b"0 5",
            b"0000000000 65535 f ",
            b"0000000009 00000 n ",
            b"0000000058 00000 n ",
            b"0000000115 00000 n ",
            b"0000000214 00000 n ",
            b"trailer",
            b"<<",
            b"/Size 5",
            b"/Root 1 0 R",
            b">>",
            b"startxref",
            b"308",
            b"%%EOF",
        ])
        
        pdf_path = tmp_path / "test.pdf"
        pdf_path.write_bytes(pdf_content)
        
        extractor = MetadataExtractor()
        metadata = await extractor.extract(pdf_path)
        
        assert metadata is not None
        assert "pages" in metadata
        assert "file_size" in metadata

    @pytest.mark.asyncio
    async def test_extract_metadata_from_nonexistent_file(self):
        """Test extracting metadata from non-existent file."""
        extractor = MetadataExtractor()
        
        with pytest.raises(PDFProcessingError):
            await extractor.extract("/nonexistent/file.pdf")

    @pytest.mark.asyncio
    async def test_extract_metadata_returns_expected_fields(self, tmp_path: Path):
        """Test that extract returns expected metadata fields."""
        # Create a test PDF with metadata
        pdf_content = b"\n".join([
            b"%PDF-1.4",
            b"1 0 obj",
            b"<<",
            b"/Type /Catalog",
            b">>",
            b"endobj",
            b"xref",
            b"0 2",
            b"0000000000 65535 f ",
            b"0000000009 00000 n ",
            b"trailer",
            b"<<",
            b"/Size 2",
            b"/Root 1 0 R",
            b">>",
            b"startxref",
            b"52",
            b"%%EOF",
        ])
        
        pdf_path = tmp_path / "test.pdf"
        pdf_path.write_bytes(pdf_content)
        
        extractor = MetadataExtractor()
        metadata = await extractor.extract(pdf_path)
        
        expected_fields = [
            "title", "authors", "abstract", "doi", "year",
            "venue", "keywords", "pages", "file_size"
        ]
        
        for field in expected_fields:
            assert field in metadata, f"Missing field: {field}"


class TestMetadataExtractorFullText:
    """Tests for full text extraction."""

    @pytest.mark.asyncio
    async def test_extract_full_text(self, tmp_path: Path):
        """Test extracting full text from PDF."""
        # Create a test PDF
        pdf_content = b"\n".join([
            b"%PDF-1.4",
            b"1 0 obj",
            b"<<",
            b"/Type /Catalog",
            b">>",
            b"endobj",
            b"xref",
            b"0 2",
            b"0000000000 65535 f ",
            b"0000000009 00000 n ",
            b"trailer",
            b"<<",
            b"/Size 2",
            b"/Root 1 0 R",
            b">>",
            b"startxref",
            b"52",
            b"%%EOF",
        ])
        
        pdf_path = tmp_path / "test.pdf"
        pdf_path.write_bytes(pdf_content)
        
        extractor = MetadataExtractor()
        text = await extractor.extract_full_text(pdf_path)
        
        assert isinstance(text, str)

    @pytest.mark.asyncio
    async def test_extract_full_text_from_nonexistent_file(self):
        """Test extracting full text from non-existent file."""
        extractor = MetadataExtractor()
        
        with pytest.raises(PDFProcessingError):
            await extractor.extract_full_text("/nonexistent/file.pdf")


class TestMetadataExtractorErrorHandling:
    """Tests for error handling."""

    @pytest.mark.asyncio
    async def test_extract_handles_corrupted_pdf(self, tmp_path: Path):
        """Test handling of corrupted PDF."""
        pdf_path = tmp_path / "corrupted.pdf"
        pdf_path.write_text("This is not a PDF file")
        
        extractor = MetadataExtractor()
        
        with pytest.raises(PDFProcessingError):
            await extractor.extract(pdf_path)

    def test_private_methods_handle_edge_cases(self):
        """Test that private methods handle edge cases gracefully."""
        extractor = MetadataExtractor()
        
        # Test with None/empty inputs
        assert extractor._extract_doi("") is None
        assert extractor._extract_doi(None) is None
        assert extractor._extract_year("") is None
        assert extractor._extract_abstract("") is None
        assert extractor._parse_authors("") == []
        assert extractor._parse_keywords("") == []

    def test_doi_extraction_handles_special_characters(self):
        """Test DOI extraction with special characters."""
        extractor = MetadataExtractor()
        
        # DOIs can contain various characters
        text = "DOI: 10.1234/test.v1.i2"
        doi = extractor._extract_doi(text)
        assert doi == "10.1234/test.v1.i2"
