"""Smoke tests — verify all project modules can be imported without error."""

from __future__ import annotations


def test_import_src_utils():
    """Import utility modules."""
    from src.utils.logger import get_logger
    from src.utils.config import get_settings
    from src.utils.helpers import parse_json_args, handle_service_error

    assert callable(get_logger)
    assert callable(get_settings)
    assert callable(parse_json_args)
    assert callable(handle_service_error)


def test_import_src_data():
    """Import data-layer modules."""
    from src.data.ingestion import SessionLocal, create_tables, Base
    from src.data.models import Todo, Reminder, CalendarEvent
    from src.data.preprocessing import clean_text, chunk_text
    from src.data.validation import validate_token_length
    from src.data.repositories import TodoRepository, ReminderRepository, CalendarEventRepository

    assert Base is not None
    assert Todo.__tablename__ == "todos"
    assert Reminder.__tablename__ == "reminders"
    assert CalendarEvent.__tablename__ == "calendar_events"


def test_import_src_features():
    """Import feature-engineering modules."""
    from src.features.engineering import TOOLS, SYSTEM_PROMPT
    from src.features.selection import filter_relevant_tools

    assert isinstance(TOOLS, list)
    assert len(TOOLS) > 0
    assert isinstance(SYSTEM_PROMPT, str)


def test_import_src_models():
    """Import model modules."""
    from src.models.predict import OllamaService
    from src.models.train import fine_tune
    from src.models.evaluate import compute_metrics
    from src.models.registry import register_model

    assert callable(fine_tune)
    assert callable(compute_metrics)
    assert callable(register_model)


def test_import_src_pipelines():
    """Import pipeline modules."""
    from src.pipelines.inference_pipeline import run_inference
    from src.pipelines.training_pipeline import run_training_pipeline

    assert callable(run_inference)
    assert callable(run_training_pipeline)


def test_import_api():
    """Import API modules."""
    from api.main import app
    from api.schemas.request_response import (
        TodoCreate, TodoResponse, ChatRequest, ChatResponse,
        ReminderCreate, CalendarEventCreate, VapiRequest,
    )

    assert app is not None
    assert TodoCreate(title="test").title == "test"
