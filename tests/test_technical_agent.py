from langchain_core.messages import HumanMessage

from app.agents.technical_agent import TechnicalAgent

def test_technical_agent():
    agent = TechnicalAgent()

    history = [
        HumanMessage(content="Explain how regenerative braking works in a BEV.")
    ]

    response = agent.respond(history)

    assert response.content

    print("\nTechnical Agent Response:")
    print(response.content)

if __name__ == "__main__":
    test_technical_agent()
