import streamlit as st
import streamlit.components.v1 as components
from pyvis.network import Network
import tempfile
import os

def render_graph(triples: list[dict], height="500px", width="100%"):
    """
    Renders a knowledge graph subgraph using pyvis.
    """
    if not triples:
        st.warning("No graph data to visualize.")
        return

    # Color mapping for node types
    color_map = {
        "Disease": "#E74C3C",  # Red
        "Drug": "#3498DB",     # Blue
        "Gene": "#2ECC71",     # Green
        "Symptom": "#F39C12"   # Orange
    }

    net = Network(height=height, width=width, bgcolor="#ffffff", font_color="#333333", directed=True)
    
    nodes = set()
    for t in triples:
        source = t["source"]
        target = t["target"]
        rel = t["relationship"]
        target_type = t.get("target_type", "Unknown")
        
        # Add source node (type often not provided in triples list, default to grey if unknown)
        if source not in nodes:
            net.add_node(source, label=source, color="#95A5A6")
            nodes.add(source)
            
        # Add target node
        if target not in nodes:
            color = color_map.get(target_type, "#95A5A6")
            net.add_node(target, label=target, color=color, title=target_type)
            nodes.add(target)
            
        # Add edge
        net.add_edge(source, target, label=rel)

    # Save and read as HTML
    with tempfile.NamedTemporaryFile(delete=False, suffix=".html") as tmp:
        net.save_graph(tmp.name)
        with open(tmp.name, 'r', encoding='utf-8') as f:
            html_content = f.read()
        
    components.html(html_content, height=int(height.replace("px", "")) + 50)
    
    # Cleanup
    try:
        os.unlink(tmp.name)
    except:
        pass
