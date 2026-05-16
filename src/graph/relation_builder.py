from src.utils.logger import get_logger

logger = get_logger(__name__)

class RelationBuilder:
    """Handles creation and updating of relationships in the knowledge graph."""

    def _create_relation(self, tx, source_label: str, target_label: str, rel_type: str, 
                        source_id: str, target_id: str, pmid: str, confidence: float = 0.7):
        """Generic method to create or update a relationship."""
        query = f"""
        MATCH (s:{source_label} {{id: $source_id}})
        MATCH (t:{target_label} {{id: $target_id}})
        MERGE (s)-[r:{rel_type}]->(t)
        ON CREATE SET 
            r.confidence = $confidence,
            r.sources = [$pmid],
            r.created_at = timestamp()
        ON MATCH SET
            r.confidence = CASE WHEN r.confidence + 0.05 > 1.0 THEN 1.0 ELSE r.confidence + 0.05 END,
            r.sources = CASE
                WHEN NOT $pmid IN r.sources THEN r.sources + [$pmid]
                ELSE r.sources
            END,
            r.updated_at = timestamp()
        """
        tx.run(query, {
            "source_id": source_id,
            "target_id": target_id,
            "pmid": pmid,
            "confidence": confidence
        })

    def drug_treats_disease(self, tx, drug_id: str, disease_id: str, pmid: str, confidence: float = 0.7):
        """Create TREATS relationship between Drug and Disease."""
        self._create_relation(tx, "Drug", "Disease", "TREATS", drug_id, disease_id, pmid, confidence)

    def drug_interacts_drug(self, tx, drug_id_1: str, drug_id_2: str, pmid: str, confidence: float = 0.7):
        """Create INTERACTS_WITH relationship between two Drugs."""
        # Use a more symmetric approach if needed, but here we just create one direction or two.
        # Let's do bidirectional for interactions.
        self._create_relation(tx, "Drug", "Drug", "INTERACTS_WITH", drug_id_1, drug_id_2, pmid, confidence)
        self._create_relation(tx, "Drug", "Drug", "INTERACTS_WITH", drug_id_2, drug_id_1, pmid, confidence)

    def gene_associated_disease(self, tx, gene_id: str, disease_id: str, pmid: str, confidence: float = 0.7):
        """Create ASSOCIATED_WITH relationship between Gene and Disease."""
        self._create_relation(tx, "Gene", "Disease", "ASSOCIATED_WITH", gene_id, disease_id, pmid, confidence)

    def drug_causes_symptom(self, tx, drug_id: str, symptom_id: str, pmid: str, confidence: float = 0.7):
        """Create CAUSES relationship between Drug and Symptom."""
        self._create_relation(tx, "Drug", "Symptom", "CAUSES", drug_id, symptom_id, pmid, confidence)
