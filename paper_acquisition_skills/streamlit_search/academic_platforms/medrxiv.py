"""medRxiv searcher."""
from typing import List
from datetime import datetime
import requests
import os
from ..paper import Paper


class MedRxivSearcher:
    """Searcher for medRxiv papers."""
    
    BASE_URL = "https://api.medrxiv.org/details/"
    
    def search(self, query: str, max_results: int = 10) -> List[Paper]:
        """Search medRxiv for papers."""
        url = f"{self.BASE_URL}medRxiv/0/{max_results}"
        params = {'query': query}
        response = requests.get(url, params=params)
        data = response.json()
        
        papers = []
        for item in data.get('collection', []):
            try:
                published = datetime.strptime(item.get('date', ''), '%Y-%m-%d') if item.get('date') else datetime.now()
                papers.append(Paper(
                    paper_id=item.get('doi', ''),
                    title=item.get('title', 'No Title'),
                    authors=[item.get('authors', '')],
                    abstract=item.get('abstract', ''),
                    doi=item.get('doi', ''),
                    published_date=published,
                    pdf_url=f"https://www.medrxiv.org/content/{item.get('doi', '')}.full.pdf",
                    url=f"https://www.medrxiv.org/content/{item.get('doi', '')}",
                    source='medrxiv'
                ))
            except Exception as e:
                print(f"Error parsing medRxiv entry: {e}")
        
        return papers

    def download_pdf(self, paper_id: str, save_path: str) -> str:
        """Download PDF from medRxiv."""
        pdf_url = f"https://www.medrxiv.org/content/{paper_id}.full.pdf"
        response = requests.get(pdf_url)
        output_file = f"{save_path}/{paper_id.replace('/', '_')}.pdf"
        os.makedirs(save_path, exist_ok=True)
        with open(output_file, 'wb') as f:
            f.write(response.content)
        return output_file

    def read_paper(self, paper_id: str, save_path: str) -> str:
        """Read paper text from PDF."""
        from PyPDF2 import PdfReader
        pdf_path = f"{save_path}/{paper_id.replace('/', '_')}.pdf"
        if not os.path.exists(pdf_path):
            pdf_path = self.download_pdf(paper_id, save_path)
        
        try:
            reader = PdfReader(pdf_path)
            text = ""
            for page in reader.pages:
                text += page.extract_text() + "\n"
            return text.strip()
        except Exception as e:
            print(f"Error reading PDF: {e}")
            return ""
