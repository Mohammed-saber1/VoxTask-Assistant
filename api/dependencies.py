"""FastAPI dependency injection providers.

Provides database sessions, repository instances, and Vapi
tool-call validation as injectable FastAPI dependencies.
"""

from __future__ import annotations

from typing import AsyncGenerator, Callable, Type, TypeVar

from fastapi import Depends, HTTPException
from pydantic import ValidationError
from sqlalchemy.orm import Session

from api.schemas.request_response import ValidatedToolCall, VapiRequest
from src.data.ingestion import SessionLocal
from src.data.repositories import (
    CalendarEventRepository,
    ReminderRepository,
    TodoRepository,
)
from src.utils.helpers import parse_json_args
from src.utils.logger import get_logger

logger = get_logger(__name__)

T = TypeVar("T")


async def get_db() -> AsyncGenerator[Session, None]:
    """Yield a SQLAlchemy session and close it after the request.

    Yields:
        An active ``Session`` bound to the application database.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


async def get_todo_repository(
    db: Session = Depends(get_db),
) -> AsyncGenerator[TodoRepository, None]:
    """Provide a ``TodoRepository`` instance.

    Args:
        db: Injected database session.

    Yields:
        A ``TodoRepository`` bound to *db*.
    """
    yield TodoRepository(db)


async def get_reminder_repository(
    db: Session = Depends(get_db),
) -> AsyncGenerator[ReminderRepository, None]:
    """Provide a ``ReminderRepository`` instance.

    Args:
        db: Injected database session.

    Yields:
        A ``ReminderRepository`` bound to *db*.
    """
    yield ReminderRepository(db)


async def get_calendar_event_repository(
    db: Session = Depends(get_db),
) -> AsyncGenerator[CalendarEventRepository, None]:
    """Provide a ``CalendarEventRepository`` instance.

    Args:
        db: Injected database session.

    Yields:
        A ``CalendarEventRepository`` bound to *db*.
    """
    yield CalendarEventRepository(db)


def get_validated_tool_call(
    function_name: str, args_model: Type[T]
) -> Callable[[VapiRequest], ValidatedToolCall[T]]:
    """Return a FastAPI dependency that validates Vapi tool-call payloads.

    Args:
        function_name: Expected function name in the tool call list.
        args_model: Pydantic model class to validate arguments against.

    Returns:
        A dependency callable that yields a ``ValidatedToolCall[T]``.
    """

    def validate_dependency(request: VapiRequest) -> ValidatedToolCall[T]:
        """Extract and validate the named tool call from the request.

        Args:
            request: The incoming Vapi webhook payload.

        Returns:
            A ``ValidatedToolCall`` with parsed and validated args.

        Raises:
            HTTPException: 400/422/500 on validation failure.
        """
        logger.info(
            "Validating tool call for function: {fn}", fn=function_name
        )
        try:
            for tool_call in request.message.toolCalls:
                if tool_call.function.name == function_name:
                    args_dict = parse_json_args(tool_call.function.arguments)
                    validated_args = args_model(**args_dict)
                    return ValidatedToolCall(
                        tool_call_id=tool_call.id, args=validated_args
                    )
            raise HTTPException(
                status_code=400,
                detail=f"Invalid Request: Expected '{function_name}' function call",
            )
        except HTTPException:
            raise
        except ValidationError as exc:
            logger.error(
                "Validation error for {fn}: {err}",
                fn=function_name,
                err=str(exc),
            )
            raise HTTPException(
                status_code=422,
                detail=f"Invalid arguments for {function_name}: {str(exc)}",
            )
        except Exception as exc:
            logger.error(
                "Unexpected error validating {fn}: {err}",
                fn=function_name,
                err=str(exc),
            )
            raise HTTPException(status_code=500, detail=str(exc))

    return validate_dependency
