"""Paper Acquisition Skills - Pydantic Schemas.

This module defines all Pydantic models for request/response validation
and data transfer within the PAS application.

Schema Organization:
- Enums: PaperStatus, CitationFormat, BatchAction, RSSFeedType
- Author: Author information
- Paper: Paper-related schemas (PaperCreate, PaperUpdate, PaperResponse, etc.)
- Tag: Tag-related schemas
- Collection: Collection-related schemas  
- Search: Search query and response schemas
- Citation: Citation and citation network schemas
- RSS: RSS feed and entry schemas
- Upload: File upload schemas
- Integrity: Integrity check schemas
"""

from __future__ import annotations

from datetime import datetime
from enum import Enum, StrEnum
from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field, field_validator


class PaperStatus(StrEnum):
    """Paper processing status enum.
    
    Represents the current state of a paper in the processing pipeline:
    - PENDING: Paper uploaded, waiting to be processed
    - PROCESSING: Currently being processed (metadata extraction, etc.)
    - COMPLETED: Successfully processed
    - FAILED: Processing failed
    """

    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class Author(BaseModel):
    """Author schema with validation.
    
    Attributes:
        name: Author's full name (required)
        orcid: ORCID identifier (optional)
        affiliation: Author's institutional affiliation (optional)
        email: Author's email address (optional)
    """

    name: str = Field(..., description="Author's full name")
    orcid: str | None = Field(default=None, description="ORCID identifier")
    affiliation: str | None = Field(default=None, description="Institutional affiliation")
    email: str | None = Field(default=None, description="Email address")

    @field_validator('orcid')
    @classmethod
    def validate_orcid(cls, v: str | None) -> str | None:
        """Validate ORCID format if provided."""
        if v and not v.startswith('0000-'):
            raise ValueError('ORCID must start with "0000-"')
        return v

    @field_validator('email')
    @classmethod
    def validate_email(cls, v: str | None) -> str | None:
        """Validate email format if provided."""
        if v and '@' not in v:
            raise ValueError('Invalid email format')
        return v


class PaperBase(BaseModel):
    """Base paper schema with validation.
    
    This is the base schema for paper-related operations.
    All paper schemas inherit from this class.
    
    Attributes:
        title: Paper title
        abstract: Paper abstract
        doi: Digital Object Identifier
        arxiv_id: arXiv identifier
        pmid: PubMed ID
        authors: List of authors
        year: Publication year
        venue: Publication venue (journal, conference, etc.)
        keywords: List of keywords/tags
    """

    title: str | None = Field(default=None, description="Paper title")
    abstract: str | None = Field(default=None, description="Paper abstract")
    doi: str | None = Field(default=None, description="Digital Object Identifier")
    arxiv_id: str | None = Field(default=None, description="arXiv identifier")
    pmid: str | None = Field(default=None, description="PubMed ID")
    authors: list[Author] = Field(default_factory=list, description="List of authors")
    year: int | None = Field(default=None, ge=1900, le=2100, description="Publication year")
    venue: str | None = Field(default=None, description="Publication venue")
    keywords: list[str] = Field(default_factory=list, description="Keywords/tags")

    @field_validator('doi')
    @classmethod
    def validate_doi(cls, v: str | None) -> str | None:
        """Validate DOI format if provided."""
        if v and not v.startswith(('10.', 'http')):
            # Allow DOIs starting with 10. (standard DOI prefix) or URLs
            if not v.startswith('http'):
                raise ValueError('DOI must start with "10." or be a URL')
        return v

    @field_validator('year')
    @classmethod
    def validate_year(cls, v: int | None) -> int | None:
        """Validate publication year."""
        if v:
            current_year = datetime.now().year
            if v > current_year + 1:
                raise ValueError(f'Year cannot be more than {current_year + 1}')
        return v


class PaperCreate(PaperBase):
    """Create paper schema."""

    pass


class PaperUpdate(BaseModel):
    """Update paper schema.
    
    All fields are optional to allow partial updates.
    Use None to indicate "don't change this field".
    """

    title: str | None = Field(default=None, description="Paper title")
    abstract: str | None = Field(default=None, description="Paper abstract")
    authors: list[Author] | None = Field(default=None, description="List of authors")
    year: int | None = Field(default=None, ge=1900, le=2100, description="Publication year")
    venue: str | None = Field(default=None, description="Publication venue")
    keywords: list[str] | None = Field(default=None, description="Keywords/tags")
    notes: str | None = Field(default=None, description="User notes")


class PaperInDB(PaperBase):
    """Paper in database schema.
    
    This schema represents a paper as stored in the database,
    including all system-managed fields like ID, timestamps, and status.
    """

    id: UUID = Field(..., description="Unique identifier")
    status: PaperStatus = Field(default=PaperStatus.PENDING, description="Processing status")
    pdf_url: str | None = Field(default=None, description="URL to PDF")
    source_url: str | None = Field(default=None, description="Original source URL")
    file_path: str | None = Field(default=None, description="Local file path")
    full_text: str | None = Field(default=None, description="Extracted full text")
    notes: str | None = Field(default=None, description="User notes")
    created_at: datetime = Field(default_factory=datetime.utcnow, description="Creation timestamp")
    updated_at: datetime = Field(default_factory=datetime.utcnow, description="Last update timestamp")

    class Config:
        from_attributes = True


class PaperResponse(PaperInDB):
    """Paper response schema for API clients.
    
    This is the main schema returned to clients. It includes
    computed properties for convenience.
    """

    tags: list[dict[str, Any]] = Field(default_factory=list, description="Associated tags")

    @property
    def authors_list(self) -> list[dict[str, Any]]:
        """Get authors as list of dicts for serialization."""
        return [author.model_dump() for author in (self.authors or [])]

    @property
    def keywords_list(self) -> list[str]:
        """Get keywords as list, handling None."""
        return self.keywords or []


class PaperListResponse(BaseModel):
    """Paginated paper list response.
    
    Used when returning lists of papers with pagination metadata.
    """

    items: list[PaperResponse] = Field(..., description="List of papers")
    total: int = Field(..., description="Total number of papers")
    page: int = Field(..., ge=1, description="Current page number")
    page_size: int = Field(..., ge=1, description="Items per page")


class TagBase(BaseModel):
    """Base tag schema.
    
    Tags are used to categorize and organize papers.
    """

    name: str = Field(..., min_length=1, max_length=100, description="Tag name")
    color: str | None = Field(default=None, description="Hex color code (e.g., #FF5733)")
    description: str | None = Field(default=None, max_length=500, description="Tag description")

    @field_validator('color')
    @classmethod
    def validate_color(cls, v: str | None) -> str | None:
        """Validate hex color format."""
        if v and not v.startswith('#'):
            raise ValueError('Color must be a hex code starting with #')
        if v and len(v) not in (4, 7):
            raise ValueError('Color must be 3 or 6 hex digits (e.g., #FFF or #FFFFFF)')
        return v


class TagCreate(TagBase):
    """Create tag request schema."""

    pass


class TagUpdate(BaseModel):
    """Update tag request schema.
    
    All fields are optional for partial updates.
    """

    name: str | None = Field(default=None, min_length=1, max_length=100)
    color: str | None = Field(default=None, description="Hex color code")
    description: str | None = Field(default=None, max_length=500)


class TagResponse(TagBase):
    """Tag response schema."""

    id: UUID = Field(..., description="Unique identifier")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    paper_count: int = Field(default=0, description="Number of papers with this tag")

    class Config:
        from_attributes = True


class CollectionBase(BaseModel):
    """Base collection schema.
    
    Collections (also called folders/projects) organize papers into groups.
    """

    name: str = Field(..., min_length=1, max_length=200, description="Collection name")
    description: str | None = Field(default=None, max_length=1000)
    parent_id: UUID | None = Field(default=None, description="Parent collection ID for nesting")


class CollectionCreate(CollectionBase):
    """Create collection request schema."""

    pass


class CollectionUpdate(BaseModel):
    """Update collection request schema.
    
    All fields are optional for partial updates.
    """

    name: str | None = Field(default=None, min_length=1, max_length=200)
    description: str | None = Field(default=None, max_length=1000)


class CollectionResponse(CollectionBase):
    """Collection response schema."""

    id: UUID = Field(..., description="Unique identifier")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    paper_count: int = Field(default=0, description="Number of papers in collection")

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


# ============================================================
# RSS Feed Schemas
# ============================================================


class RSSFeedBase(BaseModel):
    """Base RSS feed schema."""

    name: str
    url: str
    feed_type: str | None = "journal"
    venue: str | None = None
    description: str | None = None
    fetch_interval_minutes: int | None = 60


class RSSFeedCreate(RSSFeedBase):
    """Create RSS feed schema."""

    pass


class RSSFeedUpdate(BaseModel):
    """Update RSS feed schema."""

    name: str | None = None
    url: str | None = None
    feed_type: str | None = None
    venue: str | None = None
    description: str | None = None
    is_active: bool | None = None
    fetch_interval_minutes: int | None = None


class RSSFeedResponse(RSSFeedBase):
    """RSS feed response schema."""

    id: UUID
    is_active: bool
    last_fetched_at: datetime | None = None
    created_at: datetime
    updated_at: datetime
    entry_count: int = 0
    unread_count: int = 0

    class Config:
        from_attributes = True


class RSSEntryBase(BaseModel):
    """Base RSS entry schema."""

    title: str
    link: str | None = None
    description: str | None = None
    author: str | None = None
    published: datetime | None = None
    doi: str | None = None
    arxiv_id: str | None = None


class RSSEntryResponse(RSSEntryBase):
    """RSS entry response schema."""

    id: UUID
    feed_id: UUID
    guid: str | None = None
    content: str | None = None
    updated: datetime | None = None
    is_read: bool
    is_saved: bool
    paper_id: UUID | None = None
    created_at: datetime

    class Config:
        from_attributes = True


class RSSEntryListResponse(BaseModel):
    """RSS entry list response."""

    items: list[RSSEntryResponse]
    total: int
    page: int
    page_size: int
    feed_id: UUID | None = None


class RSSFeedEntriesResponse(BaseModel):
    """RSS feed with entries response."""

    feed: RSSFeedResponse
    entries: list[RSSEntryResponse]
    total_entries: int


class RSSFetchResult(BaseModel):
    """RSS feed fetch result."""

    feed_id: UUID
    new_entries: int
    updated_entries: int
    errors: list[str] = []


class RSSPresetCategory(BaseModel):
    """RSS preset category."""

    name: str
    feeds: list[dict[str, str]]
