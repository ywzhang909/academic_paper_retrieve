"""Paper Acquisition Skills - Pydantic Schemas."""

from __future__ import annotations

from datetime import datetime
from enum import Enum, StrEnum
from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field


class PaperStatus(StrEnum):
    """Paper processing status."""

    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class Author(BaseModel):
    """Author schema."""

    name: str
    orcid: str | None = None
    affiliation: str | None = None
    email: str | None = None


class PaperBase(BaseModel):
    """Base paper schema."""

    title: str | None = None
    abstract: str | None = None
    doi: str | None = None
    arxiv_id: str | None = None
    pmid: str | None = None
    authors: list[Author] = Field(default_factory=list)
    year: int | None = None
    venue: str | None = None
    keywords: list[str] = Field(default_factory=list)


class PaperCreate(PaperBase):
    """Create paper schema."""

    pass


class PaperUpdate(BaseModel):
    """Update paper schema."""

    title: str | None = None
    abstract: str | None = None
    authors: list[Author] | None = None
    year: int | None = None
    venue: str | None = None
    keywords: list[str] | None = None
    tags: list[str] | None = None


class PaperInDB(PaperBase):
    """Paper in database schema."""

    id: UUID
    status: PaperStatus
    pdf_url: str | None = None
    source_url: str | None = None
    file_path: str | None = None
    full_text: str | None = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class PaperResponse(PaperInDB):
    """Paper response schema."""

    tags: list[dict[str, Any]] = Field(default_factory=list)

    @property
    def authors_list(self) -> list[dict[str, Any]]:
        """Get authors as list, handling None."""
        return self.authors or []

    @property
    def keywords_list(self) -> list[str]:
        """Get keywords as list, handling None."""
        return self.keywords or []


class PaperListResponse(BaseModel):
    """Paper list response."""

    items: list[PaperResponse]
    total: int
    page: int
    page_size: int


class TagBase(BaseModel):
    """Base tag schema."""

    name: str
    color: str | None = None
    description: str | None = None


class TagCreate(TagBase):
    """Create tag schema."""

    pass


class TagUpdate(BaseModel):
    """Update tag schema."""

    name: str | None = None
    color: str | None = None
    description: str | None = None


class TagResponse(TagBase):
    """Tag response schema."""

    id: UUID
    created_at: datetime
    paper_count: int = 0

    class Config:
        from_attributes = True


class CollectionBase(BaseModel):
    """Base collection schema."""

    name: str
    description: str | None = None
    parent_id: UUID | None = None


class CollectionCreate(CollectionBase):
    """Create collection schema."""

    pass


class CollectionUpdate(BaseModel):
    """Update collection schema."""

    name: str | None = None
    description: str | None = None


class CollectionResponse(CollectionBase):
    """Collection response schema."""

    id: UUID
    created_at: datetime
    updated_at: datetime
    paper_count: int = 0

    class Config:
        from_attributes = True


class SearchQuery(BaseModel):
    """Search query schema."""

    q: str = Field(..., description="Search query")
    filters: dict[str, Any] = Field(default_factory=dict)
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=20, ge=1, le=100)
    sort_by: str = Field(default="relevance")
    sort_order: str = Field(default="desc")


class SearchResult(BaseModel):
    """Search result item."""

    paper: PaperResponse
    score: float
    highlights: dict[str, list[str]] | None = None


class SearchResponse(BaseModel):
    """Search response."""

    query: str
    results: list[SearchResult]
    total: int
    page: int
    page_size: int
    processing_time_ms: float


class UploadResponse(BaseModel):
    """Upload response."""

    success: bool
    paper_id: UUID | None = None
    message: str
    error: str | None = None


class WorkflowStep(BaseModel):
    """Workflow step."""

    id: str
    name: str
    status: str  # pending, running, completed, failed
    progress: float = Field(ge=0, le=100)
    message: str | None = None
    started_at: datetime | None = None
    completed_at: datetime | None = None


class WorkflowStatus(BaseModel):
    """Workflow execution status."""

    workflow_id: UUID
    name: str
    status: str
    steps: list[WorkflowStep]
    created_at: datetime
    updated_at: datetime
    result: dict[str, Any] | None = None


# Citation formats
class CitationFormat(str, Enum):
    """Citation format enumeration."""

    BIBTEX = "bibtex"
    RIS = "ris"
    ENDNOTE = "endnote"
    PLAIN = "plain"


# Batch operations
class BatchAction(str, Enum):
    """Batch action enumeration."""

    ADD_TAGS = "add_tags"
    REMOVE_TAGS = "remove_tags"
    ADD_TO_COLLECTION = "add_to_collection"
    REMOVE_FROM_COLLECTION = "remove_from_collection"
    DELETE = "delete"


class BatchOperationRequest(BaseModel):
    """Batch operation request schema."""

    action: BatchAction
    paper_ids: list[UUID]
    tag_ids: list[UUID] | None = None
    collection_id: UUID | None = None


class BatchOperationResponse(BaseModel):
    """Batch operation response schema."""

    success: bool
    processed_count: int
    failed_count: int
    message: str


# Paper recommendations
class PaperRecommendationResponse(BaseModel):
    """Paper recommendation response schema."""

    items: list[PaperResponse]
    total: int
    based_on: str | None = None


# Citation network
class CitationNetworkNode(BaseModel):
    """Citation network node."""

    id: UUID
    title: str
    year: int | None
    citation_count: int = 0


class CitationNetworkEdge(BaseModel):
    """Citation network edge."""

    source: UUID
    target: UUID
    type: str  # "cites" or "cited_by"


class CitationNetworkResponse(BaseModel):
    """Citation network response."""

    nodes: list[CitationNetworkNode]
    edges: list[CitationNetworkEdge]
    depth: int


# Search filters
class SearchFiltersResponse(BaseModel):
    """Search filters response."""

    year_range: list[int]
    venues: list[str]
    document_types: list[str]
    open_access: bool = True


# Integrity check
class IntegrityCheckRequest(BaseModel):
    """Integrity check request."""

    paper_id: UUID | None = None
    text: str | None = None


class IntegrityIssue(BaseModel):
    """Integrity issue."""

    type: str  # "similarity", "anomaly", "concern"
    severity: str  # "low", "medium", "high"
    description: str
    source_paper: str | None = None
    similarity_score: float | None = None


class IntegrityCheckResponse(BaseModel):
    """Integrity check response."""

    success: bool
    issues: list[IntegrityIssue] = []
    summary: str
    processed_at: datetime
