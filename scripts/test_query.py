import sys
import os
import json
# Add the project root to sys.path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.rag.chain import MedicalRAGChain
from src.utils.logger import get_logger

logger = get_logger(__name__)

def main():
    """Run test queries through the RAG pipeline."""
    logger.info("Initializing MedicalRAGChain...")
    chain = MedicalRAGChain()
    
    test_questions = [
        "What drugs treat Type 2 Diabetes but interact with ACE inhibitors?",
        "What are the known side effects of Metformin?",
        "Which genes are associated with hypertension?"
    ]
    
    try:
        for question in test_questions:
            print("\n" + "="*50)
            print(f"QUESTION: {question}")
            print("="*50)
            
            result = chain.invoke(question)
            
            print(f"\nANSWER:\n{result['answer']}")
            print(f"\nRESOURCES: {len(result['graph_triples'])} graph triples retrieved.")
    finally:
        chain.close()

if __name__ == "__main__":
    main()
