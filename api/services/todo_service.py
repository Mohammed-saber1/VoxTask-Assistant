"""Todo management service.

Thin orchestration layer between the API routes and the
:class:`~src.data.repositories.TodoRepository`.
"""

from __future__ import annotations

from typing import Dict, List

from fastapi import HTTPException

from api.schemas.request_response import TodoCreate, TodoId, TodoResponse
from src.data.models import Todo
from src.data.repositories import TodoRepository
from src.utils.helpers import handle_service_error
from src.utils.logger import get_logger

logger = get_logger(__name__)


class TodoService:
    """Business-logic service for todo CRUD operations.

    Args:
        repository: An initialised ``TodoRepository`` instance.
    """

    def __init__(self, repository: TodoRepository) -> None:
        self.repository = repository

    async def create_todo(self, todo_data: TodoCreate) -> TodoResponse:
        """Create a new todo item.

        Args:
            todo_data: Validated creation payload.

        Returns:
            The created todo as a response model.
        """
        try:
            todo = Todo(title=todo_data.title, description=todo_data.description)
            created = await self.repository.save(todo)
            return TodoResponse.model_validate(created)
        except Exception as exc:
            handle_service_error(exc, "todo_service", "create_todo")

    async def get_todos(self) -> List[TodoResponse]:
        """Return all todo items.

        Returns:
            A list of todo response models.
        """
        try:
            todos = await self.repository.get_all()
            return [TodoResponse.model_validate(t) for t in todos]
        except Exception as exc:
            handle_service_error(exc, "todo_service", "get_todos")

    async def complete_todo(self, todo_id: TodoId) -> TodoResponse:
        """Mark a todo as completed.

        Args:
            todo_id: Identifier of the todo to complete.

        Returns:
            The updated todo as a response model.
        """
        try:
            todo = await self.repository.get_by_id(todo_id.id)
            if not todo:
                logger.warning("Todo with id {id} not found", id=todo_id.id)
                raise HTTPException(status_code=404, detail="Todo not found")
            todo.completed = True
            updated = await self.repository.save(todo)
            return TodoResponse.model_validate(updated)
        except HTTPException:
            raise
        except Exception as exc:
            handle_service_error(exc, "todo_service", "complete_todo")

    async def delete_todo(self, todo_id: TodoId) -> Dict[str, str]:
        """Delete a todo item.

        Args:
            todo_id: Identifier of the todo to delete.

        Returns:
            A status/message dictionary.
        """
        try:
            await self.repository.delete(todo_id.id)
            return {
                "status": "success",
                "message": f"Todo {todo_id.id} deleted successfully",
            }
        except Exception as exc:
            handle_service_error(exc, "todo_service", "delete_todo")
