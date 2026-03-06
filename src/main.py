"""Legacy entry point — redirects to api.main.

The application entry point has moved to ``api/main.py``.
Run with::

    uvicorn api.main:app --reload --host 0.0.0.0 --port 8000

This file exists only for backwards-compatibility; it re-exports
the ``app`` object so that ``uvicorn src.main:app`` still works.
"""

from api.main import app  # noqa: F401

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("api.main:app", host="0.0.0.0", port=8000, reload=True)