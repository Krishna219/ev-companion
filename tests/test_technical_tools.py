from app.tools.technical_tools import retrieve_ev_knowledge

def test_retrieve_ev_knowledge():
    question = "How does regenerative braking work?"

    result = retrieve_ev_knowledge.invoke(
        {"question": question}
    )

    assert result
    assert "Source 1:" in result
    assert "Document:" in result
    assert "Page:" in result

    print("\nRetrieved knowledge:")
    print(result)


if __name__ == "__main__":
    test_retrieve_ev_knowledge()
