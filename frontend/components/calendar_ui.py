import streamlit as st
import pandas as pd
from api_client import get_calendar_events, add_calendar_event, delete_calendar_event

def render_calendar_ui():
    st.header("📅 Your Calendar")
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        st.subheader("Add Event")
        with st.form("cal_form"):
            c_title = st.text_input("Event Title")
            c_desc = st.text_area("Description")
            c_date = st.date_input("Date")
            c_start = st.time_input("Start Time")
            c_end = st.time_input("End Time")
            submit_cal = st.form_submit_button("Add Event")
            
            if submit_cal and c_title:
                start_dt = f"{c_date}T{c_start.strftime('%H:%M:%S')}"
                end_dt = f"{c_date}T{c_end.strftime('%H:%M:%S')}"
                res = add_calendar_event(c_title, c_desc, start_dt, end_dt)
                if res.status_code == 200:
                    st.success("Added!")
                    st.rerun()

        st.subheader("Actions")
        with st.form("cal_actions"):
            del_cal_id = st.number_input("Event ID to Delete", min_value=1, step=1)
            del_cal_btn = st.form_submit_button("Delete")
            if del_cal_btn:
                delete_calendar_event(del_cal_id)
                st.success("Deleted!")
                st.rerun()

    with col2:
        st.subheader("Upcoming Events")
        if st.button("Refresh Calendar", key="ref_cal"):
            pass
            
        data = get_calendar_events()
        if data:
            df = pd.DataFrame(data)
            # Make the datetime strings look a bit nicer
            if "from" in df.columns:
                df["from"] = pd.to_datetime(df["from"]).dt.strftime('%Y-%m-%d %H:%M')
            if "to" in df.columns:
                df["to"] = pd.to_datetime(df["to"]).dt.strftime('%H:%M')
                
            st.dataframe(df, use_container_width=True, hide_index=True)
        else:
            st.info("No calendar events found.")
