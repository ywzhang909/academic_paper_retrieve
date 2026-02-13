# AGENTS.md - Coding Guidelines for Paper Acquisition Skills

> This file guides AI agents working in this repository.

## Project Overview

**Paper Acquisition Skills (PAS)** - An open-source academic paper intelligence processing toolkit.
- **Language**: Python 3.12+
- **Package Manager**: `uv` (recommended) or `pip`
- **Framework**: FastAPI (planned for backend API)

## Build / Test / Lint Commands

### Environment Setup
```bash
# Using uv (recommended)
uv sync                    # Install dependencies
uv pip install -e ".[dev]" # Install with dev dependencies

# Using pip
pip install -e ".[dev]"
```

### Running Tests
```bash
# Run all tests
pytest

# Run specific test file
pytest tests/test_example.py

# Run specific test function
pytest tests/test_example.py::test_function_name

# Run with coverage
pytest --cov=paper_acquisition_skills --cov-report=html
```

### Code Quality
```bash
# Format code
ruff format .

# Lint and auto-fix
ruff check . --fix

# Type checking (when mypy is added)
mypy paper_acquisition_skills
```

### Running the Application
```bash
# Run main module
python -m paper_acquisition_skills

# Or directly
python main.py
```

## Code Style Guidelines

### Python Style
- **Formatter**: Ruff (replaces black/isort)
- **Line Length**: 88 characters (Black-compatible)
- **Quotes**: Double quotes for strings
- **Imports**: Sorted automatically by ruff

### Import Order
```python
# 1. Standard library
import os
from pathlib import Path

# 2. Third-party
import fastapi
from pydantic import BaseModel

# 3. Local/Project
from paper_acquisition_skills.models import Paper
```

### Type Hints
- **Required**: All function parameters and return types
- **Use**: `from __future__ import annotations` for forward references
- **Optional**: Use `| None` instead of `Optional[...]`

```python
from __future__ import annotations

def fetch_paper(doi: str, timeout: int | None = None) -> Paper | None:
    ...
```

### Naming Conventions
| Type | Convention | Example |
|------|------------|---------|
| Modules | `snake_case` | `paper_retriever.py` |
| Classes | `PascalCase` | `PaperRetriever` |
| Functions | `snake_case` | `fetch_metadata()` |
| Constants | `UPPER_SNAKE_CASE` | `MAX_RETRIES` |
| Variables | `snake_case` | `paper_doi` |
| Private | `_leading_underscore` | `_internal_helper()` |

### Error Handling
- Use custom exception classes for domain errors
- Catch specific exceptions, never bare `except:`
- Log exceptions with context before re-raising

```python
class PaperRetrievalError(Exception):
    """Raised when paper retrieval fails."""
    pass

def get_paper(doi: str) -> Paper:
    try:
        response = http_client.get(f"/works/{doi}")
        response.raise_for_status()
    except HTTPError as e:
        logger.error(f"Failed to fetch paper {doi}: {e}")
        raise PaperRetrievalError(f"Could not retrieve paper: {doi}") from e
```

### Documentation
- **Docstrings**: Google style (recommended) or NumPy style
- **Required**: All public modules, classes, methods
- **Inline comments**: Explain "why", not "what"

```python
def calculate_relevance(paper: Paper, query: str) -> float:
    """Calculate relevance score between paper and query.
    
    Uses TF-IDF weighted cosine similarity with title/abstract
    boosting for academic search optimization.
    
    Args:
        paper: The academic paper to score.
        query: The search query string.
        
    Returns:
        Float score between 0.0 and 1.0.
        
    Raises:
        ValueError: If query is empty or paper has no text.
    """
    ...
```

### Async Patterns
- Use `async`/`await` for I/O bound operations (HTTP requests, DB)
- Prefer `httpx` over `requests` for async support
- Use `asyncio.gather()` for concurrent operations

```python
import httpx

async def fetch_multiple_papers(dois: list[str]) -> list[Paper]:
    async with httpx.AsyncClient() as client:
        tasks = [fetch_paper(client, doi) for doi in dois]
        return await asyncio.gather(*tasks)
```

## Project Structure

```
academic_paper_retrieve/
├── paper_acquisition_skills/    # Main package
│   ├── __init__.py
│   ├── models.py               # Pydantic models (Paper, Author, etc.)
│   ├── services/               # Business logic
│   │   ├── __init__.py
│   │   ├── retriever.py        # Paper retrieval logic
│   │   └── metadata.py         # Metadata extraction
│   └── api/                    # FastAPI routes (future)
│       ├── __init__.py
│       └── routes.py
├── tests/                      # Test files
│   ├── __init__.py
│   ├── conftest.py            # pytest fixtures
│   └── test_services/         # Service tests
├── pyproject.toml             # Project configuration
├── .python-version            # Python version (3.12)
└── README.md
```

## Dependencies

### Runtime Dependencies
- `fastapi` - Web framework (planned)
- `pydantic` - Data validation
- `httpx` - Async HTTP client

### Dev Dependencies (to add)
- `pytest` - Testing framework
- `pytest-asyncio` - Async test support
- `pytest-cov` - Coverage reporting
- `ruff` - Linting and formatting
- `mypy` - Type checking

## CI/CD Notes

When GitHub Actions is added:
- Run tests on Python 3.12
- Run ruff format check and lint
- Run mypy type check
- Generate coverage reports

## External References

No Cursor rules (.cursorrules) or Copilot instructions found.
Refer to this AGENTS.md for all coding standards.
