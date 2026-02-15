"""Configuration page for Streamlit app."""

import os

import streamlit as st

st.title("⚙️ Settings")

# API Keys section
st.header("API Keys")
st.markdown("Configure API keys for various academic platforms")

# Semantic Scholar API Key
st.subheader("Semantic Scholar")
semantic_key = st.text_input(
    "Semantic Scholar API Key",
    type="password",
    value=os.getenv("SEMANTIC_SCHOLAR_API_KEY", ""),
    help="Get your API key from https://www.semanticscholar.org/api-key",
)
if semantic_key:
    st.success("API key configured")
else:
    st.info("No API key set - using limited anonymous access")

# Download settings
st.divider()
st.header("Download Settings")

download_dir = st.text_input(
    "Default Download Directory",
    value=st.session_state.get("download_dir", "./downloads"),
    help="Directory to save downloaded PDFs",
)

# Save settings to session state
if "download_dir" not in st.session_state:
    st.session_state.download_dir = download_dir

# Apply settings
if st.button("Save Settings", type="primary"):
    # Set environment variable for current session
    if semantic_key:
        os.environ["SEMANTIC_SCHOLAR_API_KEY"] = semantic_key
    st.session_state.download_dir = download_dir
    st.success("Settings saved!")

# About section
st.divider()
st.header("About")

st.markdown("""
**Paper Acquisition Skills (PAS)** - Web Interface

This is a Streamlit-based web interface for searching academic papers from multiple sources.

### Supported Platforms

- **arXiv** - Preprint repository for physics, mathematics, computer science
- **PubMed** - Biomedical literature database
- **bioRxiv** - Preprints in biological sciences
- **medRxiv** - Preprints in medical sciences
- **Semantic Scholar** - AI-powered academic search
- **CrossRef** - DOI registration agency
- **IACR ePrint** - Cryptology preprints

### Usage

1. Select platforms from the sidebar
2. Enter your search query
3. Click Search to find papers
4. View results organized by platform
5. Click links to access papers
""")

# Version info
st.caption(f"Version: 0.1.0")
