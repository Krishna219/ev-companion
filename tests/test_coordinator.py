
"""Tests for the EV Companion LangGraph coordinator."""

from langchain_core.messages import AIMessage, HumanMessage

from app.graph.coordinator import EVCompanionCoordinator


def test_ownership_route():
    """Verify ownership queries reach the Ownership Agent."""

    coordinator = EVCompanionCoordinator()

    history = [
        HumanMessage(content="How much will it cost to charge a 60 kWh battery at 8 rupees per unit?")
    ]

    result = coordinator.graph.invoke(
        {
            "history": history,
            "route": "general",
            "response": AIMessage(content="")
        }
    )

    assert result["route"] == "ownership"
    assert isinstance(result["response"], AIMessage)
    assert "480" in result["response"].content


def test_technical_route():
    """Verify technical queries reach the Technical Agent."""

    coordinator = EVCompanionCoordinator()

    history = [
        HumanMessage(content="Explain how regenerative braking works in a BEV.")
    ]

    result = coordinator.graph.invoke(
        {
            "history": history,
            "route": "general",
            "response": AIMessage(content="")
        }
    )

    assert result["route"] == "technical"
    assert isinstance(result["response"], AIMessage)
    assert len(result["response"].content) > 0


def test_general_route():
    """Verify general queries reach the general response node."""

    coordinator = EVCompanionCoordinator()

    history = [
        HumanMessage(content="Hello, what can you help me with?")
    ]

    result = coordinator.graph.invoke(
        {
            "history": history,
            "route": "general",
            "response": AIMessage(content="")
        }
    )

    assert result["route"] == "general"
    assert isinstance(result["response"], AIMessage)
    assert len(result["response"].content) > 0
