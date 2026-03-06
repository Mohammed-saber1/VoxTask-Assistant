"""Chat UI component.

Renders a conversational chat interface connected to the Ollama
backend, with persistent session state and a sidebar health check.
"""

from __future__ import annotations

import uuid

import streamlit as st

from dashboard.client import chat, check_health


def _init_session() -> None:
    """Initialise chat session state if not already set."""
    if "session_id" not in st.session_state:
        st.session_state.session_id = f"st-{uuid.uuid4().hex[:8]}"
    if "messages" not in st.session_state:
        st.session_state.messages = []


def render_chat_ui() -> None:
    """Render the AI chat tab.

    Displays a scrollable message container, a chat input bar, and a
    sidebar button for checking Ollama health.
    """
    st.header("💬 Talk to your Assistant")
    st.caption(
        "Ask the AI to create todos, set reminders, or manage your calendar. "
        "Powered locally by Ollama `llama3.2`."
    )

    _init_session()

    # Scrollable message container
    container = st.container(height=500)
    with container:
        for msg in st.session_state.messages:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])

    # Chat input bar
    if prompt := st.chat_input("E.g., Remind me to call John tomorrow at 5 pm"):
        st.session_state.messages.append({"role": "user", "content": prompt})

        with container:
            with st.chat_message("user"):
                st.markdown(prompt)

        with st.spinner("🤖 Thinking…"):
            try:
                reply = chat(prompt, st.session_state.session_id)
                st.session_state.messages.append(
                    {"role": "assistant", "content": reply}
                )
                st.rerun()
            except Exception as exc:
                st.error(f"Connection failed: {exc}. Is the FastAPI server running?")

    # Sidebar health check
    with st.sidebar:
        st.divider()
        st.subheader("System Health")
        if st.button("🔍 Check Backend", key="health_btn"):
            try:
                res = check_health()
                st.success(f"Connected — model: **{res.get('model')}**")
            except Exception:
                st.error("Cannot reach FastAPI backend on port 8000.")
