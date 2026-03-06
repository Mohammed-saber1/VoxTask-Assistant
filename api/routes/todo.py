"""Todo management API routes.

Provides CRUD endpoints for todo items consumed by the Vapi webhook
integration.
"""

from __future__ import annotations

from typing import Annotated, AsyncGenerator

from fastapi import APIRouter, Depends

from api.dependencies import get_todo_repository, get_validated_tool_call
from api.schemas.request_response import (
    TodoCreate,
    TodoId,
    ToolResponse,
    ValidatedToolCall,
)
from api.services.todo_service import TodoService
from src.data.repositories import TodoRepository
from src.utils.logger import get_logger

logger = get_logger(__name__)

router = APIRouter(tags=["todo"])


async def get_todo_service(
    repository: Annotated[TodoRepository, Depends(get_todo_repository)],
) -> AsyncGenerator[TodoService, None]:
    """Provide a ``TodoService`` from the injected repository.

    Yields:
        An initialised ``TodoService``.
    """
    yield TodoService(repository)


@router.post("/create_todo/", response_model=ToolResponse)
async def create_todo(
    validated: Annotated[
        ValidatedToolCall[TodoCreate],
        Depends(get_validated_tool_call("createTodo", TodoCreate)),
    ],
    service: Annotated[TodoService, Depends(get_todo_service)],
):
    """Create a new todo item."""
    result = await service.create_todo(validated.args)
    return ToolResponse.create(validated.tool_call_id, result)


@router.post("/get_todos/", response_model=ToolResponse)
async def get_todos(
    validated: Annotated[
        ValidatedToolCall[dict],
        Depends(get_validated_tool_call("getTodos", dict)),
    ],
    service: Annotated[TodoService, Depends(get_todo_service)],
):
    """List all todo items."""
    result = await service.get_todos()
    return ToolResponse.create(validated.tool_call_id, result)


@router.post("/complete_todo/", response_model=ToolResponse)
async def complete_todo(
    validated: Annotated[
        ValidatedToolCall[TodoId],
        Depends(get_validated_tool_call("completeTodo", TodoId)),
    ],
    service: Annotated[TodoService, Depends(get_todo_service)],
):
    """Mark a todo item as completed."""
    result = await service.complete_todo(validated.args)
    return ToolResponse.create(validated.tool_call_id, result)


@router.post("/delete_todo/", response_model=ToolResponse)
async def delete_todo(
    validated: Annotated[
        ValidatedToolCall[TodoId],
        Depends(get_validated_tool_call("deleteTodo", TodoId)),
    ],
    service: Annotated[TodoService, Depends(get_todo_service)],
):
    """Delete a todo item."""
    result = await service.delete_todo(validated.args)
    return ToolResponse.create(validated.tool_call_id, result)
