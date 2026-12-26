from app.rag.embeddings import get_embeddings

def test_embeddings():
    embeddings = get_embeddings()

    text = "Electric vehicles use battery packs for energy storage."

    vector = embeddings.embed_query(text)

    assert len(vector) == 384

    print(f"\nEmbedding dimensions: {len(vector)}")
    print(f"First five values: {vector[:5]}")


if __name__ == "__main__":
    test_embeddings()
