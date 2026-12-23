
from langchain_ollama import OllamaEmbeddings


# --------------------------------------------------
# 1. EMBEDDING MODEL CONFIGURATION
# --------------------------------------------------

EMBEDDING_MODEL = "nomic-embed-text:latest"

OLLAMA_BASE_URL = "http://localhost:11434"


# --------------------------------------------------
# 2. INITIALIZE EMBEDDING MODEL
# --------------------------------------------------

embeddings = OllamaEmbeddings(
    model=EMBEDDING_MODEL,
    base_url=OLLAMA_BASE_URL
)


# --------------------------------------------------
# 3. GENERATE DOCUMENT EMBEDDINGS
# --------------------------------------------------

def generate_document_embeddings(texts: list[str]):
    """
    Converts a collection of document texts into vectors.
    """

    if not texts:
        return []

    return embeddings.embed_documents(texts)


# --------------------------------------------------
# 4. GENERATE QUESTION EMBEDDING
# --------------------------------------------------

def generate_query_embedding(question: str):
    """
    Converts a customer question into a vector.
    """

    if not question.strip():
        raise ValueError("Question cannot be empty.")

    return embeddings.embed_query(question)
