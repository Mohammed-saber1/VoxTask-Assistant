"""HTTP client for the Personal Assistant FastAPI backend.

Provides typed, documented functions for every API endpoint so that
Streamlit components never make raw ``requests`` calls directly.

Usage::

    from dashboard.client import chat, get_todos, create_todo
"""

from __future__ import annotations

import json
import uuid
from typing import Any, Dict, List, Optional

import requests
import streamlit as st

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

API_BASE_URL: str = "http://localhost:8000"
"""Base URL for the FastAPI backend (override before import if needed)."""


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------


def _build_vapi_request(function_name: str, args: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Build a Vapi-style tool-call request payload.

    The FastAPI webhook routes expect this nested structure even when
    called from the Streamlit frontend.

    Args:
        function_name: Name of the backend tool function.
        args: Keyword arguments for the tool (serialised to JSON).

    Returns:
        A ready-to-POST dictionary.
    """
    return {
        "message": {
            "toolCalls": [
                {
                    "id": f"call_{uuid.uuid4()}",
                    "function": {
                        "name": function_name,
                        "arguments": json.dumps(args or {}),
                    },
                }
            ]
        }
    }


def _extract_result(response_dict: Dict[str, Any]) -> List[Any]:
    """Extract the data payload from a ``ToolResponse`` envelope.

    Args:
        response_dict: The JSON body returned by a webhook endpoint.

    Returns:
        A list of result items (may be empty on failure).
    """
    try:
        results = response_dict.get("results", [])
        if results:
            result = results[0].get("result")
            if result is None:
                return []
            if isinstance(result, (list, dict)):
                return result if isinstance(result, list) else [result]
            if isinstance(result, str):
                parsed = json.loads(result)
                return parsed if isinstance(parsed, list) else [parsed]
    except Exception as exc:
        st.error(f"Error parsing API response: {exc}")
    return []


def _post(endpoint: str, payload: Dict[str, Any]) -> requests.Response:
    """POST to the FastAPI backend and return the raw response.

    Args:
        endpoint: URL path (e.g. ``/create_todo/``).
        payload: JSON body.

    Returns:
        The ``requests.Response`` object.
    """
    return requests.post(f"{API_BASE_URL}{endpoint}", json=payload)


# ---------------------------------------------------------------------------
# Chat
# ---------------------------------------------------------------------------


def chat(message: str, session_id: str) -> str:
    """Send a natural language message to the Ollama chat endpoint.

    Args:
        message: User message text.
        session_id: Conversation session identifier.

    Returns:
        The assistant's reply string.

    Raises:
        requests.HTTPError: On non-2xx responses.
    """
    response = requests.post(
        f"{API_BASE_URL}/chat/",
        json={"message": message, "session_id": session_id},
    )
    response.raise_for_status()
    return response.json().get("reply", "No reply received.")


def check_health() -> Dict[str, Any]:
    """Check backend health / Ollama connectivity.

    Returns:
        A dictionary with ``status``, ``model``, and ``base_url`` keys.
    """
    response = requests.get(f"{API_BASE_URL}/chat/health")
    response.raise_for_status()
    return response.json()


# ---------------------------------------------------------------------------
# Todos
# ---------------------------------------------------------------------------


def create_todo(title: str, description: str = "") -> requests.Response:
    """Create a new todo item.

    Args:
        title: Todo title.
        description: Optional longer description.
    """
    return _post("/create_todo/", _build_vapi_request("createTodo", {"title": title, "description": description}))


def complete_todo(todo_id: int) -> requests.Response:
    """Mark a todo as completed.

    Args:
        todo_id: Database ID of the todo.
    """
    return _post("/complete_todo/", _build_vapi_request("completeTodo", {"id": todo_id}))


def delete_todo(todo_id: int) -> requests.Response:
    """Delete a todo item.

    Args:
        todo_id: Database ID of the todo.
    """
    return _post("/delete_todo/", _build_vapi_request("deleteTodo", {"id": todo_id}))


def get_todos() -> List[Dict[str, Any]]:
    """Fetch all todo items.

    Returns:
        A list of todo dictionaries.
    """
    response = _post("/get_todos/", _build_vapi_request("getTodos"))
    return _extract_result(response.json()) if response.status_code == 200 else []


# ---------------------------------------------------------------------------
# Reminders
# ---------------------------------------------------------------------------


def create_reminder(text: str, importance: str) -> requests.Response:
    """Create a new reminder.

    Args:
        text: Reminder content.
        importance: One of ``low``, ``medium``, or ``high``.
    """
    return _post("/add_reminder/", _build_vapi_request("addReminder", {"reminder_text": text, "importance": importance}))


def delete_reminder(reminder_id: int) -> requests.Response:
    """Delete a reminder.

    Args:
        reminder_id: Database ID of the reminder.
    """
    return _post("/delete_reminder/", _build_vapi_request("deleteReminder", {"id": reminder_id}))


def get_reminders() -> List[Dict[str, Any]]:
    """Fetch all reminders.

    Returns:
        A list of reminder dictionaries.
    """
    response = _post("/get_reminders/", _build_vapi_request("getReminders"))
    return _extract_result(response.json()) if response.status_code == 200 else []


# ---------------------------------------------------------------------------
# Calendar Events
# ---------------------------------------------------------------------------


def add_calendar_event(
    title: str, description: str, start_iso: str, end_iso: str
) -> requests.Response:
    """Create a new calendar event.

    Args:
        title: Event title.
        description: Event description.
        start_iso: Start datetime in ISO-8601 format.
        end_iso: End datetime in ISO-8601 format.
    """
    return _post(
        "/add_calendar_entry/",
        _build_vapi_request("addCalendarEntry", {
            "title": title, "description": description,
            "event_from": start_iso, "event_to": end_iso,
        }),
    )


def delete_calendar_event(event_id: int) -> requests.Response:
    """Delete a calendar event.

    Args:
        event_id: Database ID of the event.
    """
    return _post("/delete_calendar_entry/", _build_vapi_request("deleteCalendarEntry", {"id": event_id}))


def get_calendar_events() -> List[Dict[str, Any]]:
    """Fetch all calendar events.

    Returns:
        A list of event dictionaries.
    """
    response = _post("/get_calendar_entries/", _build_vapi_request("getCalendarEntries"))
    return _extract_result(response.json()) if response.status_code == 200 else []
