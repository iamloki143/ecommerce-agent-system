
"""
TechStore Retrieval-Augmented Generation (RAG) package.

Provides document ingestion, text splitting, embeddings,
ChromaDB storage, document synchronization and policy retrieval.
"""

from backend.app.rag.rag_pipeline import (
    retrieve_documents,
    ask_policy_question,
    get_policy_validation,
)

from backend.app.rag.vector_store import (
    get_vector_store,
    sync_knowledge_base,
)

from backend.app.rag.policy_validator import (
    validate_policy,
)


__all__ = [
    "retrieve_documents",
    "ask_policy_question",
    "get_policy_validation",
    "get_vector_store",
    "sync_knowledge_base",
    "validate_policy",
]
