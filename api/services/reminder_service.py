"""Reminder management service.

Thin orchestration layer between the API routes and the
:class:`~src.data.repositories.ReminderRepository`.
"""

from __future__ import annotations

from typing import Dict, List

from api.schemas.request_response import ReminderCreate, ReminderId, ReminderResponse
from src.data.models import Reminder
from src.data.repositories import ReminderRepository
from src.utils.helpers import handle_service_error
from src.utils.logger import get_logger

logger = get_logger(__name__)


class ReminderService:
    """Business-logic service for reminder CRUD operations.

    Args:
        repository: An initialised ``ReminderRepository`` instance.
    """

    def __init__(self, repository: ReminderRepository) -> None:
        self.repository = repository

    async def create_reminder(self, reminder_data: ReminderCreate) -> ReminderResponse:
        """Create a new reminder.

        Args:
            reminder_data: Validated creation payload.

        Returns:
            The created reminder as a response model.
        """
        try:
            reminder = Reminder(
                reminder_text=reminder_data.reminder_text,
                importance=reminder_data.importance,
            )
            created = await self.repository.save(reminder)
            return ReminderResponse.model_validate(created)
        except Exception as exc:
            handle_service_error(exc, "reminder_service", "create_reminder")

    async def get_reminders(self) -> List[ReminderResponse]:
        """Return all reminders.

        Returns:
            A list of reminder response models.
        """
        try:
            reminders = await self.repository.get_all()
            return [ReminderResponse.model_validate(r) for r in reminders]
        except Exception as exc:
            handle_service_error(exc, "reminder_service", "get_reminders")

    async def delete_reminder(self, reminder_id: ReminderId) -> Dict[str, str]:
        """Delete a reminder.

        Args:
            reminder_id: Identifier of the reminder to delete.

        Returns:
            A status/message dictionary.
        """
        try:
            await self.repository.delete(reminder_id.id)
            return {
                "status": "success",
                "message": f"Reminder {reminder_id.id} deleted successfully",
            }
        except Exception as exc:
            handle_service_error(exc, "reminder_service", "delete_reminder")
