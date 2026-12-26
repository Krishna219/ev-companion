"""Conversational service for EV Companion."""

from langchain_core.messages import AIMessage, BaseMessage
from app.graph.coordinator import EVCompanionCoordinator

class ConversationService:
    """Manage EV Companion conversations through LangGraph."""

    def __init__(self):
        self.coordinator = EVCompanionCoordinator()

    def respond(self, history: list[BaseMessage]) -> AIMessage:
        """Generate a response using the LangGraph coordinator."""

        return self.coordinator.respond(history)

    def start(self, history, thread_id):
        return self.coordinator.start(history=history,thread_id=thread_id)

    def resume(self, decision, thread_id):
        return self.coordinator.resume(decision=decision,thread_id=thread_id)
