import streamlit as st
import pandas as pd
from api_client import get_todos, create_todo, complete_todo, delete_todo

def render_todo_ui():
    st.header("📝 Your Todos")
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        st.subheader("Add Todo")
        with st.form("todo_form"):
            t_title = st.text_input("Title")
            t_desc = st.text_area("Description (Optional)")
            submit_todo = st.form_submit_button("Create Todo")
            
            if submit_todo and t_title:
                res = create_todo(t_title, t_desc)
                if res.status_code == 200:
                    st.success("Added!")
                    st.rerun() # Refresh list
                else:
                    st.error(f"Failed: {res.text}")

        st.subheader("Actions")
        with st.form("tod_actions"):
            action_id = st.number_input("Todo ID", min_value=1, step=1)
            complete_btn = st.form_submit_button("Mark Completed")
            delete_btn = st.form_submit_button("Delete")
            
            if complete_btn:
                complete_todo(action_id)
                st.success(f"Todo {action_id} completed!")
                st.rerun()
                
            if delete_btn:
                delete_todo(action_id)
                st.success(f"Todo {action_id} deleted!")
                st.rerun()

    with col2:
        st.subheader("Current List")
        if st.button("Refresh Todos", key="ref_todo"):
            pass # Button just triggers a rerun naturally
            
        data = get_todos()
        if data:
            df = pd.DataFrame(data)
            st.dataframe(df, use_container_width=True, hide_index=True)
        else:
            st.info("No todos found.")
