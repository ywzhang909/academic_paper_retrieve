"""Main search page for Streamlit app."""

import streamlit as st
from paper_acquisition_skills.web.engine import SearchEngine

# Initialize search engine
if "engine" not in st.session_state:
    st.session_state.engine = SearchEngine()

if "search_results" not in st.session_state:
    st.session_state.search_results = {}

if "current_query" not in st.session_state:
    st.session_state.current_query = ""

# Sidebar with platform selection
with st.sidebar:
    st.title("🔍 Search Platforms")
    
    engine = st.session_state.engine
    platforms = engine.get_available_platforms()
    
    st.subheader("Select Platforms")
    selected_platforms = []
    for key, info in platforms.items():
        if st.checkbox(f"{info['icon']} {info['name']}", value=True, key=f"platform_{key}"):
            selected_platforms.append(key)
    
    if not selected_platforms:
        st.warning("Please select at least one platform")
    
    st.divider()
    
    st.subheader("Settings")
    max_results = st.slider("Max results per platform", 5, 50, 10)
    
    # Platform-specific options
    st.divider()
    st.subheader("Advanced Options")
    
    # Semantic Scholar year filter
    year_filter = None
    if "semantic" in selected_platforms:
        st.caption("Semantic Scholar Options")
        year_filter = st.text_input("Year filter (e.g., 2020, 2015-2023)", placeholder="Optional")
    
    # bioRxiv/medRxiv days filter
    days_filter = 30
    if "biorxiv" in selected_platforms or "medrxiv" in selected_platforms:
        st.caption("bioRxiv/medRxiv Options")
        days_filter = st.slider("Days to search", 7, 365, 30)

# Main content
st.title("📚 Academic Paper Search")
st.markdown("Search academic papers from multiple sources")

# Search input
query = st.text_input(
    "Enter your search query",
    placeholder="e.g., machine learning, neural networks, climate change",
    key="search_input",
    value=st.session_state.current_query,
)

# Search button
if st.button("Search", type="primary", use_container_width=True):
    if query and selected_platforms:
        with st.spinner("Searching..."):
            # Build kwargs
            kwargs = {}
            if year_filter:
                kwargs["year"] = year_filter
            if "biorxiv" in selected_platforms or "medrxiv" in selected_platforms:
                kwargs["days"] = days_filter
            
            # Search
            results = engine.search(query, platforms=selected_platforms, max_results=max_results, **kwargs)
            st.session_state.search_results = results
            st.session_state.current_query = query
            
            # Show results count
            total_papers = sum(len(papers) for papers in results.values())
            st.success(f"Found {total_papers} papers from {len([k for k, v in results.items() if v])} platforms")

# Display results
if st.session_state.search_results:
    st.divider()
    st.subheader(f"Results for: \"{st.session_state.current_query}\"")
    
    tabs = st.tabs([f"{platforms.get(k, {}).get('icon', '')} {k.capitalize()} ({len(v)})" 
                    for k, v in st.session_state.search_results.items() if v])
    
    for idx, (platform_key, papers) in enumerate(st.session_state.search_results.items()):
        if not papers:
            continue
            
        with tabs[idx]:
            for i, paper in enumerate(papers):
                with st.container():
                    col1, col2 = st.columns([4, 1])
                    
                    with col1:
                        st.markdown(f"### {paper.title}")
                        
                        # Authors
                        if paper.authors:
                            st.caption(f"**Authors:** {', '.join(paper.authors[:5])}" + 
                                      (f" and {len(paper.authors) - 5} more" if len(paper.authors) > 5 else ""))
                        
                        # Meta info
                        meta_cols = st.columns(4)
                        with meta_cols[0]:
                            st.caption(f"📅 {paper.published_date.year if paper.published_date else 'N/A'}")
                        with meta_cols[1]:
                            if paper.doi:
                                st.caption(f"📖 DOI: {paper.doi[:20]}..." if len(paper.doi) > 20 else f"📖 DOI: {paper.doi}")
                        with meta_cols[2]:
                            if paper.citations:
                                st.caption(f"📊 Citations: {paper.citations}")
                        with meta_cols[3]:
                            st.caption(f"🏷️ Source: {paper.source}")
                        
                        # Abstract
                        if paper.abstract:
                            with st.expander("Abstract"):
                                st.write(paper.abstract)
                    
                    with col2:
                        # Action buttons
                        if paper.url:
                            st.markdown(f"[🔗 Open]({paper.url})")
                        if paper.pdf_url:
                            st.markdown(f"[📄 PDF]({paper.pdf_url})")
                        if paper.doi:
                            st.markdown(f"[Copy DOI](#)")
                    
                    st.divider()

# Show empty state
elif not st.session_state.current_query:
    st.info("👆 Enter a search query and click Search to find academic papers")
    
    # Show available platforms
    st.subheader("Available Platforms")
    cols = st.columns(3)
    for idx, (key, info) in enumerate(platforms.items()):
        with cols[idx % 3]:
            st.markdown(f"**{info['icon']} {info['name']}**")
