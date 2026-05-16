import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import argparse
from config.settings import PUBMED_SEARCH_TERM, PUBMED_MAX_RESULTS
from src.ingestion.pubmed_fetcher import PubMedFetcher
from src.nlp.ner_pipeline import MedicalNER
from src.nlp.embedder import Embedder
from src.graph.neo4j_client import Neo4jClient
from src.graph.entity_builder import EntityBuilder
from src.graph.relation_builder import RelationBuilder
from src.utils.helpers import normalise_entity
from src.utils.logger import get_logger
from tqdm import tqdm

logger = get_logger(__name__)

def parse_args():
    parser = argparse.ArgumentParser(
        description="Ingest PubMed abstracts into the Medical Knowledge Graph"
    )
    parser.add_argument(
        '--term',
        type=str,
        default=PUBMED_SEARCH_TERM,
        help='PubMed search term (overrides PUBMED_SEARCH_TERM in .env)'
    )
    parser.add_argument(
        '--max',
        type=int,
        default=PUBMED_MAX_RESULTS,
        help='Maximum number of abstracts to fetch (overrides PUBMED_MAX_RESULTS in .env)'
    )
    return parser.parse_args()

def main():
    args = parse_args()
    logger.info(f"Starting ingestion: term='{args.term}', max={args.max}")

    fetcher       = PubMedFetcher()
    ner           = MedicalNER()
    embedder      = Embedder()
    client        = Neo4jClient()
    entity_builder   = EntityBuilder()
    relation_builder = RelationBuilder()

    abstracts = fetcher.fetch_abstracts(fetcher.search(args.term, args.max))
    logger.info(f"Fetched {len(abstracts)} abstracts for term: '{args.term}'")

    nodes_created = 0
    rels_created  = 0

    for abstract in tqdm(abstracts, desc=f"Ingesting: {args.term[:40]}"):
        try:
            # We need title and abstract concatenated just like before
            text = abstract.get("title", "") + " " + abstract.get("abstract", "")
            entities = ner.extract(text)

            drugs    = [e["name"] for e in entities["drugs"]]
            diseases = [e["name"] for e in entities["diseases"]]
            genes    = [e["name"] for e in entities["genes"]]
            symptoms = [e["name"] for e in entities["symptoms"]]

            # We use driver.session().execute_write directly, not `session.execute_write(upsert_all)`
            # since `EntityBuilder` doesn't have `upsert_all` based on my previous checks.
            # I will use the old logic for EntityBuilder and RelationBuilder which passed `tx`.
            
            def ingest_tx(tx):
                nonlocal nodes_created, rels_created
                # Upsert Entities
                for d in diseases:
                    entity_builder.upsert_disease(tx, d, embedder.embed(d))
                for d in drugs:
                    entity_builder.upsert_drug(tx, d, embedder.embed(d))
                for g in genes:
                    entity_builder.upsert_gene(tx, g)
                for s in symptoms:
                    entity_builder.upsert_symptom(tx, s)
                    
                nodes_created += len(drugs) + len(diseases) + len(genes) + len(symptoms)

                pmid = abstract["pmid"]

                for drug in drugs:
                    for disease in diseases:
                        relation_builder.drug_treats_disease(tx, normalise_entity(drug), normalise_entity(disease), pmid)
                        rels_created += 1

                for drug in drugs:
                    for symptom in symptoms:
                        relation_builder.drug_causes_symptom(tx, normalise_entity(drug), normalise_entity(symptom), pmid)
                        rels_created += 1

                for gene in genes:
                    for disease in diseases:
                        relation_builder.gene_associated_disease(tx, normalise_entity(gene), normalise_entity(disease), pmid)
                        rels_created += 1

                for i, drug1 in enumerate(drugs):
                    for drug2 in drugs[i+1:]:
                        relation_builder.drug_interacts_drug(tx, normalise_entity(drug1), normalise_entity(drug2), pmid)
                        rels_created += 1

            with client.driver.session() as session:
                session.execute_write(ingest_tx)

        except Exception as e:
            logger.warning(f"Failed to process PMID {abstract.get('pmid', 'unknown')}: {e}")
            continue

    client.close()
    logger.info(f"Done. Nodes touched: {nodes_created} | Relationships created: {rels_created}")
    print(f"\n✓ Ingestion complete for '{args.term}'")
    print(f"  Abstracts processed : {len(abstracts)}")
    print(f"  Nodes touched       : {nodes_created}")
    print(f"  Relationships added : {rels_created}")

if __name__ == "__main__":
    main()
