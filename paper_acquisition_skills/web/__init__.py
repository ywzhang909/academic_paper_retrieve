"""Paper Acquisition Skills - Web Interface

Streamlit-based web interface for academic paper search and discovery.
"""

__version__ = "0.1.0"

from paper_acquisition_skills.web.engine import SearchEngine
from paper_acquisition_skills.web.models import Paper

__all__ = ["SearchEngine", "Paper"]
