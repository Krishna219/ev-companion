from pathlib import Path

from app.knowledge.pdf_loader import load_all_pdfs
from app.knowledge.chunker import chunk_documents


def test_chunk_documents():
    data_directory = Path("data/sample_documents")

    documents = load_all_pdfs(str(data_directory))
    chunks = chunk_documents(documents)

    assert len(documents) > 0
    assert len(chunks) > 0

    for chunk in chunks:
        assert len(chunk.page_content) <= 1000
        assert "source" in chunk.metadata
        assert "page" in chunk.metadata

    print(f"\nOriginal pages: {len(documents)}")
    print(f"Generated chunks: {len(chunks)}")


if __name__ == "__main__":
    test_chunk_documents()
