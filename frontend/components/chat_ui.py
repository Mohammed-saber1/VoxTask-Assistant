import streamlit as st
import uuid
from api_client import chat, check_health

def initialize_chat_session():
    if "session_id" not in st.session_state:
        st.session_state.session_id = "st-session-" + str(uuid.uuid4())[:8]
    if "messages" not in st.session_state:
        st.session_state.messages = []

def render_chat_ui():
    st.header("💬 Talk to your Assistant")
    st.markdown("Ask the AI to create todos, set reminders, or block your calendar. It uses local `llama3.2` to process your requests securely.")
    
    initialize_chat_session()

    # Layout for chat interface
    chat_container = st.container(height=500)
    
    with chat_container:
        for message in st.session_state.messages:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])

    # Input area
    if prompt := st.chat_input("E.g., Remind me to call John tomorrow at 5pm"):
        
        st.session_state.messages.append({"role": "user", "content": prompt})
        
        # Display user message immediately
        with chat_container:
            with st.chat_message("user"):
                st.markdown(prompt)

        # Send to API
        with st.spinner("🤖 Thinking..."):
            try:
                reply = chat(prompt, st.session_state.session_id)
                st.session_state.messages.append({"role": "assistant", "content": reply})
                
                # Rerun to show new message and update any state on other tabs
                st.rerun()
            except Exception as e:
                st.error(f"Connection failed: {e}. Is the FastAPI server running?")

    # Health check sidebar status
    with st.sidebar:
        st.divider()
        st.subheader("System Health")
        if st.button("Check Backend Connection"):
            try:
                 res = check_health()
                 st.success(f"Connected! Model: {res.get('model')}")
            except:
                 st.error("Cannot connect to FastAPI backend on port 8000")
