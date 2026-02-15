"""Streamlit Search App - Main Application.

This module provides a Streamlit-based UI for searching academic papers
across multiple academic platforms.
"""

from __future__ import annotations

import streamlit as st
import pandas as pd
import os
import json

from paper_acquisition_skills.streamlit_search.paper import Paper
from paper_acquisition_skills.streamlit_search.academic_platforms import (
    ArxivSearcher,
    PubMedSearcher,
    BioRxivSearcher,
    MedRxivSearcher,
    GoogleScholarSearcher,
    IACRSearcher,
    SemanticSearcher,
    CrossRefSearcher,
)


# Page configuration
st.set_page_config(
    page_title="Academic Paper Search",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)


# Initialize searchers
@st.cache_resource
def get_searchers():
    """Get initialized searcher instances."""
    return {
        'arXiv': ArxivSearcher(),
        'PubMed': PubMedSearcher(),
        'bioRxiv': BioRxivSearcher(),
        'medRxiv': MedRxivSearcher(),
        'Google Scholar': GoogleScholarSearcher(),
        'IACR ePrint': IACRSearcher(),
        'Semantic Scholar': SemanticSearcher(),
        'CrossRef': CrossRefSearcher(),
    }


def load_config():
    """Load configuration from file."""
    config_path = os.path.expanduser("~/.pas/streamlit_search_config.json")
    if os.path.exists(config_path):
        with open(config_path, 'r') as f:
            return json.load(f)
    return {
        'default_platforms': ['arXiv', 'Semantic Scholar'],
        'default_max_results': 10,
        'download_path': './downloads',
        'theme': 'light'
    }


def save_config(config):
    """Save configuration to file."""
    config_path = os.path.expanduser("~/.pas/streamlit_search_config.json")
    os.makedirs(os.path.dirname(config_path), exist_ok=True)
    with open(config_path, 'w') as f:
        json.dump(config, f, indent=2)


def render_sidebar():
    """Render the sidebar with configuration options."""
    with st.sidebar:
        st.title("⚙️ Configuration")
        
        # Load current config
        config = load_config()
        
        st.subheader("Search Settings")
        
        # Default platforms
        platforms = list(get_searchers().keys())
        default_platforms = st.multiselect(
            "Default Platforms",
            platforms,
            default=config.get('default_platforms', ['arXiv'])
        )
        
        # Default max results
        default_max_results = st.slider(
            "Default Max Results",
            min_value=5,
            max_value=100,
            value=config.get('default_max_results', 10),
            step=5
        )
        
        # Download path
        download_path = st.text_input(
            "Download Path",
            value=config.get('download_path', './downloads')
        )
        
        st.subheader("Display Settings")
        
        # Theme
        theme = st.selectbox(
            "Theme",
            ['light', 'dark'],
            index=0 if config.get('theme', 'light') == 'light' else 1
        )
        
        # Save button
        if st.button("💾 Save Configuration"):
            new_config = {
                'default_platforms': default_platforms,
                'default_max_results': default_max_results,
                'download_path': download_path,
                'theme': theme
            }
            save_config(new_config)
            st.success("Configuration saved!")
        
        st.divider()
        
        # About section
        st.subheader("About")
        st.markdown("""
        **Academic Paper Search** is a tool for searching papers
        across multiple academic platforms.
        
        Supported platforms:
        - arXiv
        - PubMed
        - bioRxiv
        - medRxiv
        - Google Scholar
        - IACR ePrint
        - Semantic Scholar
        - CrossRef
        """)
        
        return {
            'default_platforms': default_platforms,
            'default_max_results': default_max_results,
            'download_path': download_path,
            'theme': theme
        }


def render_search_interface(config: dict):
    """Render the main search interface."""
    st.title("📚 Academic Paper Search")
    st.markdown("Search for academic papers across multiple platforms")
    
    # Search query
    query = st.text_input(
        "Search Query",
        placeholder="Enter your search query (e.g., 'machine learning', 'neural networks')...",
        key="search_query"
    )
    
    # Platform selection
    searchers = get_searchers()
    selected_platforms = st.multiselect(
        "Select Platforms",
        list(searchers.keys()),
        default=config.get('default_platforms', ['arXiv'])
    )
    
    # Search options
    col1, col2 = st.columns(2)
    with col1:
        max_results = st.slider(
            "Max Results per Platform",
            min_value=5,
            max_value=50,
            value=config.get('default_max_results', 10)
        )
    with col2:
        year_filter = st.text_input(
            "Year Filter (optional)",
            placeholder="e.g., 2020, 2019-2023"
        )
    
    # Search button
    search_button = st.button("🔍 Search", type="primary", use_container_width=True)
    
    return query, selected_platforms, max_results, year_filter, search_button


def perform_search(
    query: str,
    platforms: list[str],
    max_results: int,
    year_filter: str
) -> dict[str, list[Paper]]:
    """Perform search across selected platforms."""
    searchers = get_searchers()
    results = {}
    
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    for idx, platform in enumerate(platforms):
        status_text.text(f"Searching {platform}...")
        
        try:
            searcher = searchers[platform]
            kwargs = {'max_results': max_results}
            
            # Add year filter if provided and platform supports it
            if year_filter and platform in ['Semantic Scholar']:
                kwargs['year'] = year_filter
            
            papers = searcher.search(query, **kwargs)
            results[platform] = papers
            
        except Exception as e:
            st.error(f"Error searching {platform}: {str(e)}")
            results[platform] = []
        
        progress_bar.progress((idx + 1) / len(platforms))
    
    progress_bar.empty()
    status_text.empty()
    
    return results


def render_results(results: dict[str, list[Paper]], config: dict):
    """Render search results."""
    if not results:
        return
    
    # Summary statistics
    total_papers = sum(len(papers) for papers in results.values())
    
    st.divider()
    st.subheader(f"📊 Results Summary ({total_papers} papers found)")
    
    # Platform statistics
    cols = st.columns(len(results))
    for idx, (platform, papers) in enumerate(results.items()):
        with cols[idx]:
            st.metric(platform, len(papers))
    
    # Detailed results
    st.divider()
    st.subheader("📄 Papers")
    
    for platform, papers in results.items():
        if papers:
            with st.expander(f"**{platform}** ({len(papers)} papers)", expanded=True):
                for paper in papers:
                    render_paper_card(paper, config)


def render_paper_card(paper: Paper, config: dict):
    """Render a single paper card."""
    with st.container():
        col1, col2 = st.columns([4, 1])
        
        with col1:
            st.markdown(f"**{paper.title}**")
            
            # Authors
            if paper.authors:
                authors_str = ", ".join(paper.authors[:5])
                if len(paper.authors) > 5:
                    authors_str += f" et al. ({len(paper.authors)} authors)"
                st.caption(f"👥 {authors_str}")
            
            # Metadata
            meta_parts = []
            if paper.published_date:
                meta_parts.append(f"📅 {paper.published_date.year}")
            if paper.doi:
                meta_parts.append(f"🔗 DOI: {paper.doi}")
            if paper.citations:
                meta_parts.append(f"📈 Citations: {paper.citations}")
            
            if meta_parts:
                st.caption(" | ".join(meta_parts))
            
            # Abstract (truncated)
            if paper.abstract:
                abstract = paper.abstract[:300] + "..." if len(paper.abstract) > 300 else paper.abstract
                st.text(abstract)
        
        with col2:
            # Action buttons
            if paper.pdf_url:
                st.link_button("📄 PDF", paper.pdf_url, use_container_width=True)
            
            if paper.url:
                st.link_button("🌐 View", paper.url, use_container_width=True)
            
            # Download button
            if paper.source in ['arXiv', 'biorxiv', 'medrxiv', 'iacr']:
                if st.button("⬇️ Download", key=f"download_{paper.paper_id}", use_container_width=True):
                    try:
                        searcher = get_searchers()[paper.source]
                        save_path = config.get('download_path', './downloads')
                        os.makedirs(save_path, exist_ok=True)
                        filepath = searcher.download_pdf(paper.paper_id, save_path)
                        st.success(f"Downloaded to {filepath}")
                    except Exception as e:
                        st.error(f"Download failed: {str(e)}")
        
        st.divider()


def export_results(results: dict[str, list[Paper]]):
    """Export results to various formats."""
    st.divider()
    st.subheader("📥 Export Results")
    
    # Flatten results
    all_papers = []
    for platform, papers in results.items():
        for paper in papers:
            paper_dict = paper.to_dict()
            paper_dict['platform'] = platform
            all_papers.append(paper_dict)
    
    if all_papers:
        df = pd.DataFrame(all_papers)
        
        col1, col2 = st.columns(2)
        
        with col1:
            # CSV export
            csv = df.to_csv(index=False)
            st.download_button(
                "📄 Download CSV",
                csv,
                "search_results.csv",
                "text/csv",
                use_container_width=True
            )
        
        with col2:
            # JSON export
            json_str = df.to_json(orient='records', indent=2)
            st.download_button(
                "📄 Download JSON",
                json_str,
                "search_results.json",
                "application/json",
                use_container_width=True
            )


def main():
    """Main application entry point."""
    # Render sidebar
    config = render_sidebar()
    
    # Render search interface
    query, selected_platforms, max_results, year_filter, search_button = render_search_interface(config)
    
    # Perform search
    if search_button and query and selected_platforms:
        with st.spinner("Searching..."):
            results = perform_search(
                query,
                selected_platforms,
                max_results,
                year_filter
            )
        
        # Render results
        render_results(results, config)
        
        # Export options
        export_results(results)
    
    elif search_button and not query:
        st.warning("⚠️ Please enter a search query")
    
    elif search_button and not selected_platforms:
        st.warning("⚠️ Please select at least one platform")


if __name__ == "__main__":
    main()
