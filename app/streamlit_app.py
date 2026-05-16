import streamlit as st
import sys
import os

# Add the project root to sys.path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.rag.chain import MedicalRAGChain
from src.graph.neo4j_client import Neo4jClient
from app.components.sidebar import render_sidebar
from app.components.chat import display_message
from app.components.graph_viz import render_graph

# Page configuration
st.set_page_config(
    page_title="Medical Knowledge Graph RAG",
    page_icon="🧬",
    layout="wide"
)

# Custom CSS for premium look
st.markdown("""
    <style>
    .main {
        background-color: #f8f9fa;
    }
    .stChatMessage {
        border-radius: 15px;
        padding: 15px;
        margin-bottom: 10px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.05);
    }
    </style>
    """, unsafe_allow_html=True)

# Initialize Session State
if "messages" not in st.session_state:
    st.session_state.messages = []

if "rag_chain" not in st.session_state:
    with st.spinner("Initializing AI Models..."):
        st.session_state.rag_chain = MedicalRAGChain()

# Render Sidebar
render_sidebar()

# Main Header
st.title("🧬 Medical Knowledge Graph RAG")
st.markdown("Query a biomedical knowledge graph powered by **Neo4j**, **scispaCy**, and **Groq (Llama 3.3)**.")

# Tabs
tab_chat, tab_explorer = st.tabs(["💬 Chat", "🌐 Graph Explorer"])

with tab_chat:
    # Display chat history
    for message in st.session_state.messages:
        display_message(message["role"], message["content"], message.get("results"))

    # Chat input
    if prompt := st.chat_input("Ask a medical question (e.g., 'How does Metformin treat diabetes?')"):
        # Add user message
        st.session_state.messages.append({"role": "user", "content": prompt})
        display_message("user", prompt)

        # Generate response
        with st.chat_message("assistant"):
            with st.spinner("Analyzing graph and generating answer..."):
                try:
                    result = st.session_state.rag_chain.invoke(prompt)
                    answer = result["answer"]
                    
                    st.markdown(answer)
                    
                    # Store response
                    st.session_state.messages.append({
                        "role": "assistant", 
                        "content": answer,
                        "results": result
                    })
                    
                    # Show context expander
                    with st.expander("🔍 View graph context"):
                        st.write(f"Retrieved **{len(result['graph_triples'])}** triples and **{len(result['vector_matches'])}** vector matches.")
                        st.json(result["graph_triples"])
                        
                except Exception as e:
                    st.error(f"Error generating answer: {e}")

with tab_explorer:
    st.header("Graph Explorer")
    st.write("Search for an entity to explore its neighborhood in the knowledge graph.")
    
    search_query = st.text_input("Enter entity name (e.g., 'Metformin', 'Diabetes')")
    
    if search_query:
        with st.spinner("Searching graph..."):
            with Neo4jClient() as client:
                # Get the entity and its 1-hop neighborhood
                cypher = """
                MATCH (n)
                WHERE n.name =~ $pattern
                MATCH (n)-[r]-(m)
                RETURN n.name AS source, type(r) AS relationship, m.name AS target, labels(m)[0] AS target_type
                LIMIT 50
                """
                results = client.run(cypher, {"pattern": f"(?i).*{search_query}.*"})
                
                if results:
                    st.success(f"Found {len(results)} relationships for '{search_query}'.")
                    render_graph(results)
                else:
                    st.warning("No relationships found for this entity.")

# Footer
st.divider()
st.caption("Disclaimer: This tool is for educational/research purposes only and should not be used for clinical decision making.")
