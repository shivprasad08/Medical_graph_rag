import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.graph.neo4j_client import Neo4jClient

queries = [
    """
    MATCH ()-[r]->()
    WHERE r.confidence > 1.0
    SET r.confidence = 1.0
    """,
    """
    MATCH (a)-[r:TREATS]->(b)
    WHERE NOT (a:Drug AND b:Disease)
    DELETE r
    """,
    """
    MATCH (a)-[r:CAUSES]->(b)
    WHERE NOT (a:Drug AND b:Symptom)
    DELETE r
    """,
    """
    MATCH (a)-[r:ASSOCIATED_WITH]->(b)
    WHERE NOT (a:Gene AND b:Disease)
    DELETE r
    """,
    """
    MATCH (a)-[r:INTERACTS_WITH]->(b)
    WHERE NOT (a:Drug AND b:Drug)
    DELETE r
    """,
    """
    MATCH (d:Disease)
    WHERE toLower(d.name) IN [
      'comorbidity', 'comorbidities', 'mortality', 'morbidity',
      'disorder', 'syndrome', 'disease', 'condition', 'illness',
      'dysfunction', 'deficiency', 'impairment', 'abnormality',
      'symptom', 'symptoms', 'complication', 'complications',
      'risk', 'factor', 'outcome', 'association', 'mechanism'
    ]
    DETACH DELETE d
    """,
    """
    MATCH (d:Drug)
    WHERE toLower(d.name) IN [
      'hydroxyl', 'aldehyde', 'ketone', 'oxygen', 'glucose',
      'alcohol', 'water', 'sodium', 'potassium', 'calcium',
      'iron', 'zinc', 'plasma', 'serum', 'short-chain', 'long-chain',
      'adenosine', 'nucleotide', 'peptide', 'metabolite', 'molecule'
    ]
    DETACH DELETE d
    """,
    """
    MATCH (n)
    WHERE size(n.name) < 3
    DETACH DELETE n
    """,
    """
    MATCH (n)
    WHERE size(n.name) > 80
    DETACH DELETE n
    """,
    """
    MATCH (n)
    WHERE NOT (n)--()
    DELETE n
    """
]

def run_cleanup():
    with Neo4jClient() as client:
        with client.driver.session() as session:
            for q in queries:
                session.run(q)
            
            # Print final stats
            res1 = session.run("MATCH ()-[r]->() RETURN type(r) AS relationship, count(r) AS count ORDER BY count DESC")
            print("Relationships:")
            for r in res1:
                print(f"  {r['relationship']}: {r['count']}")
                
            res2 = session.run("MATCH (n) RETURN labels(n)[0] AS type, count(n) AS count ORDER BY count DESC")
            print("Nodes:")
            for r in res2:
                print(f"  {r['type']}: {r['count']}")

if __name__ == "__main__":
    run_cleanup()
