"""Test script for streamlit_search module."""

from paper_acquisition_skills.streamlit_search import (
    Paper,
    ArxivSearcher,
    PubMedSearcher,
    BioRxivSearcher,
    MedRxivSearcher,
    GoogleScholarSearcher,
    IACRSearcher,
    SemanticSearcher,
    CrossRefSearcher,
)


def test_paper_model():
    """Test Paper dataclass."""
    paper = Paper(
        paper_id="test-123",
        title="Test Paper",
        authors=["Author One", "Author Two"],
        abstract="This is a test abstract.",
        doi="10.1234/test",
        published_date=__import__('datetime').datetime.now(),
        pdf_url="https://example.com/paper.pdf",
        url="https://example.com/paper",
        source="test"
    )
    
    assert paper.paper_id == "test-123"
    assert paper.title == "Test Paper"
    assert len(paper.authors) == 2
    
    # Test to_dict
    paper_dict = paper.to_dict()
    assert 'paper_id' in paper_dict
    assert 'title' in paper_dict
    print("✅ Paper model test passed")


def test_searchers():
    """Test that all searchers can be instantiated."""
    searchers = {
        'arXiv': ArxivSearcher(),
        'PubMed': PubMedSearcher(),
        'bioRxiv': BioRxivSearcher(),
        'medRxiv': MedRxivSearcher(),
        'Google Scholar': GoogleScholarSearcher(),
        'IACR': IACRSearcher(),
        'Semantic Scholar': SemanticSearcher(),
        'CrossRef': CrossRefSearcher(),
    }
    
    for name, searcher in searchers.items():
        assert searcher is not None
        print(f"  ✅ {name} initialized")
    
    print("✅ All searchers initialized successfully")


if __name__ == "__main__":
    print("Testing streamlit_search module...\n")
    test_paper_model()
    print()
    test_searchers()
    print("\n🎉 All tests passed! Module is ready to use.")
    print("\nTo run the Streamlit app:")
    print("  streamlit run paper_acquisition_skills/streamlit_search/app.py")
