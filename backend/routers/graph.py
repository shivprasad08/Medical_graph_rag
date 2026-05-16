from fastapi import APIRouter, HTTPException
from backend.schemas import GraphResponse, GraphNode, GraphEdge
from src.graph.neo4j_client import Neo4jClient

router = APIRouter()

@router.get("/api/graph/{entity}", response_model=GraphResponse)
def get_graph(entity: str, hops: int = 2, min_confidence: float = 0.75):
    client = Neo4jClient()
    try:
        rows = client.run("""
            MATCH (start)
            WHERE toLower(start.name) CONTAINS toLower($entity)
            MATCH path = (start)-[*1..2]-(neighbor)
            WHERE ALL(rel IN relationships(path) WHERE rel.confidence >= $conf)
            UNWIND relationships(path) AS rel
            WITH DISTINCT rel
            RETURN 
                startNode(rel).name         AS source,
                startNode(rel).id           AS source_id,
                labels(startNode(rel))[0]   AS source_type,
                type(rel)                   AS relationship,
                endNode(rel).name           AS target,
                endNode(rel).id             AS target_id,
                labels(endNode(rel))[0]     AS target_type,
                rel.confidence              AS confidence
            LIMIT 150
        """, {"entity": entity, "conf": min_confidence})
    finally:
        client.close()

    if not rows:
        raise HTTPException(status_code=404, detail=f"Entity '{entity}' not found in graph")

    nodes_map = {}
    edges = []
    for row in rows:
        nodes_map[row["source_id"]] = GraphNode(id=row["source_id"], label=row["source"], type=row["source_type"])
        nodes_map[row["target_id"]] = GraphNode(id=row["target_id"], label=row["target"], type=row["target_type"])
        edges.append(GraphEdge(
            source=row["source_id"],
            target=row["target_id"],
            relationship=row["relationship"],
            confidence=row["confidence"] or 0.7,
        ))

    return GraphResponse(
        entity=entity,
        nodes=list(nodes_map.values()),
        edges=edges,
        total_relationships=len(edges),
    )
