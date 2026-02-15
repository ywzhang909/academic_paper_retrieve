"""Main entry point for Streamlit app."""

import sys
from pathlib import Path

# Add project root to path for imports
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

import streamlit as st

# Page configuration
st.set_page_config(
    page_title="Paper Acquisition Skills",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
    }
    .stButton > button {
        width: 100%;
    }
</style>
""", unsafe_allow_html=True)

# Title and introduction
st.markdown("# 📚 Paper Acquisition Skills")
st.markdown("Search academic papers from multiple sources")

# Sidebar with navigation info
with st.sidebar:
    st.title("About")
    st.markdown("""
    **PAS Web Interface**
    
    A powerful tool for searching academic papers from:
    
    - arXiv
    - PubMed  
    - bioRxiv
    - medRxiv
    - Semantic Scholar
    - CrossRef
    - IACR ePrint
    
    Use the pages in the main area to navigate:
    - **Search** - Search for papers
    - **Settings** - Configure API keys
    """)
    
    st.divider()
    st.caption("Version 0.1.0")

# Quick start guide
st.markdown("## 🚀 Quick Start")

col1, col2 = st.columns([2, 1])

with col1:
    st.markdown("""
    ### Getting Started
    
    1. Go to the **Search** page from the navigation
    2. Select platforms to search (or search all)
    3. Enter your research query
    4. Browse and access papers
    
    ### Tips
    
    - Use specific keywords for better results
    - Some platforms support year filtering
    - Configure API keys in Settings for higher rate limits
    """)

with col2:
    st.info("💡 **Tip**: Semantic Scholar API key provides higher rate limits. Get one free at semanticscholar.org")

# Show platform cards
st.markdown("### Supported Platforms")

platforms = [
    ("arXiv", "📄", "Physics, Math, CS preprints"),
    ("PubMed", "🏥", "Biomedical literature"),
    ("bioRxiv", "🧬", "Biology preprints"),
    ("medRxiv", "💊", "Medical preprints"),
    ("Semantic Scholar", "🎓", "AI-powered search"),
    ("CrossRef", "📚", "DOI metadata"),
    ("IACR ePrint", "🔐", "Cryptology papers"),
]

cols = st.columns(4)
for idx, (name, icon, desc) in enumerate(platforms):
    with cols[idx % 4]:
        st.markdown(f"**{icon} {name}**")
        st.caption(desc)
