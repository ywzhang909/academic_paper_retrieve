"""Test configuration and fixtures for Paper Acquisition Skills."""

from __future__ import annotations

import asyncio
from collections.abc import AsyncGenerator, Generator
from pathlib import Path
from typing import Any
from uuid import UUID, uuid4

import pytest
import pytest_asyncio
from fastapi import FastAPI
from fastapi.testclient import TestClient
from httpx import ASGITransport, AsyncClient
from sqlalchemy import delete, insert
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool

from paper_acquisition_skills.core.config import Settings, get_settings
from paper_acquisition_skills.db.session import get_db
from paper_acquisition_skills.main import app
from paper_acquisition_skills.models.paper import Base, Collection, Paper, PaperTag, Tag
from paper_acquisition_skills.models.schemas import (
    Author,
    CollectionCreate,
    PaperCreate,
    TagCreate,
)


# Test database URL (SQLite for testing - use file-based to share across connections)
import tempfile
TEST_DATABASE_URL = f"sqlite+aiosqlite:///{tempfile.gettempdir()}/pas_test.db"


@pytest.fixture(scope="session")
def event_loop() -> Generator[asyncio.AbstractEventLoop, None, None]:
    """Create an instance of the default event loop for the test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest_asyncio.fixture(scope="session")
async def test_engine():
    """Create a test database engine."""
    engine = create_async_engine(
        TEST_DATABASE_URL,
        echo=False,
        poolclass=NullPool,
    )
    
    # Create all tables
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    
    yield engine
    
    # Clean up - drop all tables and remove database file
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    await engine.dispose()
    
    # Remove the test database file
    import os
    db_file = TEST_DATABASE_URL.replace("sqlite+aiosqlite:///", "")
    if os.path.exists(db_file):
        os.remove(db_file)


@pytest_asyncio.fixture
async def db_session(test_engine) -> AsyncGenerator[AsyncSession, None]:
    """Create a fresh database session for each test."""
    async_session = async_sessionmaker(
        test_engine,
        class_=AsyncSession,
        expire_on_commit=False,
        autocommit=False,
        autoflush=False,
    )
    
    async with async_session() as session:
        # Clean up all tables before each test to ensure isolation
        # Delete in reverse order to respect foreign key constraints
        from paper_acquisition_skills.models.paper import PaperTag, CollectionPaper
        await session.execute(delete(PaperTag))
        await session.execute(delete(CollectionPaper))
        await session.execute(delete(Paper))
        await session.execute(delete(Tag))
        await session.execute(delete(Collection))
        await session.commit()
        
        yield session
        # Rollback any changes
        await session.rollback()


@pytest.fixture
def test_settings() -> Settings:
    """Create test settings."""
    return Settings(
        app_name="PAS Test",
        app_version="0.1.0-test",
        debug=True,
        database_url=TEST_DATABASE_URL,
        meilisearch_url="http://test-meilisearch:7700",
        meilisearch_api_key="test-key",
        redis_url="redis://test-redis:6379",
        upload_dir="./test_uploads",
        secret_key="test-secret-key",
    )


@pytest.fixture
def override_get_db(db_session: AsyncSession):
    """Override the get_db dependency for testing."""
    async def _override_get_db():
        yield db_session
    
    return _override_get_db


@pytest.fixture
def test_app(override_get_db) -> FastAPI:
    """Create a test FastAPI application."""
    app.dependency_overrides[get_db] = override_get_db
    yield app
    app.dependency_overrides.clear()


@pytest.fixture
def client(test_app: FastAPI) -> TestClient:
    """Create a test client."""
    return TestClient(test_app)


@pytest_asyncio.fixture
async def async_client(test_app: FastAPI) -> AsyncGenerator[AsyncClient, None]:
    """Create an async test client."""
    async with AsyncClient(
        transport=ASGITransport(app=test_app),
        base_url="http://test",
    ) as ac:
        yield ac


# Test Data Fixtures

@pytest.fixture
def sample_author() -> Author:
    """Create a sample author."""
    return Author(name="John Doe", orcid="0000-0000-0000-0000")


@pytest.fixture
def sample_paper_create() -> PaperCreate:
    """Create a sample paper creation data."""
    return PaperCreate(
        title="Test Paper Title",
        abstract="This is a test abstract for the paper.",
        doi="10.1234/test.doi",
        arxiv_id="2401.12345",
        authors=[
            Author(name="John Doe", affiliation="Test University"),
            Author(name="Jane Smith", affiliation="Another University"),
        ],
        year=2024,
        venue="Test Journal",
        keywords=["test", "paper", "research"],
    )


@pytest.fixture
def sample_tag_create() -> TagCreate:
    """Create a sample tag creation data."""
    return TagCreate(
        name="Test Tag",
        color="#FF5733",
        description="A test tag description",
    )


@pytest.fixture
def sample_collection_create() -> CollectionCreate:
    """Create a sample collection creation data."""
    return CollectionCreate(
        name="Test Collection",
        description="A test collection for papers",
    )


@pytest_asyncio.fixture
async def db_paper(db_session: AsyncSession) -> Paper:
    """Create a paper in the database."""
    paper = Paper(
        id=uuid4(),
        title="Database Test Paper",
        abstract="This is a test paper stored in the database.",
        doi="10.1234/db.test",
        year=2024,
        venue="Test Journal",
        status="completed",
        authors=[{"name": "Test Author"}],
        keywords=["test", "database"],
    )
    db_session.add(paper)
    await db_session.commit()
    await db_session.refresh(paper)
    return paper


@pytest_asyncio.fixture
async def db_tag(db_session: AsyncSession) -> Tag:
    """Create a tag in the database."""
    tag = Tag(
        id=uuid4(),
        name="Database Test Tag",
        color="#123456",
        description="A tag created in the database",
    )
    db_session.add(tag)
    await db_session.commit()
    await db_session.refresh(tag)
    return tag


@pytest_asyncio.fixture
async def db_collection(db_session: AsyncSession) -> Collection:
    """Create a collection in the database."""
    collection = Collection(
        id=uuid4(),
        name="Database Test Collection",
        description="A collection created in the database",
    )
    db_session.add(collection)
    await db_session.commit()
    await db_session.refresh(collection)
    return collection


@pytest_asyncio.fixture
async def db_paper_with_tag(db_session: AsyncSession, db_paper: Paper, db_tag: Tag) -> Paper:
    """Create a paper with an associated tag."""
    # Use association table directly to avoid lazy loading issues
    from paper_acquisition_skills.models.paper import PaperTag
    association = PaperTag(paper_id=db_paper.id, tag_id=db_tag.id)
    db_session.add(association)
    await db_session.commit()
    return db_paper


@pytest_asyncio.fixture
async def db_paper_in_collection(
    db_session: AsyncSession, db_paper: Paper, db_collection: Collection
) -> Paper:
    """Create a paper in a collection."""
    # Use association table directly to avoid lazy loading issues
    from paper_acquisition_skills.models.paper import CollectionPaper
    association = CollectionPaper(
        paper_id=db_paper.id, 
        collection_id=db_collection.id,
        notes="Test association"
    )
    db_session.add(association)
    await db_session.commit()
    return db_paper


@pytest_asyncio.fixture
async def multiple_papers(db_session: AsyncSession) -> list[Paper]:
    """Create multiple papers for pagination tests."""
    papers = []
    for i in range(25):
        paper = Paper(
            id=uuid4(),
            title=f"Test Paper {i+1}",
            abstract=f"Abstract for paper {i+1}",
            year=2020 + (i % 5),
            venue=f"Journal {i % 3}",
            status="completed" if i % 2 == 0 else "pending",
            authors=[{"name": f"Author {i+1}"}],
            keywords=[f"keyword{i % 4}"],
        )
        db_session.add(paper)
        papers.append(paper)
    
    await db_session.commit()
    for paper in papers:
        await db_session.refresh(paper)
    
    return papers


# PDF Test Files

@pytest.fixture
def sample_pdf_content() -> bytes:
    """Create sample PDF content for testing."""
    # Minimal valid PDF content (header only for testing)
    return b"%PDF-1.4\n1 0 obj\n<<\n/Type /Catalog\n>>\nendobj\nxref\ntrailer\n<<\n/Size 1\n/Root 1 0 R\n>>\nstartxref\n9\n%%EOF"


@pytest.fixture
def test_upload_dir(tmp_path: Path) -> Path:
    """Create a temporary upload directory."""
    upload_dir = tmp_path / "test_uploads"
    upload_dir.mkdir(exist_ok=True)
    return upload_dir


# Mock fixtures

@pytest.fixture
def mock_meilisearch(monkeypatch):
    """Mock Meilisearch client."""
    class MockMeilisearchClient:
        def __init__(self, *args, **kwargs):
            self.indexes = {}
        
        def index(self, name: str):
            if name not in self.indexes:
                self.indexes[name] = MockIndex()
            return self.indexes[name]
    
    class MockIndex:
        def __init__(self):
            self.documents = []
        
        def add_documents(self, docs):
            self.documents.extend(docs)
            return {"taskUid": 1}
        
        def search(self, query, **kwargs):
            return {
                "hits": [],
                "query": query,
                "processingTimeMs": 1,
                "estimatedTotalHits": 0,
            }
    
    # Apply mock
    import meilisearch
    monkeypatch.setattr(meilisearch, "Client", MockMeilisearchClient)
    return MockMeilisearchClient


@pytest.fixture
def mock_redis(monkeypatch):
    """Mock Redis client."""
    class MockRedis:
        def __init__(self, *args, **kwargs):
            self.data = {}
        
        async def get(self, key: str) -> Any:
            return self.data.get(key)
        
        async def set(self, key: str, value: Any, **kwargs):
            self.data[key] = value
        
        async def delete(self, key: str):
            self.data.pop(key, None)
        
        async def ping(self):
            return True
    
    import redis.asyncio as aioredis
    monkeypatch.setattr(aioredis, "Redis", MockRedis)
    return MockRedis


# Helper functions

@pytest.fixture
def any_uuid():
    """Helper to match any UUID in assertions."""
    class AnyUUID:
        def __eq__(self, other):
            try:
                UUID(str(other))
                return True
            except ValueError:
                return False
        
        def __repr__(self):
            return "<Any UUID>"
    
    return AnyUUID()
