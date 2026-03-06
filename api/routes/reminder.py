"""Reminder management API routes.

Provides CRUD endpoints for reminders consumed by the Vapi webhook
integration.
"""

from __future__ import annotations

from typing import Annotated, AsyncGenerator

from fastapi import APIRouter, Depends

from api.dependencies import get_reminder_repository, get_validated_tool_call
from api.schemas.request_response import (
    ReminderCreate,
    ReminderId,
    ToolResponse,
    ValidatedToolCall,
)
from api.services.reminder_service import ReminderService
from src.data.repositories import ReminderRepository
from src.utils.logger import get_logger

logger = get_logger(__name__)

router = APIRouter(tags=["reminder"])


async def get_reminder_service(
    repository: Annotated[ReminderRepository, Depends(get_reminder_repository)],
) -> AsyncGenerator[ReminderService, None]:
    """Provide a ``ReminderService`` from the injected repository.

    Yields:
        An initialised ``ReminderService``.
    """
    yield ReminderService(repository)


@router.post("/add_reminder/", response_model=ToolResponse)
async def add_reminder(
    validated: Annotated[
        ValidatedToolCall[ReminderCreate],
        Depends(get_validated_tool_call("addReminder", ReminderCreate)),
    ],
    service: Annotated[ReminderService, Depends(get_reminder_service)],
):
    """Create a new reminder."""
    result = await service.create_reminder(validated.args)
    return ToolResponse.create(validated.tool_call_id, result)


@router.post("/get_reminders/", response_model=ToolResponse)
async def get_reminders(
    validated: Annotated[
        ValidatedToolCall[dict],
        Depends(get_validated_tool_call("getReminders", dict)),
    ],
    service: Annotated[ReminderService, Depends(get_reminder_service)],
):
    """List all reminders."""
    result = await service.get_reminders()
    return ToolResponse.create(validated.tool_call_id, result)


@router.post("/delete_reminder/", response_model=ToolResponse)
async def delete_reminder(
    validated: Annotated[
        ValidatedToolCall[ReminderId],
        Depends(get_validated_tool_call("deleteReminder", ReminderId)),
    ],
    service: Annotated[ReminderService, Depends(get_reminder_service)],
):
    """Delete a reminder."""
    result = await service.delete_reminder(validated.args)
    return ToolResponse.create(validated.tool_call_id, result)
