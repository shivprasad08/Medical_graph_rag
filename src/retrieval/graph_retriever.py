from src.graph.neo4j_client import Neo4jClient
from src.utils.logger import get_logger

logger = get_logger(__name__)

class GraphRetriever:
    """Performs multi-hop graph traversal to retrieve context."""

    def __init__(self, client: Neo4jClient):
        self.client = client

    def expand(self, entity_ids: list[str], hops: int = 2, limit: int = 30) -> list[dict]:
        """Traverse the graph from given entity IDs and return relationships."""
        if not entity_ids:
            return []
            
        logger.info(f"Expanding graph from {len(entity_ids)} entities with {hops} hops.")
        
        # Cypher for multi-hop expansion
        # We use variable length path matching
        cypher = f"""
        MATCH (start)
        WHERE start.id IN $entity_ids
        MATCH path = (start)-[*1..{hops}]-(neighbor)
        UNWIND relationships(path) AS rel
        WITH DISTINCT rel
        RETURN 
               startNode(rel).name     AS source,
               type(rel)      AS relationship,
               endNode(rel).name  AS target,
               labels(endNode(rel))[0] AS target_type,
               rel.confidence    AS confidence
        ORDER BY confidence DESC
        LIMIT $limit
        """
        results = self.client.run(cypher, {"entity_ids": entity_ids, "limit": limit})
        logger.info(f"Graph expansion returned {len(results)} relationships.")
        return results

    def get_drug_interactions(self, drug_name: str) -> list[dict]:
        """Specific query for drug–drug interactions."""
        cypher = """
        MATCH (d1:Drug {name: $drug_name})-[r:INTERACTS_WITH]-(d2:Drug)
        RETURN d1.name AS drug1, type(r) AS interaction, d2.name AS drug2, r.confidence AS confidence
        """
        return self.client.run(cypher, {"drug_name": drug_name})
