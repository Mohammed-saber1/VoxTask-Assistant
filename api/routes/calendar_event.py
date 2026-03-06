"""Calendar event management API routes.

Provides CRUD endpoints for calendar events consumed by the Vapi
webhook integration.
"""

from __future__ import annotations

from typing import Annotated, AsyncGenerator

from fastapi import APIRouter, Depends

from api.dependencies import (
    get_calendar_event_repository,
    get_validated_tool_call,
)
from api.schemas.request_response import (
    CalendarEventCreate,
    CalendarEventId,
    ToolResponse,
    ValidatedToolCall,
)
from api.services.calendar_event_service import CalendarEventService
from src.data.repositories import CalendarEventRepository
from src.utils.logger import get_logger

logger = get_logger(__name__)

router = APIRouter(tags=["calendar_event"])


async def get_calendar_service(
    repository: Annotated[
        CalendarEventRepository, Depends(get_calendar_event_repository)
    ],
) -> AsyncGenerator[CalendarEventService, None]:
    """Provide a ``CalendarEventService`` from the injected repository.

    Yields:
        An initialised ``CalendarEventService``.
    """
    yield CalendarEventService(repository)


@router.post("/add_calendar_entry/", response_model=ToolResponse)
async def add_calendar_entry(
    validated: Annotated[
        ValidatedToolCall[CalendarEventCreate],
        Depends(get_validated_tool_call("addCalendarEntry", CalendarEventCreate)),
    ],
    service: Annotated[CalendarEventService, Depends(get_calendar_service)],
):
    """Create a new calendar event."""
    result = await service.create_event(validated.args)
    return ToolResponse.create(validated.tool_call_id, result)


@router.post("/get_calendar_entries/", response_model=ToolResponse)
async def get_calendar_entries(
    validated: Annotated[
        ValidatedToolCall[dict],
        Depends(get_validated_tool_call("getCalendarEntries", dict)),
    ],
    service: Annotated[CalendarEventService, Depends(get_calendar_service)],
):
    """List all calendar events."""
    result = await service.get_events()
    return ToolResponse.create(validated.tool_call_id, result)


@router.post("/delete_calendar_entry/", response_model=ToolResponse)
async def delete_calendar_entry(
    validated: Annotated[
        ValidatedToolCall[CalendarEventId],
        Depends(get_validated_tool_call("deleteCalendarEntry", CalendarEventId)),
    ],
    service: Annotated[CalendarEventService, Depends(get_calendar_service)],
):
    """Delete a calendar event."""
    result = await service.delete_event(validated.args)
    return ToolResponse.create(validated.tool_call_id, result)
