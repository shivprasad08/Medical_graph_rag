from dotenv import load_dotenv
import os

load_dotenv()

# Neo4j (Aura Free or local Docker)
NEO4J_URI       = os.getenv("NEO4J_URI", "bolt://localhost:7687")
NEO4J_USERNAME  = os.getenv("NEO4J_USERNAME", "neo4j")
NEO4J_PASSWORD  = os.getenv("NEO4J_PASSWORD", "password")

# Groq
GROQ_API_KEY    = os.getenv("GROQ_API_KEY")
GROQ_MODEL      = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")

# HuggingFace embeddings (local, no key needed)
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "BAAI/bge-small-en-v1.5")

# PubMed Entrez (use your real email)
ENTREZ_EMAIL        = os.getenv("ENTREZ_EMAIL", "test@example.com")
PUBMED_MAX_RESULTS  = int(os.getenv("PUBMED_MAX_RESULTS", 500))
PUBMED_SEARCH_TERM  = os.getenv("PUBMED_SEARCH_TERM", "diabetes drug treatment interaction")

# RAG specific settings
VECTOR_INDEX_NAME   = "medical_embeddings"
VECTOR_DIMENSIONS   = 384   # bge-small-en-v1.5 output dimension
TOP_K_VECTOR        = 5
TOP_K_GRAPH         = 30
GRAPH_HOPS          = 2
MIN_CONFIDENCE      = 0.75
