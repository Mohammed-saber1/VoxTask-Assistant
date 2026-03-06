"""
Unified Vapi tool-call webhook endpoint.

Vapi sends tool calls to this single endpoint. We route them
to the correct service based on the function name.
"""
import logging
import json
from typing import Any, Dict

from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse

from src.models.base import SessionLocal
from src.models.entities.todo import Todo
from src.models.entities.reminder import Reminder
from src.models.entities.calendar_event import CalendarEvent
from src.repositories.todo_repository import TodoRepository
from src.repositories.reminder_repository import ReminderRepository
from src.repositories.calendar_event_repository import CalendarEventRepository

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/vapi", tags=["vapi-webhook"])


async def _execute_tool(name: str, args: Dict[str, Any]) -> Any:
    """Execute a tool call against the database."""
    db = SessionLocal()
    try:
        todo_repo = TodoRepository(db)
        reminder_repo = ReminderRepository(db)
        calendar_repo = CalendarEventRepository(db)

        if name == "createTodo":
            todo = Todo(title=args["title"], description=args.get("description", ""))
            created = await todo_repo.save(todo)
            return {"id": created.id, "title": created.title, "completed": created.completed}

        elif name == "getTodos":
            todos = await todo_repo.get_all()
            return [{"id": t.id, "title": t.title, "description": t.description, "completed": t.completed} for t in todos]

        elif name == "completeTodo":
            todo = await todo_repo.get_by_id(args["id"])
            todo.completed = True
            updated = await todo_repo.save(todo)
            return {"id": updated.id, "title": updated.title, "completed": updated.completed}

        elif name == "deleteTodo":
            await todo_repo.delete(args["id"])
            return {"status": "deleted", "id": args["id"]}

        elif name == "addReminder":
            reminder = Reminder(reminder_text=args["reminder_text"], importance=args.get("importance", "medium"))
            created = await reminder_repo.save(reminder)
            return {"id": created.id, "text": created.reminder_text, "importance": created.importance}

        elif name == "getReminders":
            reminders = await reminder_repo.get_all()
            return [{"id": r.id, "text": r.reminder_text, "importance": r.importance} for r in reminders]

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
            return {"id": created.id, "title": created.title, "from": str(created.event_from), "to": str(created.event_to)}

        elif name == "getCalendarEntries":
            events = await calendar_repo.get_all()
            return [{"id": e.id, "title": e.title, "from": str(e.event_from), "to": str(e.event_to)} for e in events]

        elif name == "deleteCalendarEntry":
            await calendar_repo.delete(args["id"])
            return {"status": "deleted", "id": args["id"]}

        else:
            return {"error": f"Unknown tool: {name}"}
    except Exception as e:
        logger.error(f"Tool execution error for {name}: {e}")
        return {"error": str(e)}
    finally:
        db.close()


@router.post("/tool-call")
async def handle_vapi_tool_call(request: Request):
    """
    Receives tool calls from Vapi's servers and executes them locally.
    
    Vapi sends a POST with a body like:
    {
      "message": {
        "type": "tool-calls",
        "toolCallList": [
          {
            "id": "call_xxx",
            "type": "function",
            "function": { "name": "createTodo", "arguments": "{\"title\": \"Buy milk\"}" }
          }
        ]
      }
    }
    
    We must return:
    {
      "results": [
        { "toolCallId": "call_xxx", "result": "..." }
      ]
    }
    """
    body = await request.json()
    logger.info(f"Vapi tool-call webhook received: {json.dumps(body, indent=2)}")
    
    results = []
    
    # Vapi sends tool calls in different formats depending on the version
    # Try to extract from the standard structure
    message = body.get("message", body)
    tool_calls = message.get("toolCallList", [])
    
    # Fallback: check other possible structures
    if not tool_calls:
        tool_calls = message.get("toolCalls", [])
    if not tool_calls and "toolCall" in message:
        tool_calls = [message["toolCall"]]
    
    for tc in tool_calls:
        tool_call_id = tc.get("id", "unknown")
        func = tc.get("function", {})
        fn_name = func.get("name", "")
        fn_args = func.get("arguments", "{}")
        
        # Parse arguments if they're a string
        if isinstance(fn_args, str):
            try:
                fn_args = json.loads(fn_args)
            except json.JSONDecodeError:
                fn_args = {}
        
        logger.info(f"Executing tool: {fn_name}({fn_args})")
        result = await _execute_tool(fn_name, fn_args)
        logger.info(f"Tool result: {result}")
        
        results.append({
            "toolCallId": tool_call_id,
            "result": json.dumps(result) if not isinstance(result, str) else result
        })
    
    response = {"results": results}
    logger.info(f"Returning to Vapi: {json.dumps(response)}")
    return JSONResponse(content=response)
