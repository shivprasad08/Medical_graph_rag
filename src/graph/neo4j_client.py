from neo4j import GraphDatabase
from config.settings import NEO4J_URI, NEO4J_USERNAME, NEO4J_PASSWORD
from src.utils.logger import get_logger

logger = get_logger(__name__)

class Neo4jClient:
    """Wrapper for Neo4j driver to execute queries and manage connection."""

    def __init__(self):
        """Connect to Neo4j and verify connectivity."""
        try:
            self.driver = GraphDatabase.driver(
                NEO4J_URI, 
                auth=(NEO4J_USERNAME, NEO4J_PASSWORD)
            )
            self.driver.verify_connectivity()
            logger.info("Successfully connected to Neo4j.")
        except Exception as e:
            logger.error(f"Failed to connect to Neo4j: {e}")
            raise

    def run(self, query: str, params: dict = None) -> list[dict]:
        """Execute a Cypher query and return results as a list of dicts."""
        with self.driver.session() as session:
            result = session.run(query, params or {})
            return [record.data() for record in result]

    def run_batch(self, queries_and_params: list[tuple[str, dict]]):
        """Execute multiple queries in a single transaction."""
        with self.driver.session() as session:
            with session.begin_transaction() as tx:
                for query, params in queries_and_params:
                    tx.run(query, params)
                tx.commit()

    def close(self):
        """Close the Neo4j driver."""
        self.driver.close()
        logger.info("Neo4j connection closed.")

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()
