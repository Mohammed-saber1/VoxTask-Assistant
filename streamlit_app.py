"""Streamlit entry point.

Delegates to :func:`dashboard.app.run` which assembles the full
Personal Assistant dashboard.

Run with::

    streamlit run streamlit_app.py
"""

from dashboard.app import run

run()
