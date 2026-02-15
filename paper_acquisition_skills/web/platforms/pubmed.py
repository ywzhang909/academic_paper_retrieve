"""PubMed search platform adapter."""

import os
from datetime import datetime
from typing import Any

import requests
from xml.etree import ElementTree as ET

from paper_acquisition_skills.web.models import Paper
from paper_acquisition_skills.web.platforms.base import SearchPlatform


class PubMedSearcher(SearchPlatform):
    """PubMed paper search implementation."""

    name = "PubMed"
    icon = "🏥"
    SEARCH_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
    FETCH_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"

    def search(self, query: str, max_results: int = 10, **kwargs: Any) -> list[Paper]:
        """Search PubMed for papers."""
        search_params = {
            "db": "pubmed",
            "term": query,
            "retmax": max_results,
            "retmode": "xml",
        }
        search_response = requests.get(self.SEARCH_URL, params=search_params, timeout=30)
        search_root = ET.fromstring(search_response.content)
        ids = [id_elem.text for id_elem in search_root.findall(".//Id")]

        if not ids:
            return []

        fetch_params = {
            "db": "pubmed",
            "id": ",".join(ids),
            "retmode": "xml",
        }
        fetch_response = requests.get(self.FETCH_URL, params=fetch_params, timeout=30)
        fetch_root = ET.fromstring(fetch_response.content)

        papers = []
        for article in fetch_root.findall(".//PubmedArticle"):
            try:
                pmid = article.find(".//PMID").text
                title = article.find(".//ArticleTitle").text or ""
                authors = [
                    f"{author.find('LastName').text} {author.find('Initials').text}"
                    for author in article.findall(".//Author")
                    if author.find("LastName") is not None
                ]
                abstract_elem = article.find(".//AbstractText")
                abstract = abstract_elem.text if abstract_elem is not None else ""

                pub_date_elem = article.find(".//PubDate/Year")
                pub_date = pub_date_elem.text if pub_date_elem is not None else ""
                published = datetime.strptime(pub_date, "%Y") if pub_date else None

                doi_elem = article.find(".//ELocationID[@EIdType='doi']")
                doi = doi_elem.text if doi_elem is not None else ""

                papers.append(
                    Paper(
                        paper_id=pmid,
                        title=title,
                        authors=authors,
                        abstract=abstract,
                        url=f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/",
                        pdf_url="",
                        published_date=published,
                        updated_date=published,
                        source="pubmed",
                        categories=[],
                        keywords=[],
                        doi=doi,
                    )
                )
            except Exception as e:
                print(f"Error parsing PubMed article: {e}")
        return papers

    def download_pdf(self, paper_id: str, save_path: str = "./downloads") -> str:
        """PubMed does not provide direct PDF downloads."""
        return "PubMed does not provide direct PDF downloads. Please use the DOI to access the publisher's website."

    def read_paper(self, paper_id: str, save_path: str = "./downloads") -> str:
        """PubMed papers cannot be read directly."""
        return "PubMed papers cannot be read directly. Only metadata and abstracts are available."
