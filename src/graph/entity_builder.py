from src.utils.helpers import normalise_entity
from src.utils.logger import get_logger

logger = get_logger(__name__)

class EntityBuilder:
    """Handles creation and updating of nodes in the knowledge graph."""

    def upsert_disease(self, tx, name: str, embedding: list[float] = None):
        """MERGE :Disease node."""
        query = """
        MERGE (n:Disease {id: $id})
        SET n.name = $name,
            n.updated_at = timestamp()
        """
        if embedding:
            query = query.replace("n.updated_at", "n.embedding = $embedding, n.updated_at")
        
        tx.run(query, {"id": normalise_entity(name), "name": name, "embedding": embedding})

    def upsert_drug(self, tx, name: str, embedding: list[float] = None):
        """MERGE :Drug node with optional embedding."""
        query = """
        MERGE (n:Drug {id: $id})
        SET n.name = $name,
            n.updated_at = timestamp()
        """
        if embedding:
            query = query.replace("n.updated_at", "n.embedding = $embedding, n.updated_at")
            
        tx.run(query, {"id": normalise_entity(name), "name": name, "embedding": embedding})

    def upsert_gene(self, tx, name: str, embedding: list[float] = None):
        """MERGE :Gene node."""
        query = """
        MERGE (n:Gene {id: $id})
        SET n.name = $name,
            n.updated_at = timestamp()
        """
        if embedding:
            query = query.replace("n.updated_at", "n.embedding = $embedding, n.updated_at")
            
        tx.run(query, {"id": normalise_entity(name), "name": name, "embedding": embedding})

    def upsert_symptom(self, tx, name: str, embedding: list[float] = None):
        """MERGE :Symptom node."""
        query = """
        MERGE (n:Symptom {id: $id})
        SET n.name = $name,
            n.updated_at = timestamp()
        """
        if embedding:
            query = query.replace("n.updated_at", "n.embedding = $embedding, n.updated_at")
            
        tx.run(query, {"id": normalise_entity(name), "name": name, "embedding": embedding})

    def upsert_all(self, session, entities: dict, embedder=None):
        """Batch upsert all entity types using a session."""
        def run_upserts(tx):
            for disease in entities.get("diseases", []):
                name = disease["name"]
                emb = embedder.embed(name) if embedder else None
                self.upsert_disease(tx, name, emb)
            
            for drug in entities.get("drugs", []):
                name = drug["name"]
                emb = embedder.embed(name) if embedder else None
                self.upsert_drug(tx, name, emb)
                
            for gene in entities.get("genes", []):
                name = gene["name"]
                emb = embedder.embed(name) if embedder else None
                self.upsert_gene(tx, name, emb)
                
            for symptom in entities.get("symptoms", []):
                name = symptom["name"]
                emb = embedder.embed(name) if embedder else None
                self.upsert_symptom(tx, name, emb)

        session.execute_write(run_upserts)
