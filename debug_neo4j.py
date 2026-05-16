from src.graph.neo4j_client import Neo4jClient
from src.nlp.ner_pipeline import MedicalNER
from src.nlp.embedder import Embedder

def debug():
    print("Connecting to Neo4j...")
    client = Neo4jClient()
    
    print("Testing basic write...")
    client.run("MERGE (n:Disease {id: 'test_id', name: 'Test Disease'})")
    
    count = client.run("MATCH (n:Disease {id: 'test_id'}) RETURN count(n) as count")[0]['count']
    print(f"Test node count: {count}")
    
    print("Testing NER extraction...")
    ner = MedicalNER()
    sample_text = "Metformin treats diabetes mellitus."
    entities = ner.extract(sample_text)
    print(f"Entities extracted: {entities}")
    
    client.close()

if __name__ == "__main__":
    debug()
