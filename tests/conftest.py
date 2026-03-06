"""Shared pytest fixtures for the test suite."""

from __future__ import annotations

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from src.data.ingestion import Base


@pytest.fixture
def db_session():
    """Create an in-memory SQLite database session for tests.

    Yields:
        A transactional SQLAlchemy ``Session`` that is rolled back
        after each test.
    """
    engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False})
    from src.data import models as _models  # noqa: F401

    Base.metadata.create_all(bind=engine)
    TestSession = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    session = TestSession()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)
