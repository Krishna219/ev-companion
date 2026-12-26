from app.rag.retrieval import retrieve_documents

def test_retrieve_documents():
    question = "How does regenerative braking work?"

    results = retrieve_documents(
        question=question,
        k=3
    )

    assert len(results) == 3

    for result in results:
        assert result["content"]
        assert result["source"]
        assert result["page"] is not None

        print(f"\nSource: {result['source']}")
        print(f"Page: {result['page']}")
        print(f"Distance: {result['score']:.4f}")
        print(f"Content: {result['content'][:200]}")


if __name__ == "__main__":
    test_retrieve_documents()
