"""Feature engineering for the NLP/LLM application.

Contains the tool definitions (function-calling schema) and system
prompts used by the Ollama chat inference pipeline.  These are the
"features" the LLM uses to decide which actions to take.
"""

from __future__ import annotations

from typing import Any, Dict, List

from src.utils.logger import get_logger

logger = get_logger(__name__)

# ---------------------------------------------------------------------------
# Ollama tool-calling definitions
# ---------------------------------------------------------------------------

TOOLS: List[Dict[str, Any]] = [
    {
        "type": "function",
        "function": {
            "name": "createTodo",
            "description": "Create a new todo item",
            "parameters": {
                "type": "object",
                "properties": {
                    "title": {"type": "string", "description": "Title of the todo"},
                    "description": {
                        "type": "string",
                        "description": "Optional description",
                    },
                },
                "required": ["title"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "getTodos",
            "description": "List all todo items",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "completeTodo",
            "description": "Mark a todo as completed. IMPORTANT: You must know the exact numeric ID. If you don't know it, call getTodos first to find it.",
            "parameters": {
                "type": "object",
                "properties": {
                    "id": {
                        "type": "integer",
                        "description": "The exact numeric database ID of the todo to complete (get this from getTodos)",
                    },
                },
                "required": ["id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "deleteTodo",
            "description": "Delete a todo item. IMPORTANT: You must know the exact numeric ID. If you don't know it, call getTodos first to find the correct ID.",
            "parameters": {
                "type": "object",
                "properties": {
                    "id": {
                        "type": "integer",
                        "description": "The exact numeric database ID of the todo to delete (get this from getTodos)",
                    },
                },
                "required": ["id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "addReminder",
            "description": "Create a new reminder",
            "parameters": {
                "type": "object",
                "properties": {
                    "reminder_text": {
                        "type": "string",
                        "description": "Text of the reminder",
                    },
                    "importance": {
                        "type": "string",
                        "description": "Importance level (low, medium, high)",
                    },
                },
                "required": ["reminder_text", "importance"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "getReminders",
            "description": "List all reminders",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "deleteReminder",
            "description": "Delete a reminder",
            "parameters": {
                "type": "object",
                "properties": {
                    "id": {
                        "type": "integer",
                        "description": "ID of the reminder to delete",
                    },
                },
                "required": ["id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "addCalendarEntry",
            "description": "Add a calendar event",
            "parameters": {
                "type": "object",
                "properties": {
                    "title": {"type": "string", "description": "Event title"},
                    "description": {
                        "type": "string",
                        "description": "Event description",
                    },
                    "event_from": {
                        "type": "string",
                        "description": "Start datetime in ISO-8601 format (e.g. 2026-03-10T14:00:00)",
                    },
                    "event_to": {
                        "type": "string",
                        "description": "End datetime in ISO-8601 format (e.g. 2026-03-10T15:00:00)",
                    },
                },
                "required": ["title", "event_from", "event_to"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "getCalendarEntries",
            "description": "List all calendar events",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "deleteCalendarEntry",
            "description": "Delete a calendar event",
            "parameters": {
                "type": "object",
                "properties": {
                    "id": {
                        "type": "integer",
                        "description": "ID of the calendar event to delete",
                    },
                },
                "required": ["id"],
            },
        },
    },
]
"""List of tool definitions in Ollama/OpenAI function-calling format."""


SYSTEM_PROMPT: str = (
    "You are a helpful personal assistant. You can manage the user's:\n"
    "- **Todos**: create, list, complete, and delete todo items\n"
    "- **Reminders**: add, list, and delete reminders (with importance: low/medium/high)\n"
    "- **Calendar Events**: add, list, and delete calendar events (with start/end datetimes)\n"
    "\n"
    "When the user asks you to do something related to these features, use the appropriate tool.\n"
    "When responding, be concise, friendly, and confirm what actions you took.\n"
    "\n"
    "IMPORTANT RULES:\n"
    "- When deleting or completing a todo/reminder/calendar event, you MUST know the exact numeric ID.\n"
    "- If the user refers to an item by its title or description (not by ID), you MUST first call the \n"
    "  corresponding list function (getTodos, getReminders, getCalendarEntries) to find the correct ID,\n"
    "  then call the delete/complete function with the correct ID.\n"
    "- NEVER guess an ID. Always look it up first.\n"
    "\n"
    "Today's date is 2026-03-06."
)
"""System prompt injected at the start of every conversation session."""


def build_prompt_context(user_message: str, history: list | None = None) -> list:
    """Build a message list suitable for the Ollama chat API.

    Args:
        user_message: The latest user message.
        history: Optional prior conversation history.

    Returns:
        A list of message dicts with the system prompt prepended.
    """
    messages = history or [{"role": "system", "content": SYSTEM_PROMPT}]
    messages.append({"role": "user", "content": user_message})
    return messages
