
"""LangGraph coordinator for EV Companion."""

from typing import Literal
from typing_extensions import TypedDict

from langchain_core.messages import AIMessage, BaseMessage, HumanMessage
from langgraph.graph import StateGraph, START, END

from app.models import get_chat_model
from app.agents.ownership_agent import OwnershipAgent
from app.agents.technical_agent import TechnicalAgent
from app.services.conversation import EV_COMPANION_SYSTEM_PROMPT


class ConversationState(TypedDict):
    """Shared state passed between graph nodes."""

    history: list[BaseMessage]
    route: str
    response: AIMessage


class EVCompanionCoordinator:
    """Coordinate specialist agents using conditional routing."""

    def __init__(self):
        self.model = get_chat_model()
        self.ownership_agent = OwnershipAgent(model=self.model)
        self.technical_agent = TechnicalAgent(model=self.model)

        self.graph = self._build_graph()

    def classify_query(self,history: list[BaseMessage]) -> Literal["ownership", "technical", "general"]:
        """Classify the latest user query."""

        prompt = f"""
        Classify the user's latest query into exactly one category.

        ownership:
        Charging cost, driving range calculations, TCO and EV ownership economics.

        technical:
        BEV batteries, motors, charging technology, vehicle engineering,
        maintenance and technical troubleshooting.

        general:
        Greetings, general conversation and questions outside the above categories.

        Return only one word: ownership, technical or general.

        User query:
        {history[-1].content}
        """

        result = self.model.invoke(prompt)
        route = result.content.strip().lower()

        if route not in {"ownership", "technical", "general"}:
            return "general"

        return route

    def route_request(self, state: ConversationState) -> str:
        """Determine the next node based on query classification."""

        return state["route"]

    def router_node(self, state: ConversationState):
        """Select the appropriate processing route."""

        route = self.classify_query(state["history"])

        return {"route": route}

    def ownership_node(self, state: ConversationState):
        """Handle ownership-related queries."""

        response = self.ownership_agent.respond(state["history"])

        return {"response": response}

    def technical_node(self, state: ConversationState):
        """Handle BEV technical queries."""

        response = self.technical_agent.respond(state["history"])

        return {"response": response}

    def general_node(self, state: ConversationState):
        """Handle general conversational queries."""

        messages = [
            HumanMessage(
                content=(
                    "You are EV Companion, a helpful BEV-focused assistant. "
                    "Answer clearly and acknowledge uncertainty."
                )
            ),
            *state["history"]
        ]

        response = self.model.invoke(messages)

        return {"response": response}

    def _build_graph(self):
        """Build and compile the conditional workflow."""

        builder = StateGraph(ConversationState)

        builder.add_node("router", self.router_node)
        builder.add_node("ownership", self.ownership_node)
        builder.add_node("technical", self.technical_node)
        builder.add_node("general", self.general_node)

        builder.add_edge(START, "router")

        builder.add_conditional_edges(
            "router",
            self.route_request,
            {
                "ownership": "ownership",
                "technical": "technical",
                "general": "general"
            }
        )

        builder.add_edge("ownership", END)
        builder.add_edge("technical", END)
        builder.add_edge("general", END)

        return builder.compile()

    def respond(self, history: list[BaseMessage]) -> AIMessage:
        """Execute the graph and return the generated response."""

        result = self.graph.invoke(
            {
                "history": history,
                "route": "general",
                "response": AIMessage(content="")
            }
        )

        return result["response"]
