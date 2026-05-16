from src.graph.neo4j_client import Neo4jClient
c = Neo4jClient()

print("==== Disease Coverage ====")
q1 = """
MATCH (d:Disease)
RETURN d.name AS disease,
       COUNT { (d)<-[:TREATS]-() }      AS drugs_treating,
       COUNT { ()<-[:ASSOCIATED_WITH]-(d) } AS genes_linked
ORDER BY drugs_treating DESC
LIMIT 5
"""
for r in c.driver.session().run(q1):
    print(r)

print("\n==== Gene Coverage ====")
q2 = """
MATCH (g:Gene)-[:ASSOCIATED_WITH]->(d:Disease)
RETURN g.name AS gene, collect(d.name) AS associated_diseases
ORDER BY size(associated_diseases) DESC
LIMIT 5
"""
for r in c.driver.session().run(q2):
    print(r)

print("\n==== Relationship Coverage ====")
q3 = """
MATCH ()-[r]->()
RETURN type(r) AS relationship_type, count(r) AS count
ORDER BY count DESC
"""
for r in c.driver.session().run(q3):
    print(r)
