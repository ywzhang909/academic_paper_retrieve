"""medRxiv search platform adapter."""

import os
from datetime import datetime, timedelta
from typing import Any

import requests
from PyPDF2 import PdfReader

from paper_acquisition_skills.web.models import Paper
from paper_acquisition_skills.web.platforms.base import SearchPlatform


class MedRxivSearcher(SearchPlatform):
    """medRxiv paper search implementation."""

    name = "medRxiv"
    icon = "💊"
    BASE_URL = "https://api.biorxiv.org/details/medrxiv"

    def __init__(self) -> None:
        self.session = requests.Session()
        self.session.proxies = {"http": None, "https": None}
        self.timeout = 30
        self.max_retries = 3

    def search(self, query: str, max_results: int = 10, **kwargs: Any) -> list[Paper]:
        """Search medRxiv for papers by category."""
        days = kwargs.get("days", 30)
        end_date = datetime.now().strftime("%Y-%m-%d")
        start_date = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d")

        category = query.lower().replace(" ", "_")

        papers = []
        cursor = 0

        while len(papers) < max_results:
            url = f"{self.BASE_URL}/{start_date}/{end_date}/{cursor}"
            if category:
                url += f"?category={category}"

            tries = 0
            while tries < self.max_retries:
                try:
                    response = self.session.get(url, timeout=self.timeout)
                    response.raise_for_status()
                    data = response.json()
                    collection = data.get("collection", [])

                    for item in collection:
                        if len(papers) >= max_results:
                            break
                        try:
                            date = datetime.strptime(item["date"], "%Y-%m-%d")
                            papers.append(
                                Paper(
                                    paper_id=item["doi"],
                                    title=item["title"],
                                    authors=item["authors"].split("; "),
                                    abstract=item["abstract"],
                                    url=f"https://www.medrxiv.org/content/{item['doi']}v{item.get('version', '1')}",
                                    pdf_url=f"https://www.medrxiv.org/content/{item['doi']}v{item.get('version', '1')}.full.pdf",
                                    published_date=date,
                                    updated_date=date,
                                    source="medrxiv",
                                    categories=[item["category"]],
                                    keywords=[],
                                    doi=item["doi"],
                                )
                            )
                        except Exception as e:
                            print(f"Error parsing medRxiv entry: {e}")

                    if len(collection) < 100:
                        break
                    cursor += 100
                    break
                except requests.RequestException as e:
                    tries += 1
                    if tries == self.max_retries:
                        print(f"Failed to connect to medRxiv API: {e}")
                        break
            break

        return papers[:max_results]

    def download_pdf(self, paper_id: str, save_path: str = "./downloads") -> str:
        """Download PDF from medRxiv."""
        if not paper_id:
            raise ValueError("Invalid paper_id")

        pdf_url = f"https://www.medrxiv.org/content/{paper_id}v1.full.pdf"

        try:
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
            }
            response = self.session.get(pdf_url, timeout=self.timeout, headers=headers)
            response.raise_for_status()

            os.makedirs(save_path, exist_ok=True)
            output_file = os.path.join(save_path, f"{paper_id.replace('/', '_')}.pdf")
            with open(output_file, "wb") as f:
                f.write(response.content)
            return output_file
        except Exception as e:
            return f"Error downloading PDF: {e}"

    def read_paper(self, paper_id: str, save_path: str = "./downloads") -> str:
        """Read and extract text from medRxiv paper PDF."""
        pdf_path = os.path.join(save_path, f"{paper_id.replace('/', '_')}.pdf")
        if not os.path.exists(pdf_path):
            pdf_path = self.download_pdf(paper_id, save_path)

        try:
            reader = PdfReader(pdf_path)
            text = ""
            for page in reader.pages:
                text += page.extract_text() + "\n"
            return text.strip()
        except Exception as e:
            return f"Error reading PDF: {e}"
