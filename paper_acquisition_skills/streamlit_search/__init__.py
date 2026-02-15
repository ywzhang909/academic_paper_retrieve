"""Paper Acquisition Skills - Streamlit Search Module.

This module provides a Streamlit-based UI for searching academic papers
across multiple academic platforms.

Usage:
    streamlit run paper_acquisition_skills/streamlit_search/app.py
"""

from .paper import Paper
from .academic_platforms import (
    ArxivSearcher,
    PubMedSearcher,
    BioRxivSearcher,
    MedRxivSearcher,
    GoogleScholarSearcher,
    IACRSearcher,
    SemanticSearcher,
    CrossRefSearcher,
)

__all__ = [
    'Paper',
    'ArxivSearcher',
    'PubMedSearcher',
    'BioRxivSearcher',
    'MedRxivSearcher',
    'GoogleScholarSearcher',
    'IACRSearcher',
    'SemanticSearcher',
    'CrossRefSearcher',
]
