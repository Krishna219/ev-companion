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
