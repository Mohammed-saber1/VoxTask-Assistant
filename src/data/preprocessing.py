"""Data preprocessing utilities.

Provides functions for tokenization, text cleaning, chunking, and
argument normalisation used by the LLM inference pipeline.
"""

from __future__ import annotations

from typing import Any, Dict, List

from src.utils.logger import get_logger

logger = get_logger(__name__)


def clean_text(text: str) -> str:
    """Strip and normalize whitespace in *text*.

    Args:
        text: Raw input string.

    Returns:
        Cleaned string with collapsed whitespace.
    """
    return " ".join(text.split())


def chunk_text(text: str, max_length: int = 512, overlap: int = 50) -> List[str]:
    """Split *text* into overlapping chunks of at most *max_length* characters.

    Args:
        text: The text to split.
        max_length: Maximum number of characters per chunk.
        overlap: Number of overlapping characters between consecutive chunks.

    Returns:
        A list of text chunks.
    """
    chunks: List[str] = []
    start = 0
    while start < len(text):
        end = start + max_length
        chunks.append(text[start:end])
        start = end - overlap
    return chunks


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
