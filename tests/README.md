# Paper Acquisition Skills - Test Suite

## 📁 Test Structure

```
tests/
├── __init__.py
├── conftest.py              # Test fixtures and configuration
├── pytest.ini              # Pytest configuration
├── unit/
│   ├── __init__.py
│   ├── test_core.py        # Core config and exceptions tests
│   ├── test_models.py      # Database model tests
│   ├── test_schemas.py     # Pydantic schema tests
│   ├── test_api_routes.py  # API route tests
│   ├── test_services.py    # PaperService tests
│   └── test_skills.py      # MetadataExtractor tests
└── integration/
    ├── __init__.py
    └── test_integration.py # Integration and E2E tests
```

## 🚀 Running Tests

### Run all tests
```bash
pytest
```

### Run with coverage
```bash
pytest --cov=paper_acquisition_skills --cov-report=html
```

### Run specific test categories
```bash
# Unit tests only
pytest -m unit

# Integration tests only
pytest -m integration

# Exclude slow tests
pytest -m "not slow"
```

### Run specific test files
```bash
pytest tests/unit/test_core.py
pytest tests/unit/test_models.py
pytest tests/integration/test_integration.py
```

### Run with verbose output
```bash
pytest -v
```

## 📝 Test Coverage

### Core Module (`test_core.py`)
- ✅ Settings configuration
- ✅ Environment variable handling
- ✅ All custom exceptions (PASException, ValidationError, NotFoundError, etc.)
- ✅ Exception inheritance and chaining

### Models Module (`test_models.py`)
- ✅ Paper model CRUD operations
- ✅ Tag model operations
- ✅ Collection model operations
- ✅ Paper-Tag associations
- ✅ Collection-Paper associations
- ✅ PaperStatus enum
- ✅ Database queries (pagination, filtering, counting)

### Schemas Module (`test_schemas.py`)
- ✅ All Pydantic schemas (Author, PaperBase, PaperCreate, etc.)
- ✅ Validation rules
- ✅ Edge cases (empty strings, whitespace, invalid formats)
- ✅ Nested validation

### API Routes (`test_api_routes.py`)
- ✅ Root and health endpoints
- ✅ Paper CRUD endpoints
- ✅ Upload endpoints
- ✅ Search endpoints
- ✅ Tag management endpoints
- ✅ Collection management endpoints
- ✅ Input validation
- ✅ Error handling

### Services (`test_services.py`)
- ✅ PaperService.list_papers() with filters
- ✅ PaperService.get_paper()
- ✅ PaperService.update_paper()
- ✅ PaperService.delete_paper()
- ✅ PaperService.upload_pdf()
- ✅ PaperService.search()
- ✅ Tag operations
- ✅ Collection operations
- ✅ Full workflow integration

### Skills (`test_skills.py`)
- ✅ MetadataExtractor initialization
- ✅ DOI extraction (various patterns)
- ✅ Year extraction
- ✅ Abstract extraction
- ✅ Author parsing
- ✅ Keyword parsing
- ✅ PDF metadata extraction
- ✅ Full text extraction
- ✅ Error handling for corrupted PDFs

### Integration (`test_integration.py`)
- ✅ End-to-end paper workflows
- ✅ Batch operations
- ✅ Pagination and filtering
- ✅ Error scenarios
- ✅ Concurrent updates
- ✅ Data consistency
- ✅ Performance tests
- ✅ API contract compliance

## 🔧 Fixtures

### Database Fixtures
- `db_session` - Async database session
- `db_paper` - Sample paper in database
- `db_tag` - Sample tag in database
- `db_collection` - Sample collection in database
- `db_paper_with_tag` - Paper with associated tag
- `db_paper_in_collection` - Paper in collection
- `multiple_papers` - 25 papers for pagination tests

### Test Data Fixtures
- `sample_author` - Sample author schema
- `sample_paper_create` - Sample paper creation data
- `sample_tag_create` - Sample tag creation data
- `sample_collection_create` - Sample collection creation data
- `sample_pdf_content` - Minimal PDF content for testing

### Application Fixtures
- `test_settings` - Test settings
- `test_app` - FastAPI test application
- `async_client` - Async HTTP test client
- `client` - Sync HTTP test client

### Mock Fixtures
- `mock_meilisearch` - Mocked Meilisearch client
- `mock_redis` - Mocked Redis client

## 📊 Test Statistics

Estimated test coverage:
- **Unit Tests**: ~150+ tests
- **Integration Tests**: ~30+ tests
- **Total**: 180+ tests

## 🎯 Key Features Tested

### Core Functionality
1. **Paper Management**: CRUD operations, file upload, metadata extraction
2. **Tag System**: Create, assign, remove tags from papers
3. **Collections**: Organize papers into collections
4. **Search**: Full-text search with filters
5. **API**: All REST endpoints with proper validation

### Edge Cases
- Empty databases
- Invalid UUIDs
- Malformed requests
- Non-existent resources
- Duplicate file uploads
- Concurrent operations

### Error Handling
- 404 responses for missing resources
- 422 validation errors
- PDF processing errors
- Database integrity errors

## 🔍 Debugging Tests

### Show print statements
```bash
pytest -s
```

### Stop on first failure
```bash
pytest -x
```

### Run specific test
```bash
pytest tests/unit/test_core.py::TestSettings::test_default_settings -v
```

### Show local variables on failure
```bash
pytest -l
```

## 📈 Coverage Report

After running tests with coverage:
```bash
# Open HTML report
open htmlcov/index.html  # macOS
xdg-open htmlcov/index.html  # Linux
start htmlcov/index.html  # Windows
```

## 🛠️ Adding New Tests

### Unit Test Template
```python
import pytest

class TestNewFeature:
    """Tests for new feature."""

    @pytest.mark.asyncio
    async def test_feature_does_something(self, db_session):
        """Test that feature does something."""
        # Arrange
        
        # Act
        
        # Assert
```

### Integration Test Template
```python
import pytest

@pytest.mark.asyncio
async def test_end_to_end_workflow(self, async_client):
    """Test complete workflow."""
    # Create resources
    
    # Perform operations
    
    # Verify results
```

## 📝 Notes

- Tests use SQLite in-memory database for speed
- Async tests use `pytest-asyncio` plugin
- Fixtures are scoped appropriately (session, function)
- Mocks are provided for external services (Meilisearch, Redis)
- All tests are isolated and can run independently
