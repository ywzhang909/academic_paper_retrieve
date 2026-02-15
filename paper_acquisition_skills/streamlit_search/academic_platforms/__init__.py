"""Academic platforms searchers."""

from .arxiv import ArxivSearcher
from .pubmed import PubMedSearcher
from .biorxiv import BioRxivSearcher
from .medrxiv import MedRxivSearcher
from .google_scholar import GoogleScholarSearcher
from .iacr import IACRSearcher
from .semantic import SemanticSearcher
from .crossref import CrossRefSearcher

__all__ = [
    "ArxivSearcher",
    "PubMedSearcher",
    "BioRxivSearcher",
    "MedRxivSearcher",
    "GoogleScholarSearcher",
    "IACRSearcher",
    "SemanticSearcher",
    "CrossRefSearcher",
]
