"""Voice Assistant sidebar widget.

Renders a sidebar link that opens the standalone Vapi Voice UI
served by the FastAPI ``/voice`` endpoint in a new browser tab.

.. note::
   The Vapi SDK cannot be embedded inside Streamlit via iframes
   because Streamlit's re-render cycle destroys and re-creates the
   iframe on every state change, causing infinite SDK reinitialisation.
   A standalone page is the reliable solution.
"""

from __future__ import annotations

import streamlit as st


def render_voice_ui() -> None:
    """Render the Voice Assistant sidebar widget."""
    st.sidebar.title("🎙️ Voice Chat")
    st.sidebar.markdown(
        "Click below to open the **Voice Assistant** in a new tab.  \n"
        "It connects to the same backend and can manage your todos, "
        "reminders, and calendar!"
    )
    st.sidebar.link_button(
        "🎤 Open Voice Assistant",
        "http://localhost:8000/voice",
        use_container_width=True,
    )
    st.sidebar.caption(
        "Opens in a new browser tab for best microphone support."
    )
