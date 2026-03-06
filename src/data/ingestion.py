"""Database ingestion layer — engine, session factory, and table creation.

This module centralizes all SQLAlchemy engine setup and provides the
``SessionLocal`` session factory and a ``create_tables`` helper that
is called during application startup.

Usage::

    from src.data.ingestion import SessionLocal, create_tables
"""

from __future__ import annotations

import os
from pathlib import Path

from sqlalchemy import create_engine, inspect
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

from src.utils.logger import get_logger

logger = get_logger(__name__)

# ---------------------------------------------------------------------------
# Database setup
# ---------------------------------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent.parent.parent
DATABASE_PATH = BASE_DIR / "database.db"
DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{DATABASE_PATH}")

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Shared declarative base for all ORM models
Base = declarative_base()


def create_tables() -> None:
    """Create all tables defined by ORM models that inherit from ``Base``.

    Should be called once during application startup.
    """
    # Import models so they register with Base.metadata
    from src.data import models as _models  # noqa: F401

    Base.metadata.create_all(bind=engine)
    inspector = inspect(engine)
    tables = inspector.get_table_names()
    logger.info("Tables in database: {tables}", tables=tables)
