import re
import time
import unicodedata
from typing import Any, Callable, List

def chunk_list(lst: List[Any], size: int) -> List[List[Any]]:
    """Split a list into chunks of given size."""
    return [lst[i:i + size] for i in range(0, len(lst), size)]

def clean_text(text: str) -> str:
    """Strip HTML tags, extra whitespace, and non-ASCII characters."""
    if not text:
        return ""
    # Strip HTML tags
    text = re.sub(r'<[^>]+>', '', text)
    # Remove non-ASCII
    text = unicodedata.normalize('NFKD', text).encode('ascii', 'ignore').decode('ascii')
    # Clean whitespace
    text = re.sub(r'\s+', ' ', text).strip()
    return text

def normalise_entity(name: str) -> str:
    """Lowercase and strip punctuation for use as Neo4j node IDs."""
    if not name:
        return ""
    name = name.lower()
    name = re.sub(r'[^\w\s]', '', name)
    return name.replace(" ", "_")

def retry(func: Callable, retries: int = 3, delay: float = 1.0):
    """Retry a function on exception with exponential backoff."""
    def wrapper(*args, **kwargs):
        last_exception = None
        for i in range(retries):
            try:
                return func(*args, **kwargs)
            except Exception as e:
                last_exception = e
                time.sleep(delay * (2 ** i))
        raise last_exception
    return wrapper
