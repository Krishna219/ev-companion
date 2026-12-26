from pathlib import Path

from app.knowledge.pdf_loader import load_pdf, load_all_pdfs

def test_load_pdf():
    pdf_path = Path("data/sample_documents/electric_vehicles.pdf")

    documents = load_pdf(str(pdf_path))

    assert len(documents) > 0

    for document in documents:
        assert document.page_content
        assert "source" in document.metadata
        assert "page" in document.metadata

    print(f"\nPages loaded: {len(documents)}")


def test_load_all_pdfs():
    data_directory = Path("data/sample_documents")

    documents = load_all_pdfs(str(data_directory))

    assert len(documents) == 340

    print(f"\nTotal pages loaded: {len(documents)}")


if __name__ == "__main__":
    test_load_pdf()
    test_load_all_pdfs()
