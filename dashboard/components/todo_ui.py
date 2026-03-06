"""Todo management UI component.

Renders a two-column layout with a creation form + actions on the
left and a live data table on the right.
"""

from __future__ import annotations

import pandas as pd
import streamlit as st

from dashboard.client import complete_todo, create_todo, delete_todo, get_todos


def render_todo_ui() -> None:
    """Render the Todos tab."""
    st.header("📝 Your Todos")

    col_form, col_table = st.columns([1, 2])

    # ── Left column: create + actions ───────────────────────────────────
    with col_form:
        st.subheader("Add Todo")
        with st.form("todo_form", clear_on_submit=True):
            title = st.text_input("Title", placeholder="Buy groceries")
            desc = st.text_area("Description (optional)", height=68)
            submitted = st.form_submit_button("➕ Create Todo", use_container_width=True)

            if submitted and title:
                res = create_todo(title, desc)
                if res.status_code == 200:
                    st.success(f"✅ Todo **{title}** created!")
                    st.rerun()
                else:
                    st.error(f"Failed: {res.text}")

        st.subheader("Quick Actions")
        with st.form("todo_actions"):
            todo_id = st.number_input("Todo ID", min_value=1, step=1)
            col_a, col_b = st.columns(2)
            with col_a:
                mark_done = st.form_submit_button("✔ Complete", use_container_width=True)
            with col_b:
                remove = st.form_submit_button("🗑 Delete", use_container_width=True)

            if mark_done:
                res = complete_todo(todo_id)
                if res.status_code == 200:
                    st.success(f"Todo #{todo_id} marked complete!")
                    st.rerun()
                elif res.status_code == 404:
                    st.error(f"Todo #{todo_id} not found. Check the ID and try again.")
                else:
                    st.error(f"Failed to complete todo #{todo_id}: {res.text}")
            if remove:
                res = delete_todo(todo_id)
                if res.status_code == 200:
                    st.success(f"Todo #{todo_id} deleted!")
                    st.rerun()
                elif res.status_code == 404:
                    st.error(f"Todo #{todo_id} not found. Check the ID and try again.")
                else:
                    st.error(f"Failed to delete todo #{todo_id}: {res.text}")

    # ── Right column: data table ────────────────────────────────────────
    with col_table:
        st.subheader("Current List")
        st.button("🔄 Refresh", key="ref_todo")

        data = get_todos()
        if data:
            df = pd.DataFrame(data)

            # Clean up description: replace None / empty with "—"
            if "description" in df.columns:
                df["description"] = df["description"].fillna("—").replace("", "—")

            # Add status column for visual clarity
            if "completed" in df.columns:
                df["Status"] = df["completed"].map({True: "✅ Done", False: "⏳ Pending"})

            # Rename and reorder columns for a clean display
            display_cols = {}
            if "id" in df.columns:
                display_cols["id"] = "ID"
            if "title" in df.columns:
                display_cols["title"] = "Title"
            if "description" in df.columns:
                display_cols["description"] = "Description"
            if "Status" in df.columns:
                display_cols["Status"] = "Status"

            df_display = df.rename(columns=display_cols)
            shown_cols = [v for v in display_cols.values() if v in df_display.columns]
            st.dataframe(df_display[shown_cols], use_container_width=True, hide_index=True)
        else:
            st.info("No todos yet — create one from the left panel or via chat!")
