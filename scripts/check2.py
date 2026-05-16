from src.graph.neo4j_client import Neo4jClient
c = Neo4jClient()
res = c.driver.session().run("MATCH (a)-[r]->(b) WHERE type(r) = 'TREATS' AND NOT b:Disease RETURN a.name, type(r), b.name")
for r in res:
    print(r)
