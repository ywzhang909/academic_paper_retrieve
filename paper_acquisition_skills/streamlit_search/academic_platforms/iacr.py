"""IACR ePrint searcher."""
from typing import List
from datetime import datetime
import requests
import os
from ..paper import Paper


class IACRSearcher:
    """Searcher for IACR ePrint papers."""
    
    BASE_URL = "https://eprint.iacr.org/"
    
    def search(self, query: str, max_results: int = 10, fetch_details: bool = True) -> List[Paper]:
        """Search IACR ePrint for papers."""
        search_url = f"{self.BASE_URL}search"
        params = {
            'query': query,
            'max': max_results
        }
        
        try:
            response = requests.get(search_url, params=params)
            # Parse results - would require HTML parsing
            # This is a simplified placeholder
            return []
        except Exception as e:
            print(f"Error searching IACR: {e}")
            return []

    def download_pdf(self, paper_id: str, save_path: str) -> str:
        """Download PDF from IACR ePrint."""
        pdf_url = f"{self.BASE_URL}{paper_id}.pdf"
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
