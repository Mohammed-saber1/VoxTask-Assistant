import logging
import json
from typing import Dict, Any, Optional

from ollama import Client

from src.config.settings import OllamaSettings
from src.models.base import SessionLocal
from src.models.entities.todo import Todo
from src.models.entities.reminder import Reminder
from src.models.entities.calendar_event import CalendarEvent
from src.repositories.todo_repository import TodoRepository
from src.repositories.reminder_repository import ReminderRepository
from src.repositories.calendar_event_repository import CalendarEventRepository

logger = logging.getLogger(__name__)

# ── Tool definitions (Ollama function-calling format) ───────────────────────
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "createTodo",
            "description": "Create a new todo item",
            "parameters": {
                "type": "object",
                "properties": {
                    "title": {"type": "string", "description": "Title of the todo"},
                    "description": {"type": "string", "description": "Optional description"},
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
            "description": "Mark a todo as completed",
            "parameters": {
                "type": "object",
                "properties": {
                    "id": {"type": "integer", "description": "ID of the todo to complete"},
                },
                "required": ["id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "deleteTodo",
            "description": "Delete a todo item",
            "parameters": {
                "type": "object",
                "properties": {
                    "id": {"type": "integer", "description": "ID of the todo to delete"},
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
                    "reminder_text": {"type": "string", "description": "Text of the reminder"},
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
                    "id": {"type": "integer", "description": "ID of the reminder to delete"},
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
                    "description": {"type": "string", "description": "Event description"},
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
                    "id": {"type": "integer", "description": "ID of the calendar event to delete"},
                },
                "required": ["id"],
            },
        },
    },
]

SYSTEM_PROMPT = """You are a helpful personal assistant. You can manage the user's:
- **Todos**: create, list, complete, and delete todo items
- **Reminders**: add, list, and delete reminders (with importance: low/medium/high)
- **Calendar Events**: add, list, and delete calendar events (with start/end datetimes)

When the user asks you to do something related to these features, use the appropriate tool.
When responding, be concise, friendly, and confirm what actions you took.
Today's date is 2026-03-06."""


class OllamaService:
    """Manages conversations with a local Ollama model and executes tool calls."""

    def __init__(self):
        self.settings = OllamaSettings()
        self.client = Client(host=self.settings.ollama_base_url)
        # In-memory session store: session_id -> list of messages
        self._sessions: Dict[str, list] = {}
        logger.info(
            f"OllamaService initialized — model={self.settings.ollama_model}, "
            f"base_url={self.settings.ollama_base_url}"
        )

    # ── Public API ──────────────────────────────────────────────────────────
    async def chat(self, message: str, session_id: str = "default") -> str:
        """Send a user message, let the model call tools if needed, return final text."""
        history = self._get_or_create_session(session_id)
        history.append({"role": "user", "content": message})

        # First call — may return tool_calls
        response = self.client.chat(
            model=self.settings.ollama_model,
            messages=history,
            tools=TOOLS,
        )

        assistant_msg = response.message
        history.append(assistant_msg.model_dump())

        # If the model requested tool calls, execute them and call again
        if assistant_msg.tool_calls:
            for tool_call in assistant_msg.tool_calls:
                fn_name = tool_call.function.name
                fn_args = tool_call.function.arguments
                logger.info(f"Tool call: {fn_name}({fn_args})")

                result = await self._execute_tool(fn_name, fn_args)
                logger.info(f"Tool result: {result}")

                history.append({
                    "role": "tool",
                    "content": json.dumps(result, default=str),
                })

            # Second call — model summarises the tool results
            follow_up = self.client.chat(
                model=self.settings.ollama_model,
                messages=history,
                tools=TOOLS,
            )
            history.append(follow_up.message.model_dump())
            return follow_up.message.content or "Done!"

        return assistant_msg.content or "I'm not sure how to help with that."

    def health_check(self) -> bool:
        """Return True if the Ollama server is reachable."""
        try:
            self.client.list()
            return True
        except Exception as e:
            logger.error(f"Ollama health-check failed: {e}")
            return False

    # ── Private helpers ─────────────────────────────────────────────────────
    def _get_or_create_session(self, session_id: str) -> list:
        if session_id not in self._sessions:
            self._sessions[session_id] = [
                {"role": "system", "content": SYSTEM_PROMPT}
            ]
        return self._sessions[session_id]

    @staticmethod
    def _normalize_args(args: Dict[str, Any]) -> Dict[str, Any]:
        """
        Flatten dict-wrapped values that smaller models sometimes produce.
        E.g. {'title': {'description': 'Buy groceries'}} → {'title': 'Buy groceries'}
        """
        cleaned: Dict[str, Any] = {}
        for key, value in args.items():
            if isinstance(value, dict):
                # If the dict has a single key, unwrap it
                if len(value) == 1:
                    cleaned[key] = next(iter(value.values()))
                else:
                    # Multiple keys — keep as-is (might be legitimate nested data)
                    cleaned[key] = value
            else:
                cleaned[key] = value
        return cleaned

    async def _execute_tool(self, name: str, args: Dict[str, Any]) -> Any:
        """Route a tool call to the matching repository operation."""
        args = self._normalize_args(args)
        logger.info(f"Normalized args for {name}: {args}")
        db = SessionLocal()
        try:
            todo_repo = TodoRepository(db)
            reminder_repo = ReminderRepository(db)
            calendar_repo = CalendarEventRepository(db)

            # ── Todos ───────────────────────────────────────────────────
            if name == "createTodo":
                todo = Todo(title=args["title"], description=args.get("description"))
                created = await todo_repo.save(todo)
                return {"id": created.id, "title": created.title, "completed": created.completed}

            elif name == "getTodos":
                todos = await todo_repo.get_all()
                return [
                    {"id": t.id, "title": t.title, "description": t.description, "completed": t.completed}
                    for t in todos
                ]

            elif name == "completeTodo":
                todo = await todo_repo.get_by_id(args["id"])
                todo.completed = True
                updated = await todo_repo.save(todo)
                return {"id": updated.id, "title": updated.title, "completed": updated.completed}

            elif name == "deleteTodo":
                await todo_repo.delete(args["id"])
                return {"status": "success", "message": f"Todo {args['id']} deleted"}

            # ── Reminders ───────────────────────────────────────────────
            elif name == "addReminder":
                reminder = Reminder(
                    reminder_text=args["reminder_text"],
                    importance=args["importance"],
                )
                created = await reminder_repo.save(reminder)
                return {"id": created.id, "text": created.reminder_text, "importance": created.importance}

            elif name == "getReminders":
                reminders = await reminder_repo.get_all()
                return [
                    {"id": r.id, "text": r.reminder_text, "importance": r.importance}
                    for r in reminders
                ]

            elif name == "deleteReminder":
                await reminder_repo.delete(args["id"])
                return {"status": "success", "message": f"Reminder {args['id']} deleted"}

            # ── Calendar Events ─────────────────────────────────────────
            elif name == "addCalendarEntry":
                from datetime import datetime
                event = CalendarEvent(
                    title=args["title"],
                    description=args.get("description"),
                    event_from=datetime.fromisoformat(args["event_from"]),
                    event_to=datetime.fromisoformat(args["event_to"]),
                )
                created = await calendar_repo.save(event)
                return {
                    "id": created.id,
                    "title": created.title,
                    "from": str(created.event_from),
                    "to": str(created.event_to),
                }

            elif name == "getCalendarEntries":
                events = await calendar_repo.get_all()
                return [
                    {
                        "id": e.id,
                        "title": e.title,
                        "description": e.description,
                        "from": str(e.event_from),
                        "to": str(e.event_to),
                    }
                    for e in events
                ]

            elif name == "deleteCalendarEntry":
                await calendar_repo.delete(args["id"])
                return {"status": "success", "message": f"Calendar event {args['id']} deleted"}

            else:
                return {"error": f"Unknown tool: {name}"}
        except Exception as e:
            logger.error(f"Error executing tool {name}: {e}")
            return {"error": str(e)}
        finally:
            db.close()
