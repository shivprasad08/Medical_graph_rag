from sentence_transformers import SentenceTransformer
from config.settings import EMBEDDING_MODEL
from src.utils.logger import get_logger

logger = get_logger(__name__)

class Embedder:
    """Singleton local embedding model wrapper using HuggingFace sentence-transformers."""

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            logger.info(f"Loading embedding model: {EMBEDDING_MODEL}")
            cls._instance.model = SentenceTransformer(EMBEDDING_MODEL)
        return cls._instance

    def embed(self, text: str) -> list[float]:
        """Embed a single string into a vector."""
        return self.model.encode(text, normalize_embeddings=True).tolist()

    def embed_batch(self, texts: list[str]) -> list[list[float]]:
        """Embed a list of strings into vectors."""
        return self.model.encode(texts, normalize_embeddings=True).tolist()
