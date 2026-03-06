"""Pydantic request and response models for the API layer.

Consolidates all Pydantic schemas previously spread across
``src/models/domain/`` into a single, well-documented module.
"""

from __future__ import annotations

import datetime as dt
from typing import Generic, List, Optional, TypeVar

from pydantic import BaseModel, Field

T = TypeVar("T")


# ── Todo schemas ────────────────────────────────────────────────────────────

class TodoBase(BaseModel):
    """Shared fields for todo items.

    Attributes:
        title: Short description of the task (min 1 character).
        description: Optional longer description.
    """

    title: str = Field(..., min_length=1)
    description: Optional[str] = Field(None)


class TodoCreate(TodoBase):
    """Request body for creating a new todo."""

    pass


class TodoResponse(TodoBase):
    """Response body for a todo item.

    Attributes:
        id: Database primary key.
        completed: Whether the task has been completed.
    """

    id: int
    completed: bool = False

    class Config:
        from_attributes = True


class TodoId(BaseModel):
    """Identifier for a single todo item.

    Attributes:
        id: The todo's database ID (must be > 0).
    """

    id: int = Field(..., gt=0)


# ── Reminder schemas ────────────────────────────────────────────────────────

class ReminderBase(BaseModel):
    """Shared fields for reminders.

    Attributes:
        reminder_text: The reminder content (min 1 character).
        importance: One of ``low``, ``medium``, or ``high``.
    """

    reminder_text: str = Field(..., min_length=1)
    importance: str = Field(..., min_length=1)


class ReminderCreate(ReminderBase):
    """Request body for creating a new reminder."""

    pass


class ReminderResponse(ReminderBase):
    """Response body for a reminder.

    Attributes:
        id: Database primary key.
    """

    id: int

    class Config:
        from_attributes = True


class ReminderId(BaseModel):
    """Identifier for a single reminder.

    Attributes:
        id: The reminder's database ID (must be > 0).
    """

    id: int = Field(..., gt=0)


# ── Calendar Event schemas ──────────────────────────────────────────────────

class CalendarEventBase(BaseModel):
    """Shared fields for calendar events.

    Attributes:
        title: Event title (min 1 character).
        description: Optional event description.
        event_from: Start datetime.
        event_to: End datetime.
    """

    title: str = Field(..., min_length=1)
    description: Optional[str] = Field(None)
    event_from: dt.datetime = Field(...)
    event_to: dt.datetime = Field(...)


class CalendarEventCreate(CalendarEventBase):
    """Request body for creating a new calendar event."""

    pass


class CalendarEventResponse(CalendarEventBase):
    """Response body for a calendar event.

    Attributes:
        id: Database primary key.
    """

    id: int

    class Config:
        from_attributes = True


class CalendarEventId(BaseModel):
    """Identifier for a single calendar event.

    Attributes:
        id: The event's database ID (must be > 0).
    """

    id: int = Field(..., gt=0)


# ── Call schemas ────────────────────────────────────────────────────────────

class CustomerInfo(BaseModel):
    """Customer information for an outbound call.

    Attributes:
        number: Phone number in E.164 format.
    """

    number: str = Field(..., description="Customer phone number")


class CallRequest(BaseModel):
    """Request body for initiating an outbound Vapi call.

    Attributes:
        assistant_id: ID of the Vapi assistant to use.
        phone_number_id: ID of the phone number to call from.
        customer: Customer information with the target number.
    """

    assistant_id: str = Field(..., description="ID of the Vapi assistant")
    phone_number_id: str = Field(..., description="ID of the phone number to use")
    customer: CustomerInfo = Field(..., description="Customer information")


class CallResponse(BaseModel):
    """Response body after creating an outbound call.

    Attributes:
        call_id: Unique ID of the created call.
        status: Current status of the call.
    """

    call_id: str = Field(..., description="ID of the created call")
    status: str = Field(..., description="Status of the call")


# ── Vapi webhook schemas ───────────────────────────────────────────────────

class ToolCallFunction(BaseModel):
    """The function part of a Vapi tool call.

    Attributes:
        name: Function name (e.g. ``createTodo``).
        arguments: JSON string or dict of function arguments.
    """

    name: str
    arguments: str | dict


class ToolCall(BaseModel):
    """A single tool call from Vapi.

    Attributes:
        id: Unique tool call identifier.
        function: The function name and arguments.
    """

    id: str
    function: ToolCallFunction


class Message(BaseModel):
    """Wrapper for the list of tool calls in a Vapi request.

    Attributes:
        toolCalls: List of tool call objects.
    """

    toolCalls: list[ToolCall]


class VapiRequest(BaseModel):
    """Top-level Vapi webhook request body.

    Attributes:
        message: Contains the list of tool calls.
    """

    message: Message


class ValidatedToolCall(BaseModel, Generic[T]):
    """A tool call after validation and argument parsing.

    Attributes:
        tool_call_id: Original tool call ID.
        args: Parsed and validated arguments.
    """

    tool_call_id: str
    args: T


# ── Generic response wrappers ──────────────────────────────────────────────

class ToolCallResult(BaseModel, Generic[T]):
    """A single result in the Vapi webhook response.

    Attributes:
        toolCallId: Matches the incoming tool call ID.
        result: The JSON-serialisable result payload.
    """

    toolCallId: str = Field(..., description="ID of the tool call")
    result: T = Field(..., description="Result of the tool call")


class ToolResponse(BaseModel, Generic[T]):
    """Vapi webhook response containing one or more results.

    Attributes:
        results: List of individual tool call results.
    """

    results: List[ToolCallResult[T]] = Field(
        ..., description="List of tool call results"
    )

    @classmethod
    def create(cls, tool_call_id: str, result: T) -> "ToolResponse[T]":
        """Factory to build a single-result response.

        Args:
            tool_call_id: The incoming tool call ID.
            result: The result payload.

        Returns:
            A ``ToolResponse`` wrapping the single result.
        """
        return cls(
            results=[ToolCallResult(toolCallId=tool_call_id, result=result)]
        )


# ── Chat schemas ────────────────────────────────────────────────────────────

class ChatRequest(BaseModel):
    """Request body for the ``/chat/`` endpoint.

    Attributes:
        message: User message to the assistant (min 1 character).
        session_id: Session ID for conversation history isolation.
    """

    message: str = Field(..., min_length=1, description="User message to the assistant")
    session_id: str = Field(
        default="default",
        description="Session ID for conversation history",
    )


class ChatResponse(BaseModel):
    """Response body for the ``/chat/`` endpoint.

    Attributes:
        reply: The assistant's text response.
        session_id: The session ID that was used.
    """

    reply: str = Field(..., description="Assistant response")
    session_id: str = Field(..., description="Session ID used")
