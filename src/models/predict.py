"""LLM inference and tool-call execution.

Contains the :class:`OllamaService` which manages multi-turn
conversations with a local Ollama model and executes tool calls
against the database repositories.

Usage::

    from src.models.predict import OllamaService

    service = OllamaService()
    reply = await service.chat("Create a todo to buy groceries")
"""

from __future__ import annotations

import json
from datetime import datetime
from typing import Any, Dict

from ollama import Client

from src.data.ingestion import SessionLocal
from src.data.models import CalendarEvent, Reminder, Todo
from src.data.preprocessing import normalize_tool_args
from src.data.repositories import (
    CalendarEventRepository,
    ReminderRepository,
    TodoRepository,
)
from src.features.engineering import SYSTEM_PROMPT, TOOLS
from src.utils.config import get_settings
from src.utils.logger import get_logger

logger = get_logger(__name__)


class OllamaService:
    """Manages conversations with a local Ollama model and executes tool calls.

    Attributes:
        settings: Ollama-specific configuration from :func:`get_settings`.
        client: The ``ollama.Client`` instance.
    """

    def __init__(self) -> None:
        """Initialise the Ollama client and in-memory session store."""
        cfg = get_settings()
        self.settings = cfg.ollama
        self.client = Client(host=self.settings.base_url)
        self._sessions: Dict[str, list] = {}
        logger.info(
            "OllamaService initialised — model={model}, base_url={url}",
            model=self.settings.model,
            url=self.settings.base_url,
        )

    # ── Public API ──────────────────────────────────────────────────────

    async def chat(self, message: str, session_id: str = "default") -> str:
        """Send a user message, let the model call tools if needed, return final text.

        Args:
            message: The user's natural-language input.
            session_id: Identifier for conversation history isolation.

        Returns:
            The assistant's final text response.
        """
        history = self._get_or_create_session(session_id)
        history.append({"role": "user", "content": message})

        # First LLM call — may contain tool_calls
        response = self.client.chat(
            model=self.settings.model,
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
                logger.info("Tool call: {fn}({args})", fn=fn_name, args=fn_args)

                result = await self._execute_tool(fn_name, fn_args)
                logger.info("Tool result: {result}", result=result)

                history.append({
                    "role": "tool",
                    "content": json.dumps(result, default=str),
                })

            # Second LLM call — summarise the tool results
            follow_up = self.client.chat(
                model=self.settings.model,
                messages=history,
                tools=TOOLS,
            )
            history.append(follow_up.message.model_dump())
            return follow_up.message.content or "Done!"

        return assistant_msg.content or "I'm not sure how to help with that."

    def health_check(self) -> bool:
        """Return ``True`` if the Ollama server is reachable.

        Returns:
            ``True`` when the server responds to a list request.
        """
        try:
            self.client.list()
            return True
        except Exception as exc:
            logger.error("Ollama health-check failed: {err}", err=exc)
            return False

    # ── Private helpers ─────────────────────────────────────────────────

    def _get_or_create_session(self, session_id: str) -> list:
        """Return existing session history or create a new one.

        Args:
            session_id: Unique session identifier.

        Returns:
            The mutable message list for the session.
        """
        if session_id not in self._sessions:
            self._sessions[session_id] = [
                {"role": "system", "content": SYSTEM_PROMPT}
            ]
        return self._sessions[session_id]

    async def _execute_tool(self, name: str, args: Dict[str, Any]) -> Any:
        """Route a tool call to the matching repository operation.

        Args:
            name: Tool function name (e.g. ``createTodo``).
            args: Parsed arguments dictionary.

        Returns:
            A JSON-serialisable result dictionary.
        """
        args = normalize_tool_args(args)
        logger.info("Normalised args for {fn}: {args}", fn=name, args=args)
        db = SessionLocal()
        try:
            todo_repo = TodoRepository(db)
            reminder_repo = ReminderRepository(db)
            calendar_repo = CalendarEventRepository(db)

            # ── Todos ───────────────────────────────────────────────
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

            # ── Reminders ───────────────────────────────────────────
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

            # ── Calendar Events ─────────────────────────────────────
            elif name == "addCalendarEntry":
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
        except Exception as exc:
            logger.error("Error executing tool {fn}: {err}", fn=name, err=exc)
            return {"error": str(exc)}
        finally:
            db.close()
