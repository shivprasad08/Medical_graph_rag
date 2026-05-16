import streamlit as st

def display_message(role, content, results=None):
    """Displays a chat message with optional metadata expander."""
    with st.chat_message(role):
        st.markdown(content)
        
        if results:
            with st.expander("🔍 View retrieval context"):
                col1, col2 = st.columns(2)
                with col1:
                    st.write(f"**Graph Triples ({len(results.get('graph_triples', []))})**")
                    for t in results.get('graph_triples', [])[:10]:
                        st.caption(f"{t['source']} -[{t['relationship']}]-> {t['target']} ({t['confidence']})")
                with col2:
                    st.write(f"**Vector Matches ({len(results.get('vector_matches', []))})**")
                    for m in results.get('vector_matches', []):
                        st.caption(f"{m['name']} ({m['type']}) - Score: {m['score']:.3f}")
