import sys
from pathlib import Path

# Provide access to the api_client and components
root_dir = Path(__file__).parent.parent.absolute()
if str(root_dir) not in sys.path:
    sys.path.insert(0, str(root_dir))

import streamlit as st
from frontend.components.chat_ui import render_chat_ui
from frontend.components.todo_ui import render_todo_ui
from frontend.components.reminder_ui import render_reminder_ui
from frontend.components.calendar_ui import render_calendar_ui
from frontend.components.voice_ui import render_voice_ui

# --- Main App Configuration ---
st.set_page_config(page_title="Personal AI Assistant", page_icon="🤖", layout="wide")

st.title("🤖 Personal AI Assistant Dashboard")
st.markdown(
    """This dashboard connects to your local Ollama `llama3.2` model to manage your life.
    Use the chat or the direct data tabs below."""
)

# --- Render Sidebar & Voice ---
render_voice_ui()

st.sidebar.title("🔌 Direct Endpoints")
st.sidebar.markdown("Use these tabs to view your structured data directly.")

# --- Render Main Tabs ---
tab1, tab2, tab3, tab4 = st.tabs(["💬 AI Chat", "📝 Todos", "⏰ Reminders", "📅 Calendar"])

with tab1:
    render_chat_ui()

with tab2:
    render_todo_ui()

with tab3:
    render_reminder_ui()

with tab4:
    render_calendar_ui()
