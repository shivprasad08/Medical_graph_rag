import sys
import os
import argparse
from tqdm import tqdm
# Add the project root to sys.path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.ingestion.drugbank_parser import DrugBankParser
from src.nlp.embedder import Embedder
from src.graph.neo4j_client import Neo4jClient
from src.graph.entity_builder import EntityBuilder
from src.graph.relation_builder import RelationBuilder
from src.utils.logger import get_logger
from src.utils.helpers import normalise_entity

logger = get_logger(__name__)

def main():
    parser = argparse.ArgumentParser(description="Ingest DrugBank XML into Neo4j")
    parser.add_argument("--xml-path", type=str, required=True, help="Path to DrugBank XML file")
    args = parser.parse_args()

    logger.info(f"Starting DrugBank ingestion from {args.xml_path}...")
    
    # Initialize components
    db_parser = DrugBankParser()
    embedder = Embedder()
    eb = EntityBuilder()
    rb = RelationBuilder()
    
    # 1. Parse XML
    drugs = db_parser.parse(args.xml_path)
    
    if not drugs:
        logger.warning("No drug records found.")
        return

    # 2. Process each drug record
    with Neo4jClient() as client:
        with client.driver.session() as session:
            for drug in tqdm(drugs, desc="Ingesting DrugBank"):
                drug_name = drug["name"]
                drug_id = normalise_entity(drug_name)
                
                # Upsert Drug Node
                embedding = embedder.embed(drug_name)
                session.execute_write(eb.upsert_drug, drug_name, embedding)
                
                # Build Relations
                def create_relations(tx):
                    # Interactions
                    for interaction in drug["interactions"]:
                        target_drug_name = interaction["drug"]
                        target_drug_id = normalise_entity(target_drug_name)
                        # We must ensure the target drug node exists too
                        eb.upsert_drug(tx, target_drug_name) 
                        rb.drug_interacts_drug(tx, drug_id, target_drug_id, "DrugBank", confidence=0.9)
                    
                    # Gene targets
                    for target in drug["targets"]:
                        gene_name = target["gene"]
                        gene_id = normalise_entity(gene_name)
                        eb.upsert_gene(tx, gene_name)
                        # Here we could add a specific RELATIONSHIP for TARGETS, 
                        # but prompt suggested ASSOCIATED_WITH or similar.
                        # We'll use a generic association if not specified.
                        tx.run("""
                        MATCH (d:Drug {id: $drug_id})
                        MATCH (g:Gene {id: $gene_id})
                        MERGE (d)-[r:TARGETS]->(g)
                        SET r.confidence = 0.95, r.source = 'DrugBank'
                        """, {"drug_id": drug_id, "gene_id": gene_id})

                session.execute_write(create_relations)

    logger.info("DrugBank ingestion pipeline complete.")

if __name__ == "__main__":
    main()
