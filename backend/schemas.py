from pydantic import BaseModel
from typing import List, Optional

class ChatRequest(BaseModel):
    question: str
    graph_hops: int = 2
    top_k: int = 5
    min_confidence: float = 0.75

class GraphTriple(BaseModel):
    source: str
    relationship: str
    target: str
    target_type: str
    confidence: float

class VectorMatch(BaseModel):
    name: str
    type: str
    score: float
    id: str

class ChatResponse(BaseModel):
    question: str
    answer: str
    graph_triples: List[GraphTriple]
    vector_matches: List[VectorMatch]
    processing_time_ms: int

class GraphNode(BaseModel):
    id: str
    label: str
    type: str          # Disease | Drug | Gene | Symptom

class GraphEdge(BaseModel):
    source: str
    target: str
    relationship: str
    confidence: float

class GraphResponse(BaseModel):
    entity: str
    nodes: List[GraphNode]
    edges: List[GraphEdge]
    total_relationships: int

class StatusResponse(BaseModel):
    neo4j: bool
    groq: bool
    model: str
    embedding_model: str
    node_count: int
    relationship_count: int
