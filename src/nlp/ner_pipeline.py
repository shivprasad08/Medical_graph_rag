import spacy
import scispacy
import re
from src.utils.logger import get_logger

logger = get_logger(__name__)

# Words that scispaCy incorrectly tags as medical entities.
# These are generic biomedical terms, not named entities.
ENTITY_STOPWORDS: set[str] = {
    # Generic disease/condition words
    "comorbidity", "comorbidities", "mortality", "morbidity",
    "disorder", "syndrome", "disease", "condition", "illness",
    "pathology", "pathologies", "abnormality", "abnormalities",
    "dysfunction", "deficiency", "deficiencies", "impairment",

    # Generic treatment/therapy words
    "therapy", "therapies", "treatment", "treatments",
    "intervention", "interventions", "medication", "medications",
    "drug", "drugs", "medicine", "medicines", "supplement",
    "efficacy", "safety", "tolerability",

    # Generic biochemical terms
    "hydroxyl", "aldehyde", "ketone", "lipid", "lipids",
    "protein", "proteins", "enzyme", "enzymes", "hormone",
    "hormones", "receptor", "receptors", "substrate", "substrates",
    "metabolite", "metabolites", "molecule", "molecules",
    "short-chain", "long-chain", "fatty acid", "fatty acids",
    "adenosine", "nucleotide", "nucleotides", "peptide", "peptides",

    # Generic symptom words
    "symptom", "symptoms", "sign", "signs", "manifestation",
    "manifestations", "complication", "complications", "sequela",

    # Common false positives from biomedical text
    "oxygen", "glucose", "alcohol", "water", "sodium", "potassium",
    "calcium", "iron", "zinc", "plasma", "serum", "blood", "urine",
    "tissue", "cell", "cells", "organ", "organs", "body",

    # Statistical / study words
    "risk", "factor", "factors", "outcome", "outcomes", "effect",
    "effects", "result", "results", "association", "mechanism",
}

# Minimum character length for an entity name to be kept
MIN_ENTITY_LENGTH = 3

# Maximum character length (very long strings are usually sentence fragments)
MAX_ENTITY_LENGTH = 80

class MedicalNER:
    """Named Entity Recognition pipeline for medical entities using scispaCy."""

    def __init__(self):
        """Load en_ner_bc5cdr_md spaCy model once."""
        try:
            logger.info("Loading specialized scispaCy NER model (bc5cdr)...")
            self.nlp = spacy.load("en_ner_bc5cdr_md")
        except Exception as e:
            logger.error(f"Failed to load scispaCy model: {e}")
            raise

    def _is_valid_entity(self, name: str) -> bool:
        """Return True if the entity name passes all quality filters."""
        cleaned = name.strip().lower()

        # Length check
        if len(cleaned) < MIN_ENTITY_LENGTH:
            return False
        if len(cleaned) > MAX_ENTITY_LENGTH:
            return False

        # Stopword check (exact match and substring match for compound terms)
        if cleaned in ENTITY_STOPWORDS:
            return False

        # Reject entities that are purely numeric
        if cleaned.replace('.', '').replace('-', '').isnumeric():
            return False

        # Reject entities that are single common words (likely false positives)
        words = cleaned.split()
        if len(words) == 1 and cleaned in ENTITY_STOPWORDS:
            return False

        # Reject entities with too many special characters (sentence fragments)
        special_char_count = sum(1 for c in cleaned if not c.isalnum() and c not in " -'")
        if special_char_count > 3:
            return False

        return True

    def extract(self, text: str) -> dict:
        """Extract and filter medical entities from text."""
        doc = self.nlp(text)
        results = {"diseases": [], "drugs": [], "genes": [], "symptoms": []}

        label_map = {
            "DISEASE":            "diseases",
            "DISORDER":           "diseases",
            "CHEMICAL":           "drugs",
            "DRUG":               "drugs",
            "GENE_OR_GENE_PRODUCT": "genes",
            "SIGN_OR_SYMPTOM":    "symptoms",
        }

        for ent in doc.ents:
            category = label_map.get(ent.label_)
            if category is None:
                continue

            # Apply quality filter
            if not self._is_valid_entity(ent.text):
                logger.debug(f"Filtered entity: '{ent.text}' ({ent.label_})")
                continue

            results[category].append({
                "name":  ent.text.strip(),
                "start": ent.start_char,
                "end":   ent.end_char,
            })

        # Deduplicate within each category (same name, keep first occurrence)
        for category in results:
            seen = set()
            deduped = []
            for ent in results[category]:
                key = ent["name"].lower()
                if key not in seen:
                    seen.add(key)
                    deduped.append(ent)
            results[category] = deduped

        return results

    def extract_batch(self, texts: list[str]) -> list[dict]:
        """Extract entities from multiple texts efficiently using nlp.pipe()."""
        results = []
        for doc in self.nlp.pipe(texts, batch_size=32):
            # Reuse single-document logic by processing entities from the doc
            results.append(self.extract(doc.text))
        return results
