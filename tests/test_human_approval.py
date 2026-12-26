"""Tests for EV Companion human approval workflow."""

from langchain_core.messages import HumanMessage
from langgraph.types import Command

from app.graph.coordinator import EVCompanionCoordinator


def test_human_approval_pause_and_resume():
    """Verify that a safety query pauses and resumes."""

    coordinator = EVCompanionCoordinator()

    thread_id = "safety-test-001"

    history = [
        HumanMessage(content="My EV battery is overheating and producing smoke.")
    ]

    result = coordinator.start(history=history,thread_id=thread_id)

    assert "__interrupt__" in result
    assert len(result["__interrupt__"]) == 1

    resumed_result = coordinator.resume(decision=True,thread_id=thread_id)

    assert resumed_result["approval_decision"] is True
    assert "authorised EV service professional" in (resumed_result["response"].content)
    
def test_human_declines_technical_guidance():
    """Verify the graph handles a declined approval."""

    coordinator = EVCompanionCoordinator()
    thread_id = "safety-test-002"

    history = [
        HumanMessage(content="My EV battery is smoking.")
    ]

    result = coordinator.start(history=history,thread_id=thread_id)

    assert "__interrupt__" in result

    resumed_result = coordinator.resume(decision=False,thread_id=thread_id)

    assert resumed_result["approval_decision"] is False
    assert "prioritise your safety" in (resumed_result["response"].content)
