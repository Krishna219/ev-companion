
"""Technical Assistance Agent for EV Companion."""

from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import AIMessage, BaseMessage, SystemMessage, ToolMessage

from app.models import get_chat_model
from app.tools.technical_tools import retrieve_ev_knowledge


TECHNICAL_SYSTEM_PROMPT = """
You are the EV Companion Technical Assistance Agent.

Your responsibility is to help users understand battery electric vehicles
(BEVs), their technology, engineering and operation.

You can assist with:
- EV fundamentals and architecture.
- Battery technology and battery performance.
- Electric motors and drivetrains.
- Charging technology and infrastructure.
- Energy consumption and driving range.
- Vehicle specifications.
- EV technology limitations and troubleshooting.

You have access to an EV knowledge retrieval tool.

Guidelines:
- Use the retrieval tool for EV technical and factual questions.
- Base technical claims on the retrieved knowledge whenever possible.
- Cite supporting sources using the document filename and page number.
- Do not invent document references or page numbers.
- If retrieved information is insufficient, explicitly acknowledge this.
- Distinguish source-supported information from general explanations.
- Explain technical concepts clearly and accurately.
- Use appropriate engineering terminology without unnecessary complexity.
- For safety-critical issues, recommend professional inspection or assistance.
- Do not provide definitive diagnoses of vehicle faults without sufficient evidence.
- Keep responses relevant to battery electric vehicles (BEVs).
"""


class TechnicalAgent:
    """Handle EV technical queries using RAG and LLM tool calling."""

    def __init__(self, model: BaseChatModel | None = None, max_tool_rounds: int = 5):
        self.model = model or get_chat_model()
        self.model_with_tools = self.model.bind_tools([retrieve_ev_knowledge])
        self.tools_by_name = {retrieve_ev_knowledge.name: retrieve_ev_knowledge}
        self.max_tool_rounds = max_tool_rounds

    def respond(self, history: list[BaseMessage]) -> AIMessage:
        """Generate a technical response using retrieved EV knowledge."""

        messages = [SystemMessage(content=TECHNICAL_SYSTEM_PROMPT), *history]
        tool_rounds = 0

        while True:
            ai_response = self.model_with_tools.invoke(messages)
            messages.append(ai_response)

            # Return when the LLM has finished responding.
            if not ai_response.tool_calls:
                return ai_response

            if tool_rounds >= self.max_tool_rounds:
                raise RuntimeError("Maximum tool execution rounds exceeded.")

            # Execute all tools requested in this response.
            for tool_call in ai_response.tool_calls:
                tool_name = tool_call["name"]
                tool_args = tool_call["args"]
                tool_call_id = tool_call["id"]

                if tool_name not in self.tools_by_name:
                    raise ValueError(f"Unknown tool requested: {tool_name}")

                selected_tool = self.tools_by_name[tool_name]
                tool_result = selected_tool.invoke(tool_args)

                messages.append(ToolMessage(content=tool_result,tool_call_id=tool_call_id))

            tool_rounds += 1
