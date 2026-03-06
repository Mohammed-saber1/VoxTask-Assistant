"""General-purpose helper utilities.

This module centralizes small, reusable helper functions used across
the project — JSON argument parsing, error handling, retry logic, and
text processing utilities.

Usage::

    from src.utils.helpers import parse_json_args, handle_service_error
"""

from __future__ import annotations

import json
from typing import Any, Dict, TypeVar

from fastapi import HTTPException
from typing_extensions import NoReturn

from src.utils.logger import get_logger

logger = get_logger(__name__)

T = TypeVar("T")


def parse_json_args(args: str | Dict[str, Any]) -> Dict[str, Any]:
    """Parse tool-call arguments that may arrive as a JSON string **or** a dict.

    Args:
        args: Either a raw JSON string or an already-parsed dictionary.

    Returns:
        A Python dictionary of the parsed arguments.

    Raises:
        json.JSONDecodeError: If *args* is a string that is not valid JSON.
    """
    if isinstance(args, str):
        return json.loads(args)
    return args


def handle_service_error(
    error: Exception,
    service_name: str,
    operation: str,
    status_code: int = 500,
) -> NoReturn:
    """Log a service-layer error and raise an HTTP 500 (or custom code).

    Args:
        error: The caught exception.
        service_name: Human-readable name of the service (for logs).
        operation: The operation that failed (for logs).
        status_code: HTTP status code to return to the client.

    Raises:
        HTTPException: Always raised after logging.
    """
    logger.error(
        "Error in {service} — {op}: {err}",
        service=service_name,
        op=operation,
        err=str(error),
    )
    raise HTTPException(
        status_code=status_code,
        detail=f"Operation failed: {operation}. Error: {str(error)}",
    )


def normalize_tool_args(args: Dict[str, Any]) -> Dict[str, Any]:
    """Flatten dict-wrapped values that smaller LLMs sometimes produce.

    For example::

        {"title": {"description": "Buy groceries"}}
        →  {"title": "Buy groceries"}

    Args:
        args: Raw arguments dictionary from an LLM tool call.

    Returns:
        A cleaned dictionary with single-key sub-dicts unwrapped.
    """
    cleaned: Dict[str, Any] = {}
    for key, value in args.items():
        if isinstance(value, dict) and len(value) == 1:
            cleaned[key] = next(iter(value.values()))
        else:
            cleaned[key] = value
    return cleaned