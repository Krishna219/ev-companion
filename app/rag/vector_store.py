from pathlib import Path
from hashlib import sha256

from langchain_chroma import Chroma

from app.rag.embeddings import get_embeddings


PERSIST_DIRECTORY = "chroma_db"
COLLECTION_NAME = "ev_knowledge"


def create_vector_store(chunks):
    """Generate embeddings and populate the Chroma vector database."""

    embeddings = get_embeddings()

    ids = []

    for index, chunk in enumerate(chunks):
        source = chunk.metadata.get("source", "")
        page = chunk.metadata.get("page", "")

        record = f"{source}:{page}:{index}:{chunk.page_content}"
        record_id = sha256(record.encode("utf-8")).hexdigest()

        ids.append(record_id)

    vector_store = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        ids=ids,
        persist_directory=PERSIST_DIRECTORY,
        collection_name=COLLECTION_NAME
    )

    return vector_store


def get_vector_store():
    """Load an existing Chroma vector database."""

    database_path = Path(PERSIST_DIRECTORY)

    if not database_path.exists():
        raise FileNotFoundError(f"Vector database not found: {database_path}")

    embeddings = get_embeddings()

    vector_store = Chroma(
        collection_name=COLLECTION_NAME,
        persist_directory=PERSIST_DIRECTORY,
        embedding_function=embeddings
    )

    return vector_store
