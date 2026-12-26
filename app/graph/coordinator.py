
"""LangGraph coordinator for EV Companion."""

from typing import Literal
from typing_extensions import TypedDict

from langchain_core.messages import AIMessage, BaseMessage, HumanMessage, SystemMessage
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver
from langgraph.types import interrupt, Command

from app.models import get_chat_model
from app.agents.ownership_agent import OwnershipAgent
from app.agents.technical_agent import TechnicalAgent
from app.config.prompts import EV_COMPANION_SYSTEM_PROMPT


class ConversationState(TypedDict):
    """Shared state passed between graph nodes."""

    history: list[BaseMessage]
    route: str
    response: AIMessage
    approval_decision: bool


class EVCompanionCoordinator:
    """Coordinate specialist agents using conditional routing."""

    def __init__(self):
        self.model = get_chat_model()
        self.ownership_agent = OwnershipAgent(model=self.model)
        self.technical_agent = TechnicalAgent(model=self.model)

        self.graph = self._build_graph()

    def classify_query(self,history: list[BaseMessage]) -> Literal["ownership", "technical", "general", "safety"]:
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

        safety:
        Immediate vehicle safety concerns, battery overheating, smoke,
        fire, electrical hazards, brake failure and similar dangerous conditions.

        Return only one word: ownership, technical, general or safety.

        User query:
        {history[-1].content}
        """
        latest_query = history[-1].content.lower()

        safety_keywords = [
            "battery overheating",
            "battery swelling",
            "smoke",
            "fire",
            "burning smell",
            "burning odour",
            "hissing battery",
            "electric shock",
            "exposed high voltage",
            "sparks",
            "brake failure",
            "accident"
        ]

        if any(keyword in latest_query for keyword in safety_keywords):
            return "safety"
        
        result = self.model.invoke(prompt)
        route = result.content.strip().lower()

        if route not in {"ownership", "technical", "general", "safety"}:
            return "general"

        return route

    def human_approval_node(self, state: ConversationState):
        """Pause execution and request human acknowledgement."""

        decision = interrupt(
            {
                "type": "safety_escalation",
                "message": (
                    "A potentially safety-critical EV condition was identified. "
                    "Stop using the vehicle if it is unsafe, move away from "
                    "smoke, fire or unusual battery odours, and contact "
                    "emergency services or authorised EV assistance as appropriate."
                ),
                "question": (
                    "Would you like to continue with general, non-invasive "
                    "technical information?"
                )
            }
        )

        return {"approval_decision": bool(decision)}


    def escalation_node(self, state: ConversationState):
        """Handle the user's escalation decision."""

        if state["approval_decision"]:
            response_text = (
                "I can provide general, non-invasive information about the "
                "reported condition. However, do not attempt repairs, open "
                "the battery pack or handle high-voltage components. "
                "Arrange an inspection by an authorised EV service professional."
            )
        else:
            response_text = (
                "Understood. Please prioritise your safety and contact "
                "authorised EV assistance. Do not continue troubleshooting "
                "a potentially hazardous vehicle condition."
            )

        return {"response": AIMessage(content=response_text)}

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
            SystemMessage(EV_COMPANION_SYSTEM_PROMPT),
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
        builder.add_node("human_approval", self.human_approval_node)
        builder.add_node("escalation", self.escalation_node)

        builder.add_edge(START, "router")

        builder.add_conditional_edges(
            "router",
            self.route_request,
            {
                "ownership": "ownership",
                "technical": "technical",
                "general": "general",
                "safety": "human_approval"
            }
        )

        builder.add_edge("human_approval", "escalation")
        
        builder.add_edge("ownership", END)
        builder.add_edge("technical", END)
        builder.add_edge("general", END)
        builder.add_edge("escalation", END)

        checkpointer = MemorySaver()

        return builder.compile(checkpointer=checkpointer)

    def respond(self,history: list[BaseMessage],thread_id: str) -> AIMessage:
        """Execute the graph and return the generated response."""

        result = self.graph.invoke(
            {
                "history": history,
                "route": "general",
                "response": AIMessage(content=""),
                "approval_decision": False
            },
            config={
                "configurable": {
                    "thread_id": thread_id
                }
            }
        )

        return result["response"]

    def start(self,history: list[BaseMessage],thread_id: str):
        """Start a graph execution."""

        initial_state = {
            "history": history,
            "route": "general",
            "response": AIMessage(content=""),
            "approval_decision": False
        }

        config = {
            "configurable": {
                "thread_id": thread_id
            }
        }

        return self.graph.invoke(initial_state, config=config)


    def resume(self, decision: bool, thread_id: str):
        """Resume an interrupted graph execution."""

        config = {
            "configurable": {
                "thread_id": thread_id
            }
        }

        return self.graph.invoke(Command(resume=decision),config=config)
