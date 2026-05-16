from src.graph.neo4j_client import Neo4jClient
c = Neo4jClient()
res = c.driver.session().run("MATCH (n) WHERE toLower(n.name) CONTAINS 'metformin' RETURN n.name, labels(n)")
for r in res:
    print(r)
