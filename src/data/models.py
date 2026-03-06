"""SQLAlchemy ORM models for the application's persistent entities.

Each class maps to a SQLite table and inherits from the shared
``Base`` defined in :mod:`src.data.ingestion`.
"""

from __future__ import annotations

from sqlalchemy import Boolean, Column, DateTime, Integer, String

from src.data.ingestion import Base


class Todo(Base):
    """A todo / task item.

    Attributes:
        id: Auto-incrementing primary key.
        title: Short description of the task.
        description: Optional longer description.
        completed: Whether the task has been marked done.
    """

    __tablename__ = "todos"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, index=True)
    description = Column(String, nullable=True)
    completed = Column(Boolean, default=False)


class Reminder(Base):
    """A reminder with an importance level.

    Attributes:
        id: Auto-incrementing primary key.
        reminder_text: The reminder content.
        importance: One of ``low``, ``medium``, or ``high``.
    """

    __tablename__ = "reminders"

    id = Column(Integer, primary_key=True, index=True)
    reminder_text = Column(String)
    importance = Column(String)


class CalendarEvent(Base):
    """A calendar event with start and end times.

    Attributes:
        id: Auto-incrementing primary key.
        title: Event title.
        description: Optional event description.
        event_from: Start datetime.
        event_to: End datetime.
    """

    __tablename__ = "calendar_events"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, index=True)
    description = Column(String, nullable=True)
    event_from = Column(DateTime)
    event_to = Column(DateTime)
