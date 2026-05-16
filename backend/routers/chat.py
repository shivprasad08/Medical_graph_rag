import time
from fastapi import APIRouter
from backend.schemas import ChatRequest, ChatResponse
from src.rag.chain import MedicalRAGChain

router = APIRouter()
_chain = None

def get_chain():
    global _chain
    if _chain is None:
        _chain = MedicalRAGChain()
    return _chain

@router.post("/api/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    start = time.time()
    result = get_chain().invoke(req.question)
    elapsed = int((time.time() - start) * 1000)
    return ChatResponse(
        question=result["question"],
        answer=result["answer"],
        graph_triples=result["graph_triples"],
        vector_matches=result["vector_matches"],
        processing_time_ms=elapsed,
    )
