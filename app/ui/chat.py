"""Streamlit chat interface for EV Companion."""

import streamlit as st
from langchain_core.messages import HumanMessage
from app.services.conversation import ConversationService

def initialize_session():
    """Initialize conversation state."""

    if "conversation" not in st.session_state:
        st.session_state.conversation = ConversationService()

    if "messages" not in st.session_state:
        st.session_state.messages = []

def main():
    st.set_page_config(
        page_title="EV Companion",
        #page_icon="",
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
            st.rerun()

    # Display previous conversation
    for message in st.session_state.messages:

        role = "user" if isinstance(message, HumanMessage) else "assistant"

        with st.chat_message(role):
            st.markdown(message.content)

    # Accept new user input
    if prompt := st.chat_input("Ask EV Companion..."):

        user_message = HumanMessage(content=prompt)
        st.session_state.messages.append(user_message)

        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                try:
                    response = st.session_state.conversation.respond(st.session_state.messages)
                    st.markdown(response.content)
                    st.session_state.messages.append(response)

                except Exception as error:
                    st.error(f"Unable to generate response: {error}")


if __name__ == "__main__":
    main()

