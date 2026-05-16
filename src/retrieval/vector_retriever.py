from src.graph.neo4j_client import Neo4jClient
from src.nlp.embedder import Embedder
from src.utils.logger import get_logger

logger = get_logger(__name__)

class VectorRetriever:
    """Performs vector similarity search in Neo4j."""

    def __init__(self, client: Neo4jClient, embedder: Embedder):
        self.client = client
        self.embedder = embedder

    def search(self, query: str, k: int = 5) -> list[dict]:
        """Embed query and run vector search in Neo4j."""
        logger.info(f"Performing vector search for query: {query}")
        embedding = self.embedder.embed(query)
        
        cypher = """
        CALL db.index.vector.queryNodes('medical_embeddings', $k, $embedding)
        YIELD node, score
        RETURN node.name AS name, node.id AS id, labels(node)[0] AS type, score
        ORDER BY score DESC
        """
        results = self.client.run(cypher, {"k": k, "embedding": embedding})
        logger.info(f"Vector search returned {len(results)} results.")
        return results
