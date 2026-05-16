# Medical Knowledge Graph RAG

A production-ready Question-Answering system over biomedical knowledge using **Neo4j**, **scispaCy**, **LangChain**, and **Groq (Llama 3.3 70B)**.

## Project Overview
This system ingests data from PubMed and DrugBank, extracts medical entities and relationships, stores them in a Neo4j Graph Database, and performs dual retrieval (Vector + Graph) to provide cited answers to complex medical questions.

## Architecture
```text
[PubMed API] [DrugBank XML]
      |            |
      v            v
 [NER (scispaCy)] [Parser]
      |            |
      +----[Embedder (BGE)]----+
                   |
                   v
           [Neo4j Graph DB]
      (Nodes: Disease, Drug, Gene, Symptom)
      (Edges: TREATS, INTERACTS_WITH, CAUSES)
                   |
      +------------+------------+
      |                         |
[Vector Search]         [Graph Traversal]
      |                         |
      +---->[Context Merger]<---+
                   |
                   v
        [Groq Llama 3.3 70B LLM]
                   |
                   v
             [Streamlit UI]
```

## Prerequisites
- Python 3.11+
- Neo4j (Aura Free or local Docker)
- Groq API Key

### Running Neo4j with Docker
```bash
docker run \
  --name neo4j-medical \
  -p 7474:7474 -p 7687:7687 \
  -e NEO4J_AUTH=neo4j/password \
  -e NEO4J_PLUGINS='["apoc", "graph-data-science"]' \
  neo4j:5
```

## Installation
1. Clone the repository
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   python -m spacy download en_core_sci_lg
   ```
3. Setup environment variables:
   ```bash
   cp .env.example .env
   # Edit .env with your Neo4j credentials and Groq API Key
   ```

## Data Setup & Ingestion
1. **Initialize Neo4j Schema**:
   ```bash
   python scripts/setup_neo4j.py
   ```
2. **Ingest PubMed Data**:
   ```bash
   python scripts/ingest_pubmed.py
   ```
3. **Ingest DrugBank Data** (requires `full_database.xml` from DrugBank):
   ```bash
   python scripts/ingest_drugbank.py --xml-path path/to/drugbank.xml
   ```

## Running the App
```bash
streamlit run app/streamlit_app.py
```

## Example Queries
- "What drugs treat Type 2 Diabetes but interact with ACE inhibitors?"
- "What are the known side effects of Metformin?"
- "Which genes are associated with hypertension?"
- "Can I take Aspirin with Warfarin?"
- "What symptoms are caused by Lisinopril?"

## Configuration (.env)
- `NEO4J_URI`: Connection string (default: `bolt://localhost:7687`)
- `GROQ_API_KEY`: Your API key from console.groq.com
- `ENTREZ_EMAIL`: Your email for PubMed API access

## Troubleshooting
- **Neo4j Connectivity**: Ensure the Docker container is running and the credentials in `.env` match.
- **scispaCy Load Error**: Ensure you ran `pip install` with the specific scispaCy model URL provided in `requirements.txt`.
- **Groq Rate Limits**: If you hit rate limits, the `retry` helper will handle exponential backoff.
