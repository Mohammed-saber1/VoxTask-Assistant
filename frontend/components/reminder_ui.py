import streamlit as st
import pandas as pd
from api_client import get_reminders, create_reminder, delete_reminder

def render_reminder_ui():
    st.header("⏰ Your Reminders")
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        st.subheader("Add Reminder")
        with st.form("rem_form"):
            r_text = st.text_input("Reminder Text")
            r_imp = st.selectbox("Importance", ["low", "medium", "high"])
            submit_rem = st.form_submit_button("Create Reminder")
            
            if submit_rem and r_text:
                res = create_reminder(r_text, r_imp)
                if res.status_code == 200:
                    st.success("Added!")
                    st.rerun()

        st.subheader("Actions")
        with st.form("rem_actions"):
            del_rem_id = st.number_input("Reminder ID to Delete", min_value=1, step=1)
            del_rem_btn = st.form_submit_button("Delete")
            if del_rem_btn:
                delete_reminder(del_rem_id)
                st.success("Deleted!")
                st.rerun()

    with col2:
        st.subheader("Current List")
        if st.button("Refresh Reminders", key="ref_rem"):
            pass
            
        data = get_reminders()
        if data:
            df = pd.DataFrame(data)
            st.dataframe(df, use_container_width=True, hide_index=True)
        else:
            st.info("No reminders found.")
