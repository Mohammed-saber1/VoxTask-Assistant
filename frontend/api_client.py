import json
import uuid
import requests
import streamlit as st

API_BASE_URL = "http://localhost:8000"

def build_vapi_request(function_name: str, args_dict: dict = None) -> dict:
    """Constructs the nested JSON structure expected by the Vapi webhooks."""
    if args_dict is None:
        args_dict = {}
        
    return {
        "message": {
            "toolCalls": [
                {
                    "id": f"call_{uuid.uuid4()}",
                    "function": {
                        "name": function_name,
                        "arguments": json.dumps(args_dict)
                    }
                }
            ]
        }
    }

def clean_tool_response(response_dict: dict) -> list:
    """Helper to extract the actual data from the VapiToolResponse nested structure."""
    try:
        if "results" in response_dict and len(response_dict["results"]) > 0:
            result = response_dict["results"][0].get("result")
            if result is None:
                return []
            # If it's already a list/dict (parsed by requests.json()), return directly
            if isinstance(result, (list, dict)):
                return result if isinstance(result, list) else [result]
            # If it's a JSON string, parse it
            if isinstance(result, str):
                parsed = json.loads(result)
                return parsed if isinstance(parsed, list) else [parsed]
    except Exception as e:
        st.error(f"Error parsing response: {e}")
    return []

def chat(message: str, session_id: str) -> str:
    """Send a natural language message to the Ollama chat endpoint."""
    response = requests.post(
        f"{API_BASE_URL}/chat/",
        json={"message": message, "session_id": session_id}
    )
    response.raise_for_status()
    return response.json().get("reply", "No reply received.")

def check_health() -> dict:
    """Check the health of the AI backend."""
    response = requests.get(f"{API_BASE_URL}/chat/health")
    response.raise_for_status()
    return response.json()

# --- Todo API ---
def create_todo(title: str, description: str = "") -> requests.Response:
    payload = build_vapi_request("createTodo", {"title": title, "description": description})
    return requests.post(f"{API_BASE_URL}/create_todo/", json=payload)

def complete_todo(todo_id: int) -> requests.Response:
    payload = build_vapi_request("completeTodo", {"id": todo_id})
    return requests.post(f"{API_BASE_URL}/complete_todo/", json=payload)

def delete_todo(todo_id: int) -> requests.Response:
    payload = build_vapi_request("deleteTodo", {"id": todo_id})
    return requests.post(f"{API_BASE_URL}/delete_todo/", json=payload)

def get_todos() -> list:
    payload = build_vapi_request("getTodos")
    response = requests.post(f"{API_BASE_URL}/get_todos/", json=payload)
    if response.status_code == 200:
        return clean_tool_response(response.json())
    return []

# --- Reminder API ---
def create_reminder(text: str, importance: str) -> requests.Response:
    payload = build_vapi_request("addReminder", {"reminder_text": text, "importance": importance})
    return requests.post(f"{API_BASE_URL}/add_reminder/", json=payload)

def delete_reminder(reminder_id: int) -> requests.Response:
    payload = build_vapi_request("deleteReminder", {"id": reminder_id})
    return requests.post(f"{API_BASE_URL}/delete_reminder/", json=payload)

def get_reminders() -> list:
    payload = build_vapi_request("getReminders")
    response = requests.post(f"{API_BASE_URL}/get_reminders/", json=payload)
    if response.status_code == 200:
        return clean_tool_response(response.json())
    return []

# --- Calendar API ---
def add_calendar_event(title: str, desc: str, start_dt_iso: str, end_dt_iso: str) -> requests.Response:
    payload = build_vapi_request("addCalendarEntry", {
        "title": title,
        "description": desc,
        "event_from": start_dt_iso,
        "event_to": end_dt_iso
    })
    return requests.post(f"{API_BASE_URL}/add_calendar_entry/", json=payload)

def delete_calendar_event(event_id: int) -> requests.Response:
    payload = build_vapi_request("deleteCalendarEntry", {"id": event_id})
    return requests.post(f"{API_BASE_URL}/delete_calendar_entry/", json=payload)

def get_calendar_events() -> list:
    payload = build_vapi_request("getCalendarEntries")
    response = requests.post(f"{API_BASE_URL}/get_calendar_entries/", json=payload)
    if response.status_code == 200:
        return clean_tool_response(response.json())
    return []
