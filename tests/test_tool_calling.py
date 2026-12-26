"""Experiment: LLM tool selection using Groq."""

import json

from langchain_core.messages import HumanMessage, SystemMessage, ToolMessage

from app.models import get_chat_model
from app.tools.ownership_tools import OWNERSHIP_TOOLS


def main():
    model = get_chat_model()

    # Make ownership tools available to the LLM.
    model_with_tools = model.bind_tools(OWNERSHIP_TOOLS)

    # Create a lookup dictionary for tool execution.
    tools_by_name = {tool.name: tool for tool in OWNERSHIP_TOOLS}

    messages = [
        SystemMessage(content="You are an EV ownership assistant. Use the available tools for numerical calculations."),
        HumanMessage(content="Calculate the charging cost for 45 kWh of energy at an electricity tariff of INR 8 per kWh. Use the charging cost tool."),
    ]
    
    # Step 1: Ask the LLM to process the request.
    ai_response = model_with_tools.invoke(messages)

    print("\nTool calls:")
    for tool_call in ai_response.tool_calls:
        print(f"Tool name: {tool_call['name']}")
        print(f"Arguments: {tool_call['args']}")
        print(f"Tool call ID: {tool_call['id']}")

    print(type(ai_response.tool_calls))
    print(type(ai_response.tool_calls[0]))
    print(type(ai_response.tool_calls[0]["args"]))
    print(ai_response.tool_calls[0]["args"]["energy_kwh"])

    # Add the LLM response to conversation history.
    messages.append(ai_response)

    # Step 2: Execute requested tools.
    for tool_call in ai_response.tool_calls:
        tool_name = tool_call["name"]
        tool_args = tool_call["args"]
        tool_call_id = tool_call["id"]

        print(f"\nExecuting tool: {tool_name}")
        print(f"Arguments: {tool_args}")

        selected_tool = tools_by_name[tool_name]

        tool_result = selected_tool.invoke(tool_args)

        print(f"Tool result: {tool_result}")

        # Step 3: Send execution result back to the LLM.
        tool_message = ToolMessage(content=json.dumps(tool_result),tool_call_id=tool_call_id)

        messages.append(tool_message)

    # Step 4: Ask the LLM to generate the final response.
    final_response = model_with_tools.invoke(messages)
    
    print("\nComplete AIMessage:")
    print(final_response)

    print("\nLLM response:")
    print(final_response.content)

if __name__ == "__main__":
    main()
