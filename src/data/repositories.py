"""Repository pattern for database CRUD operations.

Provides a generic ``BaseRepository`` and concrete repositories for
each entity type (``Todo``, ``Reminder``, ``CalendarEvent``).

Usage::

    from src.data.repositories import TodoRepository
    from src.data.ingestion import SessionLocal

    db = SessionLocal()
    repo = TodoRepository(db)
    todos = await repo.get_all()
"""

from __future__ import annotations

from operator import eq
from typing import Any, Dict, Generic, List, Type, TypeVar

from fastapi import HTTPException
from sqlalchemy.orm import Session

from src.data.ingestion import Base
from src.utils.logger import get_logger

logger = get_logger(__name__)

T = TypeVar("T", bound=Base)


class BaseRepository(Generic[T]):
    """Generic CRUD repository for any SQLAlchemy model.

    Args:
        db: An active SQLAlchemy ``Session``.
        model: The ORM model class to operate on.
    """

    def __init__(self, db: Session, model: Type[T]) -> None:
        self.db = db
        self.model = model

    async def get_by_id(self, entity_id: int) -> T:
        """Fetch a single entity by primary key.

        Args:
            entity_id: The integer primary key.

        Returns:
            The matching entity instance.

        Raises:
            HTTPException: 404 if the entity does not exist.
        """
        entity: Any | None = (
            self.db.query(self.model).filter(eq(self.model.id, entity_id)).first()
        )
        if not entity:
            logger.warning(
                "{model} with id {id} not found",
                model=self.model.__name__,
                id=entity_id,
            )
            raise HTTPException(
                status_code=404, detail=f"{self.model.__name__} not found"
            )
        return entity

    async def get_all(self) -> List[T]:
        """Return all entities of this type.

        Returns:
            A list of all entity instances.
        """
        try:
            return self.db.query(self.model).all()
        except Exception as exc:
            logger.error(
                "Error retrieving {model} entities: {err}",
                model=self.model.__name__,
                err=str(exc),
            )
            raise

    async def save(self, entity: T) -> T:
        """Insert or update an entity.

        Args:
            entity: The ORM instance to persist.

        Returns:
            The refreshed entity with generated fields (e.g. ``id``).
        """
        try:
            self.db.add(entity)
            self.db.commit()
            self.db.refresh(entity)
            logger.info(
                "Saved {model} with id {id}",
                model=self.model.__name__,
                id=entity.id,
            )
            return entity
        except Exception as exc:
            logger.error(
                "Error saving {model}: {err}",
                model=self.model.__name__,
                err=str(exc),
            )
            self.db.rollback()
            raise

    async def delete(self, entity_id: int) -> None:
        """Delete an entity by primary key.

        Args:
            entity_id: The integer primary key of the entity to delete.

        Raises:
            HTTPException: 404 if the entity does not exist.
        """
        try:
            entity = await self.get_by_id(entity_id)
            self.db.delete(entity)
            self.db.commit()
            logger.info(
                "Deleted {model} with id {id}",
                model=self.model.__name__,
                id=entity_id,
            )
        except Exception as exc:
            logger.error(
                "Error deleting {model}: {err}",
                model=self.model.__name__,
                err=str(exc),
            )
            self.db.rollback()
            raise


# ---------------------------------------------------------------------------
# Concrete repositories
# ---------------------------------------------------------------------------

class TodoRepository(BaseRepository):
    """Repository for :class:`~src.data.models.Todo` entities."""

    def __init__(self, db: Session) -> None:
        from src.data.models import Todo

        super().__init__(db, Todo)


class ReminderRepository(BaseRepository):
    """Repository for :class:`~src.data.models.Reminder` entities."""

    def __init__(self, db: Session) -> None:
        from src.data.models import Reminder

        super().__init__(db, Reminder)


class CalendarEventRepository(BaseRepository):
    """Repository for :class:`~src.data.models.CalendarEvent` entities."""

    def __init__(self, db: Session) -> None:
        from src.data.models import CalendarEvent

        super().__init__(db, CalendarEvent)
