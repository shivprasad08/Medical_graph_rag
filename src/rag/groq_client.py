from langchain_groq import ChatGroq
from config.settings import GROQ_API_KEY, GROQ_MODEL

def get_groq_llm(temperature: float = 0, max_tokens: int = 1024) -> ChatGroq:
    """Returns a ChatGroq LLM instance."""
    return ChatGroq(
        api_key=GROQ_API_KEY,
        model=GROQ_MODEL,
        temperature=temperature,
        max_tokens=max_tokens,
    )
