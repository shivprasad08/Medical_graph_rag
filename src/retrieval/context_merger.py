from src.utils.logger import get_logger

logger = get_logger(__name__)

class ContextMerger:
    """Merges and formats results from vector and graph retrieval."""

    def merge(self, vector_results: list[dict], graph_results: list[dict]) -> str:
        """Produce a formatted string context block for the LLM."""
        
        # Format Graph context
        graph_lines = []
        seen_triples = set()
        
        for res in graph_results:
            triple = (res["source"], res["relationship"], res["target"])
            if triple not in seen_triples:
                graph_lines.append(f"{res['source']} --[{res['relationship']}]--> {res['target']} (confidence: {res.get('confidence', 'N/A')})")
                seen_triples.add(triple)
        
        graph_context = "\n".join(graph_lines) if graph_lines else "No specific graph relationships found."
        
        # Format Vector context
        vector_lines = []
        for i, res in enumerate(vector_results, 1):
            vector_lines.append(f"{i}. {res['name']} ({res['type']}, score: {res['score']:.4f})")
            
        vector_context = "\n".join(vector_lines) if vector_lines else "No similar entities found in vector search."

        context = f"""=== Graph relationships ===
{graph_context}

=== Similar entities (vector search) ===
{vector_context}
"""
        return context

    def deduplicate(self, results: list[dict]) -> list[dict]:
        """Remove duplicate triples before merging."""
        seen = set()
        unique = []
        for r in results:
            triple = (r["source"], r["relationship"], r["target"])
            if triple not in seen:
                seen.add(triple)
                unique.append(r)
        return unique
