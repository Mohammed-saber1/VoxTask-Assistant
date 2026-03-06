"""Calendar event management UI component.

Renders a two-column layout with a date/time-picker creation form
on the left and a formatted event table on the right.
"""

from __future__ import annotations

import pandas as pd
import streamlit as st

from dashboard.client import add_calendar_event, delete_calendar_event, get_calendar_events


def render_calendar_ui() -> None:
    """Render the Calendar tab."""
    st.header("📅 Your Calendar")

    col_form, col_table = st.columns([1, 2])

    # ── Left column ─────────────────────────────────────────────────────
    with col_form:
        st.subheader("Add Event")
        with st.form("cal_form", clear_on_submit=True):
            title = st.text_input("Event Title", placeholder="Team standup")
            description = st.text_area("Description (optional)", height=68)
            date = st.date_input("Date")
            col_s, col_e = st.columns(2)
            with col_s:
                start_time = st.time_input("Start")
            with col_e:
                end_time = st.time_input("End")
            submitted = st.form_submit_button("➕ Add Event", use_container_width=True)

            if submitted and title:
                start_iso = f"{date}T{start_time.strftime('%H:%M:%S')}"
                end_iso = f"{date}T{end_time.strftime('%H:%M:%S')}"
                res = add_calendar_event(title, description, start_iso, end_iso)
                if res.status_code == 200:
                    st.success(f"✅ Event **{title}** added!")
                    st.rerun()
                else:
                    st.error(f"Failed: {res.text}")

        st.subheader("Quick Actions")
        with st.form("cal_actions"):
            event_id = st.number_input("Event ID to Delete", min_value=1, step=1)
            remove = st.form_submit_button("🗑 Delete", use_container_width=True)
            if remove:
                delete_calendar_event(event_id)
                st.success(f"Event #{event_id} deleted!")
                st.rerun()

    # ── Right column ────────────────────────────────────────────────────
    with col_table:
        st.subheader("Upcoming Events")
        st.button("🔄 Refresh", key="ref_cal")

        data = get_calendar_events()
        if data:
            df = pd.DataFrame(data)
            # Pretty-format datetime columns
            if "from" in df.columns:
                df["from"] = pd.to_datetime(df["from"], errors="coerce").dt.strftime("%Y-%m-%d %H:%M")
            if "to" in df.columns:
                df["to"] = pd.to_datetime(df["to"], errors="coerce").dt.strftime("%H:%M")
            st.dataframe(df, use_container_width=True, hide_index=True)
        else:
            st.info("No events scheduled — add one or ask your assistant!")
