"""Dashboard application orchestrator.

Composes all Streamlit UI components into a tabbed dashboard layout.
This module is imported by the top-level ``streamlit_app.py`` entry
point.

Usage::

    streamlit run streamlit_app.py
"""

from __future__ import annotations

import streamlit as st

from dashboard.components.calendar_ui import render_calendar_ui
from dashboard.components.chat_ui import render_chat_ui
from dashboard.components.reminder_ui import render_reminder_ui
from dashboard.components.todo_ui import render_todo_ui
from dashboard.components.voice_ui import render_voice_ui


def run() -> None:
    """Configure the page and render all dashboard components."""
    st.set_page_config(
        page_title="Personal AI Assistant",
        page_icon="🤖",
        layout="wide",
    )

    st.title("🤖 Personal AI Assistant Dashboard")
    st.caption(
        "Manage your life with a local Ollama `llama3.2` model — "
        "chat naturally, create todos, set reminders, and schedule events."
    )

    # Sidebar: voice widget + navigation
    render_voice_ui()

    st.sidebar.title("🔌 Direct Endpoints")
    st.sidebar.markdown("Use the tabs to view and manage your structured data.")

    # Main content tabs
    tab_chat, tab_todo, tab_rem, tab_cal = st.tabs(
        ["💬 AI Chat", "📝 Todos", "⏰ Reminders", "📅 Calendar"]
    )

    with tab_chat:
        render_chat_ui()
    with tab_todo:
        render_todo_ui()
    with tab_rem:
        render_reminder_ui()
    with tab_cal:
        render_calendar_ui()
