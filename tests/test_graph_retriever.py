import pytest
from unittest.mock import MagicMock
from src.retrieval.graph_retriever import GraphRetriever

@pytest.fixture
def mock_client():
    client = MagicMock()
    return client

def test_expand_returns_triples(mock_client):
    mock_client.run.return_value = [
        {"source": "A", "relationship": "TREATS", "target": "B", "target_type": "Disease", "confidence": 0.9},
        {"source": "A", "relationship": "CAUSES", "target": "C", "target_type": "Symptom", "confidence": 0.8},
        {"source": "D", "relationship": "ASSOCIATED_WITH", "target": "B", "target_type": "Disease", "confidence": 0.7}
    ]
    retriever = GraphRetriever(mock_client)
    results = retriever.expand(["id1", "id2"])
    
    assert len(results) == 3
    assert results[0]["source"] == "A"
    assert results[1]["relationship"] == "CAUSES"

def test_expand_empty_ids(mock_client):
    retriever = GraphRetriever(mock_client)
    results = retriever.expand([])
    assert results == []
    mock_client.run.assert_not_called()
