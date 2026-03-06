"""LLM-related API routes.

Consolidates the ``/chat/``, ``/chat/health``, and ``/vapi/tool-call``
endpoints that were previously in separate route modules.
"""

from __future__ import annotations

import json
from typing import Any, Dict, Optional

from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import JSONResponse

from api.schemas.request_response import ChatRequest, ChatResponse
from src.data.ingestion import SessionLocal
from src.data.models import CalendarEvent, Reminder, Todo
from src.data.repositories import (
    CalendarEventRepository,
    ReminderRepository,
    TodoRepository,
)
from src.models.predict import OllamaService
from src.utils.logger import get_logger
from src.data.preprocessing import normalize_tool_args

logger = get_logger(__name__)

router = APIRouter(tags=["llm"])

# ── Singleton Ollama service ────────────────────────────────────────────────
_ollama_service: Optional[OllamaService] = None


def _get_ollama_service() -> OllamaService:
    """Return a cached ``OllamaService`` singleton.

    Returns:
        The shared ``OllamaService`` instance.
    """
    global _ollama_service
    if _ollama_service is None:
        _ollama_service = OllamaService()
    return _ollama_service


# ── Chat endpoints ──────────────────────────────────────────────────────────


@router.post("/chat/", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """Send a natural-language message to the Ollama-powered assistant.

    The assistant can manage **todos**, **reminders**, and **calendar
    events** by calling the appropriate tools automatically.
    """
    service = _get_ollama_service()

    if not service.health_check():
        raise HTTPException(
            status_code=503,
            detail="Ollama server is not reachable. Make sure Ollama is running.",
        )

    try:
        reply = await service.chat(request.message, request.session_id)
        return ChatResponse(reply=reply, session_id=request.session_id)
    except Exception as exc:
        logger.error("Chat error: {err}", err=exc)
        raise HTTPException(status_code=500, detail=f"Chat failed: {str(exc)}")


@router.get("/chat/health")
async def chat_health():
    """Check if the Ollama backend is reachable."""
    service = _get_ollama_service()
    healthy = service.health_check()
    return {
        "status": "ok" if healthy else "unavailable",
        "model": service.settings.model,
        "base_url": service.settings.base_url,
    }


# ── Vapi tool-call webhook ──────────────────────────────────────────────────


async def _execute_tool(name: str, args: Dict[str, Any]) -> Any:
    """Execute a tool call against the database.

    Args:
        name: The tool function name (e.g. ``createTodo``).
        args: Parsed arguments dictionary.

    Returns:
        A JSON-serialisable result dict.
    """
    args = normalize_tool_args(args)
    db = SessionLocal()
    try:
        todo_repo = TodoRepository(db)
        reminder_repo = ReminderRepository(db)
        calendar_repo = CalendarEventRepository(db)

        if name == "createTodo":
            todo = Todo(title=args["title"], description=args.get("description", ""))
            created = await todo_repo.save(todo)
            return {
                "id": created.id,
                "title": created.title,
                "completed": created.completed,
            }

        elif name == "getTodos":
            todos = await todo_repo.get_all()
            return [
                {
                    "id": t.id,
                    "title": t.title,
                    "description": t.description,
                    "completed": t.completed,
                }
                for t in todos
            ]

        elif name == "completeTodo":
            todo = await todo_repo.get_by_id(args["id"])
            todo.completed = True
            updated = await todo_repo.save(todo)
            return {
                "id": updated.id,
                "title": updated.title,
                "completed": updated.completed,
            }

        elif name == "deleteTodo":
            await todo_repo.delete(args["id"])
            return {"status": "deleted", "id": args["id"]}

        elif name == "addReminder":
            reminder = Reminder(
                reminder_text=args["reminder_text"],
                importance=args.get("importance", "medium"),
            )
            created = await reminder_repo.save(reminder)
            return {
                "id": created.id,
                "text": created.reminder_text,
                "importance": created.importance,
            }

        elif name == "getReminders":
            reminders = await reminder_repo.get_all()
            return [
                {"id": r.id, "text": r.reminder_text, "importance": r.importance}
                for r in reminders
            ]

        elif name == "deleteReminder":
            await reminder_repo.delete(args["id"])
            return {"status": "deleted", "id": args["id"]}

        elif name == "addCalendarEntry":
            from datetime import datetime

            event = CalendarEvent(
                title=args["title"],
                description=args.get("description", ""),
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
                    "from": str(e.event_from),
                    "to": str(e.event_to),
                }
                for e in events
            ]

        elif name == "deleteCalendarEntry":
            await calendar_repo.delete(args["id"])
            return {"status": "deleted", "id": args["id"]}

        else:
            return {"error": f"Unknown tool: {name}"}
    except Exception as exc:
        logger.error("Tool execution error for {fn}: {err}", fn=name, err=exc)
        return {"error": str(exc)}
    finally:
        db.close()


@router.post("/vapi/tool-call")
async def handle_vapi_tool_call(request: Request):
    """Receive tool calls from Vapi's servers and execute them locally.

    Vapi sends various payload structures depending on the version.
    This endpoint normalises the input and routes each tool call to
    the appropriate database operation.
    """
    body = await request.json()
    logger.info("Vapi tool-call webhook received: {body}", body=json.dumps(body, indent=2))

    results = []
    message = body.get("message", body)
    tool_calls = message.get("toolCallList", [])

    if not tool_calls:
        tool_calls = message.get("toolCalls", [])
    if not tool_calls and "toolCall" in message:
        tool_calls = [message["toolCall"]]
    if not tool_calls and "toolWithToolCallList" in message:
        # Vapi's newer format nests it under 'toolCall' inside the list items
        tool_calls = [tc.get("toolCall", tc) for tc in message["toolWithToolCallList"]]

    for tc in tool_calls:
        tool_call_id = tc.get("id", "unknown")
        func = tc.get("function", {})
        fn_name = func.get("name", "")
        fn_args = func.get("arguments", "{}")

        if isinstance(fn_args, str):
            try:
                fn_args = json.loads(fn_args)
            except json.JSONDecodeError:
                fn_args = {}

        logger.info("Executing tool: {fn}({args})", fn=fn_name, args=fn_args)
        result = await _execute_tool(fn_name, fn_args)
        logger.info("Tool result: {result}", result=result)

        results.append({
            "toolCallId": tool_call_id,
            "result": json.dumps(result) if not isinstance(result, str) else result,
        })

    response = {"results": results}
    logger.info("Returning to Vapi: {resp}", resp=json.dumps(response))
    return JSONResponse(content=response)
