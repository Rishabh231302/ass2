import re
import tiktoken
import logging

logger = logging.getLogger(__name__)

def clean_text(text: str) -> str:
    """Removes excess whitespace, newlines, and boilerplate."""
    # Replace multiple spaces/newlines with a single space
    text = re.sub(r'\s+', ' ', text)
    # Remove non-ascii characters that might cause encoding issues
    text = text.encode('ascii', 'ignore').decode()
    return text.strip()

def chunk_text(text: str, max_tokens: int = 2000) -> list[str]:
    """Chunks text based on token count using tiktoken."""
    if not text:
        return []
        
    try:
        # Using cl100k_base as a standard tokenizer approximation
        encoding = tiktoken.get_encoding("cl100k_base")
        tokens = encoding.encode(text)
        
        chunks = []
        for i in range(0, len(tokens), max_tokens):
            chunk_tokens = tokens[i:i + max_tokens]
            chunks.append(encoding.decode(chunk_tokens))
            
        logger.info(f"Split text into {len(chunks)} chunks.")
        return chunks
    except Exception as e:
        logger.error(f"Error during token chunking: {e}")
        # Fallback to simple character splitting if tokenizer fails
        return [text[i:i+max_tokens*4] for i in range(0, len(text), max_tokens*4)]