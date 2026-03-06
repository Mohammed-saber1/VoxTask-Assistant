import streamlit as st

def render_voice_ui():
    """Renders a link to open the Vapi Voice Assistant in a new browser tab.
    
    Embedding the Vapi SDK inside Streamlit via iframes causes infinite reloads
    because Streamlit re-renders the entire page on every state change, which
    destroys and recreates the iframe, reinitializing the Vapi SDK endlessly.
    
    The reliable solution is to serve the voice UI as a standalone page from
    the FastAPI backend and open it in a separate tab.
    """
    st.sidebar.title("🎙️ Voice Chat")
    st.sidebar.markdown(
        """
        Click the button below to open the **Voice Assistant** in a new tab.  
        It connects to the same backend and can manage your todos, reminders, and calendar!
        """
    )
    st.sidebar.link_button(
        "🎤 Open Voice Assistant",
        "http://localhost:8000/voice",
        use_container_width=True
    )
    st.sidebar.caption("Opens in a new browser tab for best microphone support.")

