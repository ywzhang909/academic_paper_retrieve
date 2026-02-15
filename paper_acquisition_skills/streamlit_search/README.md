# Streamlit Search Module

A Streamlit-based web interface for searching academic papers across multiple platforms.

## Features

- **Multi-Platform Search**: Search across 8 academic platforms simultaneously
  - arXiv
  - PubMed
  - bioRxiv
  - medRxiv
  - Google Scholar
  - IACR ePrint
  - Semantic Scholar
  - CrossRef

- **User-Friendly Interface**: Clean, intuitive Streamlit UI with:
  - Search query input
  - Platform selection
  - Year filtering (where supported)
  - Result limits
  - Configuration management

- **Export Options**: Export results to CSV or JSON formats

- **Paper Downloads**: Download PDFs from supported platforms

## Installation

This module is included in the paper_acquisition_skills package. Make sure you have Streamlit installed:

```bash
uv pip install streamlit pandas
```

## Usage

### Run the Streamlit App

```bash
streamlit run paper_acquisition_skills/streamlit_search/app.py
```

### Access the Web Interface

Open your browser and navigate to: `http://localhost:8501`

### Configuration

The app includes a configuration panel in the sidebar where you can:

- Set default search platforms
- Configure default result limits
- Set download path for PDFs
- Choose theme (light/dark)

Configuration is saved to `~/.pas/streamlit_search_config.json`

## API Usage

You can also use the searchers programmatically:

```python
from paper_acquisition_skills.streamlit_search import ArxivSearcher, SemanticSearcher

# Search arXiv
arxiv = ArxivSearcher()
papers = arxiv.search("machine learning", max_results=10)

for paper in papers:
    print(f"{paper.title} by {', '.join(paper.authors)}")
    print(f"Published: {paper.published_date}")
    print(f"PDF: {paper.pdf_url}")

# Download PDF (if available)
if papers:
    filepath = arxiv.download_pdf(papers[0].paper_id, "./downloads")
    print(f"Downloaded to: {filepath}")

# Read paper text
    text = arxiv.read_paper(papers[0].paper_id, "./downloads")
    print(text[:500])  # First 500 characters
```

## Architecture

```
streamlit_search/
├── __init__.py           # Package initialization
├── app.py               # Main Streamlit application
├── paper.py             # Paper dataclass model
├── academic_platforms/  # Platform-specific searchers
│   ├── __init__.py
│   ├── arxiv.py
│   ├── pubmed.py
│   ├── biorxiv.py
│   ├── medrxiv.py
│   ├── google_scholar.py
│   ├── iacr.py
│   ├── semantic.py
│   └── crossref.py
└── README.md            # This file
```

## Supported Operations

### Search
All platforms support basic search with query strings and result limits.

### Download PDF
Platforms that support PDF downloads:
- arXiv
- bioRxiv
- medRxiv
- IACR ePrint

### Read Paper
Platforms that support PDF text extraction:
- arXiv
- bioRxiv
- medRxiv
- IACR ePrint

## Notes

- Google Scholar scraping may be limited by rate limiting and terms of service
- PubMed and CrossRef are citation databases and don't provide direct PDFs
- Some platforms may have API rate limits
