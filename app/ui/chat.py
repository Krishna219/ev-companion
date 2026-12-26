
"""Streamlit chat interface for EV Companion."""

from uuid import uuid4

import streamlit as st
from langchain_core.messages import AIMessage, HumanMessage

from app.services.conversation import ConversationService
from app.config.logging_config import configure_logging

import re

def normalize_math_delimiters(content: str) -> str:
    """Convert LaTeX delimiters to Streamlit-compatible Markdown."""

    content = re.sub(r"\\\[", "$$", content)
    content = re.sub(r"\\\]", "$$", content)

    content = re.sub(r"\\\(", "$", content)
    content = re.sub(r"\\\)", "$", content)

    return content

def initialize_session():
    """Initialize conversation state."""

    if "conversation" not in st.session_state:
        st.session_state.conversation = ConversationService()

    if "messages" not in st.session_state:
        st.session_state.messages = []

    if "thread_id" not in st.session_state:
        st.session_state.thread_id = uuid4().hex

    if "pending_approval" not in st.session_state:
        st.session_state.pending_approval = None


def process_approval(decision: bool):
    """Resume an interrupted graph with the user's decision."""

    try:
        result = st.session_state.conversation.resume(
            decision=decision,
            thread_id=st.session_state.thread_id
        )

        response = result["response"]
        st.session_state.messages.append(response)
        st.session_state.pending_approval = None

    except Exception as error:
        st.error(f"Unable to resume conversation: {error}")


def main():

    configure_logging()
    
    st.set_page_config(
        page_title="EV Companion",
        layout="centered",
    )

    st.title("EV Companion")
    st.caption("Your Battery Electric Vehicle assistant")

    initialize_session()

    # Sidebar
    with st.sidebar:
        st.header("EV Companion")
        st.caption("BEV Knowledge and Ownership Assistant")

        if st.button("Clear conversation", use_container_width=True):
            st.session_state.messages = []
            st.session_state.pending_approval = None
            st.session_state.thread_id = uuid4().hex
            st.rerun()

    # Display previous conversation
    for message in st.session_state.messages:

        role = "user" if isinstance(message, HumanMessage) else "assistant"

        with st.chat_message(role):
            st.markdown(normalize_math_delimiters(message.content))

    # Accept new user input
    if prompt := st.chat_input(
        "Ask EV Companion...",
        disabled=st.session_state.pending_approval is not None
    ):

        user_message = HumanMessage(content=prompt)
        st.session_state.messages.append(user_message)

        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                try:
                    result = st.session_state.conversation.start(
                        history=st.session_state.messages,
                        thread_id=st.session_state.thread_id
                    )

                    if "__interrupt__" in result:
                        interrupt_data = result["__interrupt__"][0].value

                        st.session_state.pending_approval = interrupt_data

                    else:
                        response = result["response"]
                        st.markdown(normalize_math_delimiters(response.content))
                        st.session_state.messages.append(response)

                except Exception as error:
                    st.error(f"Unable to generate response: {error}")

    # Display human approval request when the graph is interrupted
    if st.session_state.pending_approval is not None:

        approval = st.session_state.pending_approval

        with st.chat_message("assistant"):
            st.warning(approval["message"])
            st.markdown(approval["question"])

            col1, col2 = st.columns(2)

            with col1:
                if st.button(
                    "Continue",
                    type="primary",
                    use_container_width=True
                ):
                    process_approval(decision=True)
                    st.rerun()

            with col2:
                if st.button(
                    "Decline",
                    use_container_width=True
                ):
                    process_approval(decision=False)
                    st.rerun()


if __name__ == "__main__":
    main()
