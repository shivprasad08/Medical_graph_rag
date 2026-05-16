from fastapi import APIRouter
from backend.schemas import StatusResponse
from src.graph.neo4j_client import Neo4jClient
from config.settings import GROQ_MODEL, EMBEDDING_MODEL

router = APIRouter()

@router.get("/api/status", response_model=StatusResponse)
def get_status():
    client = Neo4jClient()
    try:
        counts = client.run("MATCH (n) RETURN count(n) AS nodes")[0]["nodes"]
        rel_counts = client.run("MATCH ()-[r]->() RETURN count(r) AS rels")[0]["rels"]
        neo4j_ok = True
    except Exception:
        counts, rel_counts, neo4j_ok = 0, 0, False
    finally:
        client.close()

    return StatusResponse(
        neo4j=neo4j_ok,
        groq=True,
        model=GROQ_MODEL,
        embedding_model=EMBEDDING_MODEL,
        node_count=counts,
        relationship_count=rel_counts,
    )
