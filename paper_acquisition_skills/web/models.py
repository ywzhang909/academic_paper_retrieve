"""Paper model for web interface - compatible with MCP server format."""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any


@dataclass
class Paper:
    """Unified paper model compatible with MCP server Paper class."""

    paper_id: str
    title: str
    authors: list[str]
    abstract: str
    doi: str
    published_date: datetime | None
    pdf_url: str
    url: str
    source: str

    # Optional fields
    updated_date: datetime | None = None
    categories: list[str] = field(default_factory=list)
    keywords: list[str] = field(default_factory=list)
    citations: int = 0
    references: list[str] = field(default_factory=list)
    extra: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        """Convert paper to dictionary format."""
        return {
            "paper_id": self.paper_id,
            "title": self.title,
            "authors": "; ".join(self.authors) if self.authors else "",
            "abstract": self.abstract,
            "doi": self.doi,
            "published_date": self.published_date.isoformat() if self.published_date else "",
            "pdf_url": self.pdf_url,
            "url": self.url,
            "source": self.source,
            "updated_date": self.updated_date.isoformat() if self.updated_date else "",
            "categories": "; ".join(self.categories) if self.categories else "",
            "keywords": "; ".join(self.keywords) if self.keywords else "",
            "citations": self.citations,
            "references": "; ".join(self.references) if self.references else "",
            "extra": str(self.extra) if self.extra else "",
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Paper":
        """Create Paper from dictionary."""
        # Parse published_date
        published = None
        if data.get("published_date"):
            try:
                published = datetime.fromisoformat(data["published_date"])
            except (ValueError, TypeError):
                pass

        updated = None
        if data.get("updated_date"):
            try:
                updated = datetime.fromisoformat(data["updated_date"])
            except (ValueError, TypeError):
                pass

        # Parse authors
        authors = data.get("authors", "")
        if isinstance(authors, str):
            authors = [a.strip() for a in authors.split(";") if a.strip()]
        elif not authors:
            authors = []

        # Parse categories
        categories = data.get("categories", "")
        if isinstance(categories, str):
            categories = [c.strip() for c in categories.split(";") if c.strip()]
        elif not categories:
            categories = []

        # Parse keywords
        keywords = data.get("keywords", "")
        if isinstance(keywords, str):
            keywords = [k.strip() for k in keywords.split(";") if k.strip()]
        elif not keywords:
            keywords = []

        return cls(
            paper_id=data.get("paper_id", ""),
            title=data.get("title", ""),
            authors=authors,
            abstract=data.get("abstract", ""),
            doi=data.get("doi", ""),
            published_date=published,
            pdf_url=data.get("pdf_url", ""),
            url=data.get("url", ""),
            source=data.get("source", ""),
            updated_date=updated,
            categories=categories,
            keywords=keywords,
            citations=int(data.get("citations", 0)),
            references=data.get("references", "").split(";") if data.get("references") else [],
            extra={},
        )
