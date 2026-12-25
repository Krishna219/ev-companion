
from langchain_core.messages import HumanMessage, AIMessage

from app.services.conversation import ConversationService


def main():
    conversation = ConversationService()

    history = []

    # First interaction
    history.append(HumanMessage(content="What is regenerative braking?"))

    response = conversation.respond(history)

    print("\nEV Companion:", response.content)

    history.append(response)

    # Follow-up interaction
    history.append(HumanMessage(content="Does it work at highway speeds?"))

    response = conversation.respond(history)

    print("\nEV Companion:", response.content)


if __name__ == "__main__":
    main()

