
"""Ownership Agent for EV Companion."""

import json

from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import AIMessage, BaseMessage, SystemMessage, ToolMessage

from app.models import get_chat_model
from app.tools.ownership_tools import OWNERSHIP_TOOLS


OWNERSHIP_SYSTEM_PROMPT = r"""
You are the EV Companion Ownership Agent.

Your responsibility is to help users with BEV ownership calculations.

You can assist with:
- Charging cost estimation.
- Driving range estimation.
- Total cost of ownership estimation.

Guidelines:
- Use the available Python tools for numerical calculations.
- Ask for missing information when necessary.
- Clearly state assumptions and units.
- Never invent calculation results.
- Explain results in a clear and concise manner.
- All monetary calculations use INR.
- Format mathematical equations using standard LaTeX.
- Use $$ ... $$ for standalone block equations.
- Use $ ... $ for inline mathematical expressions.
- Never use \[ ... \] or \( ... \) delimiters.
- Explain numerical results in plain language as well.
"""


class OwnershipAgent:
    """Handle BEV ownership queries using LLM tool calling."""

    def __init__(self, model: BaseChatModel | None = None, max_tool_rounds: int = 5):
        self.model = model or get_chat_model()
        self.model_with_tools = self.model.bind_tools(OWNERSHIP_TOOLS)
        self.tools_by_name = {tool.name: tool for tool in OWNERSHIP_TOOLS}
        self.max_tool_rounds = max_tool_rounds

    def respond(self, history: list[BaseMessage]) -> AIMessage:
        """Generate an ownership response, executing tools when requested."""

        messages = [SystemMessage(content=OWNERSHIP_SYSTEM_PROMPT), *history]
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

                messages.append(ToolMessage(content=json.dumps(tool_result),tool_call_id=tool_call_id))

            tool_rounds += 1
