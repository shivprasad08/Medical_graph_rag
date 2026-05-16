import sys
import os
# Add the project root to sys.path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.graph.neo4j_client import Neo4jClient
from src.graph.schema import setup_schema
from src.utils.logger import get_logger

logger = get_logger(__name__)

def main():
    """Run the Neo4j schema setup."""
    logger.info("Starting Neo4j schema setup script...")
    try:
        with Neo4jClient() as client:
            setup_schema(client)
            logger.info("Schema setup completed successfully.")
    except Exception as e:
        logger.error(f"Schema setup failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
