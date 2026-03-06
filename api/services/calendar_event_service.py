"""Calendar event management service.

Thin orchestration layer between the API routes and the
:class:`~src.data.repositories.CalendarEventRepository`.
"""

from __future__ import annotations

from typing import Dict, List

from api.schemas.request_response import (
    CalendarEventCreate,
    CalendarEventId,
    CalendarEventResponse,
)
from src.data.models import CalendarEvent
from src.data.repositories import CalendarEventRepository
from src.utils.helpers import handle_service_error
from src.utils.logger import get_logger

logger = get_logger(__name__)


class CalendarEventService:
    """Business-logic service for calendar event CRUD operations.

    Args:
        repository: An initialised ``CalendarEventRepository`` instance.
    """

    def __init__(self, repository: CalendarEventRepository) -> None:
        self.repository = repository

    async def create_event(
        self, event_data: CalendarEventCreate
    ) -> CalendarEventResponse:
        """Create a new calendar event.

        Args:
            event_data: Validated creation payload.

        Returns:
            The created event as a response model.
        """
        try:
            event = CalendarEvent(
                title=event_data.title,
                description=event_data.description,
                event_from=event_data.event_from,
                event_to=event_data.event_to,
            )
            created = await self.repository.save(event)
            return CalendarEventResponse.model_validate(created)
        except Exception as exc:
            handle_service_error(exc, "calendar_event_service", "create_event")

    async def get_events(self) -> List[CalendarEventResponse]:
        """Return all calendar events.

        Returns:
            A list of calendar event response models.
        """
        try:
            events = await self.repository.get_all()
            return [CalendarEventResponse.model_validate(e) for e in events]
        except Exception as exc:
            handle_service_error(exc, "calendar_event_service", "get_events")

    async def delete_event(self, event_id: CalendarEventId) -> Dict[str, str]:
        """Delete a calendar event.

        Args:
            event_id: Identifier of the event to delete.

        Returns:
            A status/message dictionary.
        """
        try:
            await self.repository.delete(event_id.id)
            return {
                "status": "success",
                "message": f"Calendar event {event_id.id} deleted successfully",
            }
        except Exception as exc:
            handle_service_error(exc, "calendar_event_service", "delete_event")
