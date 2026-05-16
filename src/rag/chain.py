from langchain_core.output_parsers import StrOutputParser
from config.settings import TOP_K_VECTOR, GRAPH_HOPS
from src.nlp.embedder import Embedder
from src.graph.neo4j_client import Neo4jClient
from src.retrieval.vector_retriever import VectorRetriever
from src.retrieval.graph_retriever import GraphRetriever
from src.retrieval.context_merger import ContextMerger
from src.rag.groq_client import get_groq_llm
from src.rag.prompt_templates import MEDICAL_QA_PROMPT
from src.utils.logger import get_logger

logger = get_logger(__name__)

class MedicalRAGChain:
    """End-to-end RAG chain combining vector search, graph retrieval, and Groq LLM."""

    def __init__(self):
        # Initialise all components
        logger.info("Initializing MedicalRAGChain components...")
        self.embedder        = Embedder()
        self.neo4j_client    = Neo4jClient()
        self.vector_retriever = VectorRetriever(self.neo4j_client, self.embedder)
        self.graph_retriever  = GraphRetriever(self.neo4j_client)
        self.context_merger   = ContextMerger()
        self.llm              = get_groq_llm()
        self.prompt           = MEDICAL_QA_PROMPT

    def invoke(self, question: str) -> dict:
        """
        Processes a question through the RAG pipeline.
        
        Steps:
        1. Vector search for similar entities.
        2. Graph traversal from those entities.
        3. Merge retrieved context.
        4. Run LLM with context and question.
        """
        logger.info(f"Processing question: {question}")
        
        # 1. Vector search
        vector_results = self.vector_retriever.search(question, k=TOP_K_VECTOR)

        # 2. Extract entity IDs from vector results
        entity_ids = [r["id"] for r in vector_results]

        # 3. Graph traversal from those entities
        graph_results = self.graph_retriever.expand(entity_ids, hops=GRAPH_HOPS)

        # 4. Merge context
        context = self.context_merger.merge(vector_results, graph_results)
        
        graph_context = context.split("=== Retrieved passages ===")[0]
        vector_context = context.split("=== Retrieved passages ===")[-1]

        # 5. Build and run LangChain chain
        logger.info("Invoking LLM...")
        chain = self.prompt | self.llm | StrOutputParser()
        answer = chain.invoke({
            "question": question,
            "graph_context": graph_context,
            "vector_context": vector_context,
        })

        return {
            "question": question,
            "answer": answer,
            "graph_triples": graph_results,
            "vector_matches": vector_results,
        }

    def close(self):
        """Close Neo4j client connection."""
        self.neo4j_client.close()
