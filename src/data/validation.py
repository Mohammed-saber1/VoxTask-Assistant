"""Data validation helpers.

Provides schema checks and token-length validation for inputs
flowing through the NLP pipeline.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional

from pydantic import ValidationError

from src.utils.logger import get_logger

logger = get_logger(__name__)


def validate_schema(data: Dict[str, Any], model_cls: type) -> Any:
    """Validate *data* against a Pydantic model class.

    Args:
        data: Dictionary of input fields.
        model_cls: A Pydantic ``BaseModel`` subclass to validate against.

    Returns:
        A validated instance of *model_cls*.

    Raises:
        ValidationError: If the data does not match the schema.
    """
    try:
        return model_cls(**data)
    except ValidationError as exc:
        logger.error("Schema validation failed: {err}", err=str(exc))
        raise


def validate_token_length(
    text: str,
    max_tokens: int = 4096,
    avg_chars_per_token: float = 4.0,
) -> bool:
    """Heuristically check whether *text* fits within *max_tokens*.

    Uses a simple character-count heuristic (divide by
    ``avg_chars_per_token``).  For exact counts, plug in a proper
    tokenizer.

    Args:
        text: The text to check.
        max_tokens: Maximum allowed token count.
        avg_chars_per_token: Average characters per token for the
            heuristic estimate.

    Returns:
        ``True`` if the estimated token count is within the limit.
    """
    estimated = len(text) / avg_chars_per_token
    if estimated > max_tokens:
        logger.warning(
            "Text exceeds token limit: ~{est:.0f} estimated vs {max} max",
            est=estimated,
            max=max_tokens,
        )
        return False
    return True


def validate_required_fields(
    data: Dict[str, Any],
    required: List[str],
) -> Optional[str]:
    """Check that all *required* keys are present in *data*.

    Args:
        data: The dictionary to check.
        required: List of required key names.

    Returns:
        ``None`` if all keys are present, otherwise a descriptive error
        message listing the missing fields.
    """
    missing = [f for f in required if f not in data or data[f] is None]
    if missing:
        msg = f"Missing required fields: {', '.join(missing)}"
        logger.warning(msg)
        return msg
    return None
