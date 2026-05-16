import json
import time
from Bio import Entrez
from config.settings import ENTREZ_EMAIL
from src.utils.logger import get_logger

logger = get_logger(__name__)

class PubMedFetcher:
    """Fetches biomedical abstracts from PubMed via the Entrez API."""

    def __init__(self):
        """Configure Entrez with email."""
        Entrez.email = ENTREZ_EMAIL
        logger.info(f"Entrez configured with email: {ENTREZ_EMAIL}")

    def search(self, term: str, max_results: int = 500) -> list[str]:
        """Search PubMed for a term and return a list of PMIDs."""
        logger.info(f"Searching PubMed for: {term}")
        handle = Entrez.esearch(db="pubmed", term=term, retmax=max_results)
        record = Entrez.read(handle)
        handle.close()
        pmids = record["IdList"]
        logger.info(f"Found {len(pmids)} PMIDs.")
        return pmids

    def fetch_abstracts(self, pmids: list[str]) -> list[dict]:
        """Fetch abstracts and metadata for a list of PMIDs."""
        if not pmids:
            return []
        
        logger.info(f"Fetching details for {len(pmids)} PMIDs...")
        abstracts = []
        
        # Batch fetching to be efficient and respect rate limits
        batch_size = 50
        for i in range(0, len(pmids), batch_size):
            batch_ids = pmids[i : i + batch_size]
            try:
                handle = Entrez.efetch(db="pubmed", id=",".join(batch_ids), rettype="xml", retmode="text")
                records = Entrez.read(handle)
                handle.close()

                for article in records.get("PubmedArticle", []):
                    try:
                        medline = article["MedlineCitation"]
                        pmid = str(medline["PMID"])
                        article_data = medline["Article"]
                        title = article_data.get("ArticleTitle", "")
                        abstract_text = ""
                        if "Abstract" in article_data:
                            abstract_text = " ".join(article_data["Abstract"]["AbstractText"])
                        
                        year = article_data.get("Journal", {}).get("JournalIssue", {}).get("PubDate", {}).get("Year", "0")
                        
                        abstracts.append({
                            "pmid": pmid,
                            "title": title,
                            "abstract": abstract_text,
                            "year": int(year) if year.isdigit() else 0
                        })
                    except Exception as e:
                        logger.warning(f"Error parsing article record: {e}")
                
                # Rate limiting (max 3 requests/second)
                time.sleep(0.34)
            except Exception as e:
                logger.error(f"Error fetching batch starting at {i}: {e}")
                time.sleep(1) # Wait a bit longer on error
                
        logger.info(f"Successfully fetched {len(abstracts)} abstracts.")
        return abstracts

    def fetch_and_save(self, term: str, max_results: int, output_path: str):
        """Search, fetch, and save abstracts as JSON."""
        pmids = self.search(term, max_results)
        abstracts = self.fetch_abstracts(pmids)
        with open(output_path, "w") as f:
            json.dump(abstracts, f, indent=4)
        logger.info(f"Saved abstracts to {output_path}")
        return abstracts
