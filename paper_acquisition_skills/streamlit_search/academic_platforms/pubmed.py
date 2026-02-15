"""PubMed searcher."""
from typing import List
from datetime import datetime
import requests
from ..paper import Paper


class PubMedSearcher:
    """Searcher for PubMed papers."""
    
    BASE_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
    
    def search(self, query: str, max_results: int = 10) -> List[Paper]:
        """Search PubMed for papers."""
        search_url = f"{self.BASE_URL}esearch.fcgi"
        params = {
            'db': 'pubmed',
            'term': query,
            'retmax': max_results,
            'retmode': 'json'
        }
        response = requests.get(search_url, params=params)
        data = response.json()
        ids = data.get('esearchresult', {}).get('idlist', [])
        
        if not ids:
            return []
        
        # Fetch details
        fetch_url = f"{self.BASE_URL}efetch.fcgi"
        fetch_params = {
            'db': 'pubmed',
            'id': ','.join(ids),
            'retmode': 'xml'
        }
        fetch_response = requests.get(fetch_url, params=fetch_params)
        
        # Parse XML response
        papers = []
        from xml.etree import ElementTree as ET
        root = ET.fromstring(fetch_response.content)
        
        for article in root.findall('.//PubmedArticle'):
            try:
                pmid = article.find('.//PMID').text
                title_elem = article.find('.//ArticleTitle')
                title = title_elem.text if title_elem is not None else 'No Title'
                
                abstract_elem = article.find('.//Abstract/AbstractText')
                abstract = abstract_elem.text if abstract_elem is not None else ''
                
                authors = []
                for author in article.findall('.//Author'):
                    last_name = author.find('LastName')
                    fore_name = author.find('ForeName')
                    if last_name is not None:
                        name = f"{fore_name.text if fore_name else ''} {last_name.text}".strip()
                        authors.append(name)
                
                date_elem = article.find('.//PubDate/Year')
                year = int(date_elem.text) if date_elem is not None else datetime.now().year
                published = datetime(year, 1, 1)
                
                doi_elem = article.find('.//ArticleId[@IdType="doi"]')
                doi = doi_elem.text if doi_elem is not None else ''
                
                papers.append(Paper(
                    paper_id=pmid,
                    title=title,
                    authors=authors,
                    abstract=abstract,
                    doi=doi,
                    published_date=published,
                    pdf_url='',
                    url=f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/",
                    source='pubmed'
                ))
            except Exception as e:
                print(f"Error parsing PubMed entry: {e}")
        
        return papers

    def download_pdf(self, paper_id: str, save_path: str) -> str:
        """PubMed does not provide direct PDF downloads."""
        raise NotImplementedError("PubMed does not provide direct PDF downloads")

    def read_paper(self, paper_id: str, save_path: str) -> str:
        """PubMed does not provide direct paper reading."""
        raise NotImplementedError("PubMed does not provide direct paper reading")
