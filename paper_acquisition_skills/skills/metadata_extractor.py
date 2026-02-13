"""Paper Acquisition Skills - Metadata Extractor Skill."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

import fitz  # PyMuPDF

from paper_acquisition_skills.core.exceptions import PDFProcessingError


class MetadataExtractor:
    """Extract metadata from PDF files."""

    async def extract(self, file_path: str | Path) -> dict[str, Any]:
        """Extract metadata from PDF.

        Args:
            file_path: Path to PDF file

        Returns:
            Dictionary containing extracted metadata
        """
        try:
            doc = fitz.open(str(file_path))

            # Extract basic metadata
            metadata = {
                "title": None,
                "authors": [],
                "abstract": None,
                "doi": None,
                "year": None,
                "venue": None,
                "keywords": [],
                "pages": len(doc),
                "file_size": Path(file_path).stat().st_size,
            }

            # Get PDF metadata
            pdf_metadata = doc.metadata
            if pdf_metadata:
                metadata["title"] = pdf_metadata.get("title")
                metadata["author"] = pdf_metadata.get("author")
                metadata["subject"] = pdf_metadata.get("subject")
                metadata["keywords"] = self._parse_keywords(
                    pdf_metadata.get("keywords", "")
                )

            # Extract text from first few pages
            text = ""
            for page_num in range(min(3, len(doc))):
                text += doc[page_num].get_text()

            # Try to extract DOI
            metadata["doi"] = self._extract_doi(text)

            # Try to extract year
            metadata["year"] = self._extract_year(text)

            # Try to extract abstract
            metadata["abstract"] = self._extract_abstract(text)

            # Parse authors if available
            if metadata.get("author"):
                metadata["authors"] = self._parse_authors(metadata["author"])

            doc.close()
            return metadata

        except Exception as e:
            raise PDFProcessingError(f"Failed to extract metadata: {e}")

    def _extract_doi(self, text: str | None) -> str | None:
        """Extract DOI from text."""
        if not text:
            return None

        # Common DOI patterns
        doi_patterns = [
            r"10\.\d{4,}\/[^\s]+",
            r"DOI:\s*(10\.\d{4,}\/[^\s]+)",
            r"doi\.org\/(10\.\d{4,}\/[^\s]+)",
        ]

        for pattern in doi_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                doi = match.group(1) if match.groups() else match.group(0)
                return doi.strip(". ,;:")

        return None

    def _extract_year(self, text: str | None) -> int | None:
        """Extract publication year from text."""
        import datetime

        if not text:
            return None

        # Look for year patterns (1900-2025)
        year_pattern = r"\b(19\d{2}|20\d{2})\b"
        matches = re.findall(year_pattern, text)

        if matches:
            # Filter valid years (1900 to current year)
            current_year = datetime.datetime.now().year
            years = [int(y) for y in matches if 1900 <= int(y) <= current_year]
            if years:
                # Return the most recent year
                return max(years)

        return None

    def _extract_abstract(self, text: str | None) -> str | None:
        """Extract abstract from text."""
        if not text:
            return None

        # Look for "Abstract" section
        abstract_patterns = [
            r"(?i)abstract[\s:]*(.+?)(?=\n\s*\n|\n\s*(?:introduction|keywords|1\.\s))",
            r"(?i)摘要[\s:]*(.+?)(?=\n\s*\n|\n\s*(?:引言|关键词|1\.\s))",
        ]

        for pattern in abstract_patterns:
            match = re.search(pattern, text, re.DOTALL)
            if match:
                abstract = match.group(1).strip()
                # Clean up whitespace
                abstract = " ".join(abstract.split())
                return abstract[:2000]  # Limit length

        # Fallback: use first paragraph if it looks like an abstract
        paragraphs = text.split("\n\n")
        for para in paragraphs:
            para = para.strip()
            if len(para) > 200 and len(para) < 2000:
                # Check if it looks like an abstract (no section headers)
                if not re.match(r"^(?:Introduction|Keywords|1\.\s)", para, re.I):
                    return para

        return None

    def _parse_authors(self, author_string: str | None) -> list[dict[str, str]]:
        """Parse author string into list of authors."""
        if not author_string:
            return []

        authors = []

        # Split by common delimiters
        for name in re.split(r"[,;]", author_string):
            name = name.strip()
            if name and len(name) > 2:
                authors.append({"name": name})

        return authors

    def _parse_keywords(self, keyword_string: str) -> list[str]:
        """Parse keyword string into list."""
        if not keyword_string:
            return []

        # Split by common delimiters
        keywords = re.split(r"[,;]", keyword_string)
        return [k.strip() for k in keywords if k.strip()]

    async def extract_full_text(self, file_path: str | Path) -> str:
        """Extract full text from PDF.

        Args:
            file_path: Path to PDF file

        Returns:
            Full text content
        """
        try:
            doc = fitz.open(str(file_path))
            text = ""

            for page in doc:
                text += page.get_text()

            doc.close()
            return text

        except Exception as e:
            raise PDFProcessingError(f"Failed to extract full text: {e}")
