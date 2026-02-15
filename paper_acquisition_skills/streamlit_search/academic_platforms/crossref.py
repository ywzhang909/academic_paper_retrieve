"""CrossRef searcher."""
from typing import List, Optional
from datetime import datetime
import requests
from ..paper import Paper


class CrossRefSearcher:
    """Searcher for CrossRef papers."""
    
    BASE_URL = "https://api.crossref.org/works"
    
    def search(self, query: str, max_results: int = 10, **kwargs) -> List[Paper]:
        """Search CrossRef for papers."""
        params = {
            'query': query,
            'rows': max_results
        }
        
        if 'filter' in kwargs:
            params['filter'] = kwargs['filter']
        if 'sort' in kwargs:
            params['sort'] = kwargs['sort']
        if 'order' in kwargs:
            params['order'] = kwargs['order']
            
        headers = {
            'User-Agent': 'AcademicPaperSearch/1.0 (your-email@example.com)'
        }
        
        response = requests.get(self.BASE_URL, params=params, headers=headers)
        data = response.json()
        
        papers = []
        for item in data.get('message', {}).get('items', []):
            try:
                authors = []
                for author in item.get('author', []):
                    name = f"{author.get('given', '')} {author.get('family', '')}".strip()
                    if name:
                        authors.append(name)
                
                # Parse date
                date_parts = item.get('published-print', {}).get('date-parts', [[]])
                if not date_parts or not date_parts[0]:
                    date_parts = item.get('published-online', {}).get('date-parts', [[]])
                
                year = date_parts[0][0] if date_parts and date_parts[0] else datetime.now().year
                published = datetime(year, 1, 1)
                
                papers.append(Paper(
                    paper_id=item.get('DOI', ''),
                    title=item.get('title', ['No Title'])[0] if isinstance(item.get('title'), list) else item.get('title', 'No Title'),
                    authors=authors,
                    abstract=item.get('abstract', ''),
                    doi=item.get('DOI', ''),
                    published_date=published,
                    pdf_url=item.get('link', [{}])[0].get('URL', '') if item.get('link') else '',
                    url=f"https://doi.org/{item.get('DOI', '')}",
                    source='crossref',
                    citations=item.get('is-referenced-by-count', 0)
                ))
            except Exception as e:
                print(f"Error parsing CrossRef entry: {e}")
        
        return papers

    def get_paper_by_doi(self, doi: str) -> Optional[Paper]:
        """Get a paper by its DOI."""
        url = f"{self.BASE_URL}/{doi}"
        headers = {
            'User-Agent': 'AcademicPaperSearch/1.0 (your-email@example.com)'
        }
        
        response = requests.get(url, headers=headers)
        data = response.json()
        item = data.get('message', {})
        
        if not item:
            return None
            
        authors = []
        for author in item.get('author', []):
            name = f"{author.get('given', '')} {author.get('family', '')}".strip()
            if name:
                authors.append(name)
        
        date_parts = item.get('published-print', {}).get('date-parts', [[]])
        if not date_parts or not date_parts[0]:
            date_parts = item.get('published-online', {}).get('date-parts', [[]])
        
        year = date_parts[0][0] if date_parts and date_parts[0] else datetime.now().year
        published = datetime(year, 1, 1)
        
        return Paper(
            paper_id=item.get('DOI', ''),
            title=item.get('title', ['No Title'])[0] if isinstance(item.get('title'), list) else item.get('title', 'No Title'),
            authors=authors,
            abstract=item.get('abstract', ''),
            doi=item.get('DOI', ''),
            published_date=published,
            pdf_url='',
            url=f"https://doi.org/{item.get('DOI', '')}",
            source='crossref',
            citations=item.get('is-referenced-by-count', 0)
        )

    def download_pdf(self, paper_id: str, save_path: str) -> str:
        """CrossRef does not provide direct PDF downloads."""
        raise NotImplementedError("CrossRef does not provide direct PDF downloads")

    def read_paper(self, paper_id: str, save_path: str) -> str:
        """CrossRef does not provide direct paper reading."""
        raise NotImplementedError("CrossRef does not provide direct paper reading")
