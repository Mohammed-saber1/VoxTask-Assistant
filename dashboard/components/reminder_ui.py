"""Reminder management UI component.

Renders a two-column layout with a creation form + delete action on
the left and a live data table on the right.
"""

from __future__ import annotations

import pandas as pd
import streamlit as st

from dashboard.client import create_reminder, delete_reminder, get_reminders

_IMPORTANCE_BADGES = {
    "low": "🟢 Low",
    "medium": "🟡 Medium",
    "high": "🔴 High",
}


def render_reminder_ui() -> None:
    """Render the Reminders tab."""
    st.header("⏰ Your Reminders")

    col_form, col_table = st.columns([1, 2])

    # ── Left column ─────────────────────────────────────────────────────
    with col_form:
        st.subheader("Add Reminder")
        with st.form("rem_form", clear_on_submit=True):
            text = st.text_input("Reminder Text", placeholder="Call the dentist")
            importance = st.selectbox("Importance", ["low", "medium", "high"], index=1)
            submitted = st.form_submit_button("➕ Create Reminder", use_container_width=True)

            if submitted and text:
                res = create_reminder(text, importance)
                if res.status_code == 200:
                    st.success(f"✅ Reminder created ({_IMPORTANCE_BADGES[importance]})")
                    st.rerun()
                else:
                    st.error(f"Failed: {res.text}")

        st.subheader("Quick Actions")
        with st.form("rem_actions"):
            rem_id = st.number_input("Reminder ID to Delete", min_value=1, step=1)
            remove = st.form_submit_button("🗑 Delete", use_container_width=True)
            if remove:
                delete_reminder(rem_id)
                st.success(f"Reminder #{rem_id} deleted!")
                st.rerun()

    # ── Right column ────────────────────────────────────────────────────
    with col_table:
        st.subheader("Current List")
        st.button("🔄 Refresh", key="ref_rem")

        data = get_reminders()
        if data:
            df = pd.DataFrame(data)
            if "importance" in df.columns:
                df["importance"] = df["importance"].map(
                    lambda v: _IMPORTANCE_BADGES.get(v, v)
                )
            st.dataframe(df, use_container_width=True, hide_index=True)
        else:
            st.info("No reminders yet — create one or ask the assistant!")
