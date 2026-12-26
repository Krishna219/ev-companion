from pathlib import Path

from app.knowledge.pdf_loader import load_all_pdfs
from app.knowledge.chunker import chunk_documents
from app.rag.vector_store import create_vector_store

def test_create_vector_store():
    data_directory = Path("data/sample_documents")

    documents = load_all_pdfs(str(data_directory))
    chunks = chunk_documents(documents)

    vector_store = create_vector_store(chunks)

    stored_count = vector_store._collection.count()

    assert stored_count == len(chunks)

    print(f"\nPages loaded: {len(documents)}")
    print(f"Chunks generated: {len(chunks)}")
    print(f"Vectors stored: {stored_count}")

    query = "What factors affect the driving range of an electric vehicle?"

    results = vector_store.similarity_search_with_score(query, k=3)

    print("\nRetrieval results:")

    for document, score in results:
        print(f"\nSource: {document.metadata.get('source')}")
        print(f"Page: {document.metadata.get('page')}")
        print(f"Distance: {score:.4f}")
        print(f"Content: {document.page_content[:200]}...")


if __name__ == "__main__":
    test_create_vector_store()
