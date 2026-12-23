
from langchain_text_splitters import RecursiveCharacterTextSplitter


# --------------------------------------------------
# 1. TEXT SPLITTER CONFIGURATION
# --------------------------------------------------

CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200


# --------------------------------------------------
# 2. CREATE TEXT SPLITTER
# --------------------------------------------------

text_splitter = RecursiveCharacterTextSplitter(
    chunk_size=CHUNK_SIZE,
    chunk_overlap=CHUNK_OVERLAP,
    separators=[
        "\n\n",
        "\n",
        ". ",
        " ",
        ""
    ],
    length_function=len,
)


# --------------------------------------------------
# 3. SPLIT DOCUMENTS
# --------------------------------------------------

def split_documents(documents):
    """
    Splits loaded documents into smaller overlapping chunks.

    Each chunk retains its original document metadata,
    such as source filename, page number and file type.
    """

    if not documents:
        return []

    chunks = text_splitter.split_documents(documents)

    return chunks
