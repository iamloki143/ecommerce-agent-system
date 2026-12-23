
import hashlib

from pathlib import Path

from langchain_chroma import Chroma

from backend.app.rag.embeddings import embeddings
from backend.app.rag.document_loader import (
    load_document,
    SUPPORTED_FORMATS
)
from backend.app.rag.text_splitter import split_documents


# --------------------------------------------------
# 1. DIRECTORY CONFIGURATION
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[3]

KNOWLEDGE_BASE_DIR = (
    PROJECT_ROOT / "docs" / "knowledge_base"
)

VECTOR_DB_DIR = (
    PROJECT_ROOT
    / "backend"
    / "app"
    / "rag"
    / "chroma_db"
)

COLLECTION_NAME = "techstore_policies"


# --------------------------------------------------
# 2. INITIALIZE CHROMADB
# --------------------------------------------------

def get_vector_store():
    """
    Returns the persistent TechStore ChromaDB collection.
    """

    VECTOR_DB_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    return Chroma(
        collection_name=COLLECTION_NAME,
        persist_directory=str(VECTOR_DB_DIR),
        embedding_function=embeddings
    )


# --------------------------------------------------
# 3. CALCULATE DOCUMENT HASH
# --------------------------------------------------

def calculate_file_hash(file_path: Path) -> str:
    """
    Generates a SHA256 hash of the document.

    Used to detect document changes.
    """

    sha256 = hashlib.sha256()

    with file_path.open("rb") as file:

        for chunk in iter(
            lambda: file.read(8192),
            b""
        ):
            sha256.update(chunk)

    return sha256.hexdigest()


# --------------------------------------------------
# 4. GET CURRENTLY INDEXED DOCUMENTS
# --------------------------------------------------

def get_indexed_files():

    vector_store = get_vector_store()

    result = vector_store.get(
        include=["metadatas"]
    )

    indexed_files = {}

    for metadata in result["metadatas"]:

        if not metadata:
            continue

        source = metadata.get("source")
        file_hash = metadata.get("file_hash")

        if source and file_hash:
            indexed_files[source] = file_hash

    return indexed_files


# --------------------------------------------------
# 5. CREATE STABLE CHUNK IDS
# --------------------------------------------------

def generate_chunk_id(
    source: str,
    file_hash: str,
    chunk_index: int
) -> str:
    """
    Generates a predictable unique ID for each chunk.
    """

    value = (
        f"{source}:{file_hash}:{chunk_index}"
    )

    return hashlib.sha256(
        value.encode("utf-8")
    ).hexdigest()


# --------------------------------------------------
# 6. INDEX A DOCUMENT
# --------------------------------------------------

def index_document(file_path):

    file_path = Path(file_path).resolve()

    file_hash = calculate_file_hash(file_path)

    source = str(file_path)

    vector_store = get_vector_store()

    # Load the document.
    documents = load_document(file_path)

    # Add indexing metadata.
    for document in documents:

        document.metadata["source"] = source
        document.metadata["file_hash"] = file_hash

    # Split the document into chunks.
    chunks = split_documents(documents)

    # Generate stable chunk IDs.
    chunk_ids = [
        generate_chunk_id(
            source,
            file_hash,
            index
        )
        for index in range(len(chunks))
    ]

    # Add the new chunks first.
    if chunks:

        vector_store.add_documents(
            documents=chunks,
            ids=chunk_ids
        )

    # Remove older versions of this document.
    # New content has already been indexed.
    vector_store.delete(
        where={
            "source": source,
            "file_hash": {
                "$ne": file_hash
            }
        }
    )

    return {
        "source": source,
        "file_hash": file_hash,
        "chunks": len(chunks)
    }


# --------------------------------------------------
# 7. DELETE DOCUMENT FROM VECTOR STORE
# --------------------------------------------------

def delete_document(file_path):

    file_path = str(
        Path(file_path).resolve()
    )

    vector_store = get_vector_store()

    vector_store.delete(
        where={
            "source": file_path
        }
    )


# --------------------------------------------------
# 8. SYNCHRONIZE KNOWLEDGE BASE
# --------------------------------------------------

def sync_knowledge_base():
    """
    Synchronizes supported files in the knowledge base
    with the ChromaDB collection.

    Detects:
    - New documents
    - Modified documents
    - Deleted documents
    - Unchanged documents
    """

    if not KNOWLEDGE_BASE_DIR.exists():

        raise FileNotFoundError(
            f"Knowledge base not found: {KNOWLEDGE_BASE_DIR}"
        )

    indexed_files = get_indexed_files()

    current_files = {}

    # Discover supported files.
    for file_path in KNOWLEDGE_BASE_DIR.rglob("*"):

        if not file_path.is_file():
            continue

        if file_path.suffix.lower() not in SUPPORTED_FORMATS:
            continue

        file_path = file_path.resolve()

        current_files[str(file_path)] = (
            calculate_file_hash(file_path)
        )

    added = 0
    updated = 0
    deleted = 0
    unchanged = 0
    errors = []

    # Process new and modified documents.
    for source, file_hash in current_files.items():

        try:

            old_hash = indexed_files.get(source)

            if old_hash is None:

                index_document(source)
                added += 1

            elif old_hash != file_hash:

                index_document(source)
                updated += 1

            else:

                unchanged += 1

        except Exception as error:

            errors.append({
                "source": source,
                "error": str(error)
            })

    # Remove documents deleted from knowledge base.
    for source in indexed_files:

        if source not in current_files:

            try:

                delete_document(source)
                deleted += 1

            except Exception as error:

                errors.append({
                    "source": source,
                    "error": str(error)
                })

    return {
        "added": added,
        "updated": updated,
        "deleted": deleted,
        "unchanged": unchanged,
        "errors": errors
    }
