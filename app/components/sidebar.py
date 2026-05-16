import streamlit as st
from src.graph.neo4j_client import Neo4jClient

def render_sidebar():
    """Renders the settings sidebar for the Streamlit app."""
    with st.sidebar:
        st.title("⚙️ Settings")
        
        st.subheader("Retrieval Parameters")
        st.session_state.graph_hops = st.slider("Graph Hops", 1, 3, 2)
        st.session_state.top_k_vector = st.slider("Top-K Vector Results", 3, 10, 5)
        st.session_state.min_confidence = st.slider("Min Confidence Threshold", 0.5, 1.0, 0.75, 0.05)
        
        st.divider()
        
        if st.button("🗑️ Clear Chat History"):
            st.session_state.messages = []
            st.rerun()
            
        st.divider()
        
        # Neo4j Status
        st.subheader("System Status")
        try:
            # We don't want to keep a global client open if not needed, 
            # but for status check we try a quick connection.
            with Neo4jClient() as client:
                st.success("Neo4j: Connected")
        except:
            st.error("Neo4j: Disconnected")
            
        st.info("Model: Llama 3.3 70B (Groq)")
        st.info("Embeddings: BGE-small-en-v1.5 (Local)")
