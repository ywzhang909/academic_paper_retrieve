"""Semantic Scholar searcher."""
from typing import List, Optional
from datetime import datetime
import requests
from ..paper import Paper


class SemanticSearcher:
    """Searcher for Semantic Scholar papers."""
    
    BASE_URL = "https://api.semanticscholar.org/graph/v1/"
    
    def search(self, query: str, max_results: int = 10, year: Optional[str] = None) -> List[Paper]:
        """Search Semantic Scholar for papers."""
        url = f"{self.BASE_URL}paper/search"
        params = {
            'query': query,
            'limit': max_results,
            'fields': 'title,authors,year,abstract,doi,openAccessPdf,citationCount'
        }
        if year:
            params['year'] = year
            
        response = requests.get(url, params=params)
        data = response.json()
        
        papers = []
        for item in data.get('data', []):
            try:
                authors = [a.get('name', '') for a in item.get('authors', [])]
                year_val = item.get('year', datetime.now().year)
                published = datetime(year_val, 1, 1) if year_val else datetime.now()
                
                pdf_url = ''
                if item.get('openAccessPdf'):
                    pdf_url = item['openAccessPdf'].get('url', '')
                
                papers.append(Paper(
                    paper_id=item.get('paperId', ''),
                    title=item.get('title', 'No Title'),
                    authors=authors,
                    abstract=item.get('abstract', ''),
                    doi=item.get('doi', ''),
                    published_date=published,
                    pdf_url=pdf_url,
                    url=f"https://www.semanticscholar.org/paper/{item.get('paperId', '')}",
                    source='semantic_scholar',
                    citations=item.get('citationCount', 0)
                ))
            except Exception as e:
                print(f"Error parsing Semantic Scholar entry: {e}")
        
        return papers

    def download_pdf(self, paper_id: str, save_path: str) -> str:
        """Semantic Scholar paper_id can be in various formats."""
        raise NotImplementedError("Use the pdf_url from search results to download")

    def read_paper(self, paper_id: str, save_path: str) -> str:
        """Not implemented for Semantic Scholar."""
        raise NotImplementedError("Not implemented for Semantic Scholar")
