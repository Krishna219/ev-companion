from app.rag.vector_store import get_vector_store

def test_load_vector_store():
    vector_store = get_vector_store()

    stored_count = vector_store._collection.count()

    assert stored_count == 1161

    print(f"\nStored vectors: {stored_count}")

    results = vector_store.similarity_search(
        "How does regenerative braking work?",
        k=3
    )

    assert len(results) == 3

    for document in results:
        print(f"\nSource: {document.metadata.get('source')}")
        print(f"Page: {document.metadata.get('page')}")
        print(f"Content: {document.page_content[:200]}")


if __name__ == "__main__":
    test_load_vector_store()
