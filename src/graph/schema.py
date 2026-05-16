from src.graph.neo4j_client import Neo4jClient
from src.utils.logger import get_logger

logger = get_logger(__name__)

def setup_schema(client: Neo4jClient):
    """
    Sets up the Neo4j schema including constraints and indexes.
    """
    # 1. Uniqueness constraints
    constraints = [
        "CREATE CONSTRAINT IF NOT EXISTS FOR (n:Disease) REQUIRE n.id IS UNIQUE",
        "CREATE CONSTRAINT IF NOT EXISTS FOR (n:Drug) REQUIRE n.id IS UNIQUE",
        "CREATE CONSTRAINT IF NOT EXISTS FOR (n:Gene) REQUIRE n.id IS UNIQUE",
        "CREATE CONSTRAINT IF NOT EXISTS FOR (n:Symptom) REQUIRE n.id IS UNIQUE"
    ]
    
    for q in constraints:
        logger.info(f"Running: {q}")
        client.run(q)

    # 2. Full-text index for fuzzy search
    fulltext_index = """
    CREATE FULLTEXT INDEX medical_entity_names IF NOT EXISTS
    FOR (n:Disease|Drug|Gene|Symptom)
    ON EACH [n.name]
    """
    logger.info("Creating full-text index...")
    client.run(fulltext_index)

    # 3. Vector index
    vector_index = """
    CREATE VECTOR INDEX medical_embeddings IF NOT EXISTS
    FOR (n:Drug) ON n.embedding
    OPTIONS {indexConfig: {
      `vector.dimensions`: 384,
      `vector.similarity_function`: 'cosine'
    }}
    """
    # Note: We can add more vector indexes for other node types if needed, 
    # but the prompt specifically mentioned Drug(embedding).
    logger.info("Creating vector index...")
    client.run(vector_index)
    
    logger.info("Neo4j schema setup complete.")
