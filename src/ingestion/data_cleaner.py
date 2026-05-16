from src.utils.helpers import clean_text, normalise_entity
from src.utils.logger import get_logger

logger = get_logger(__name__)

class DataCleaner:
    """Normalises and deduplicates entities and records."""

    def clean_abstracts(self, records: list[dict]) -> list[dict]:
        """Remove empty abstracts and clean text fields."""
        cleaned = []
        for r in records:
            abstract = clean_text(r.get("abstract", ""))
            if abstract:
                cleaned.append({
                    "pmid": r["pmid"],
                    "title": clean_text(r.get("title", "")),
                    "abstract": abstract,
                    "year": r.get("year", 0)
                })
        logger.info(f"Cleaned {len(cleaned)} abstracts.")
        return cleaned

    def deduplicate_entities(self, entities: list[str]) -> list[str]:
        """Remove near-duplicates using lowercased comparison."""
        seen = set()
        unique = []
        for name in entities:
            norm = normalise_entity(name)
            if norm and norm not in seen:
                seen.add(norm)
                unique.append(name)
        return unique

    def merge_sources(self, pubmed_records, drugbank_records) -> dict:
        """
        Return unified dict keyed by normalised entity name.
        This is a placeholder for more complex logic if multiple sources provide same entities.
        """
        # In this project, we mostly ingest them sequentially into Neo4j.
        return {
            "pubmed": pubmed_records,
            "drugbank": drugbank_records
        }
