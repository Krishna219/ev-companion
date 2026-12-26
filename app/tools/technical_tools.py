from langchain_core.tools import tool

from app.rag.retrieval import retrieve_documents

@tool
def retrieve_ev_knowledge(question: str) -> str:
    """Retrieve relevant EV technical knowledge from the EV Companion
    knowledge base. Use this tool for questions about EV technology,
    batteries, charging, drivetrains, vehicle specifications and
    energy consumption.
    """

    results = retrieve_documents(question=question,k=3)

    if not results:
        return "No relevant information found in the EV knowledge base."

    context = []

    for index, result in enumerate(results, start=1):
        context.append(
            f"Source {index}:\n"
            f"Document: {result['source']}\n"
            f"Page: {result['page']}\n"
            f"Content:\n{result['content']}\n"
        )

    return "\n---\n".join(context)
