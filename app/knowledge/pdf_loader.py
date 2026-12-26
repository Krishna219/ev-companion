from pathlib import Path
from langchain_community.document_loaders import PyPDFLoader

def load_pdf(file_path: str):
    """Load a PDF and return LangChain Document objects."""

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"PDF not found: {path}")

    loader = PyPDFLoader(str(path))
    documents = loader.load()

    return documents

def load_all_pdfs(directory: str):
    """Load all PDFs from a directory."""

    pdf_files = list(Path(directory).glob("*.pdf"))

    if not pdf_files:
        raise FileNotFoundError("No PDF files found.")

    all_documents = []

    for pdf_file in pdf_files:
        documents = load_pdf(str(pdf_file))
        all_documents.extend(documents)

        print(
            f"Loaded: {pdf_file.name} | "
            f"Pages: {len(documents)}"
        )

    return all_documents
    
