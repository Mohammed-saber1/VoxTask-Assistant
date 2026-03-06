"""Model registry — versioning and publishing.

Placeholder module for model versioning, checkpointing, and
HuggingFace Hub integration.
"""

from __future__ import annotations

from src.utils.logger import get_logger

logger = get_logger(__name__)


def register_model(model_name: str, version: str, path: str) -> str:
    """Register a trained model artifact.

    Args:
        model_name: Human-readable model name.
        version: Semantic version string (e.g. ``"1.0.0"``).
        path: Local filesystem path to the model artifacts.

    Returns:
        A registry identifier string.

    Raises:
        NotImplementedError: Always — this is a placeholder.
    """
    logger.info(
        "Registering model {name} v{ver} from {path}",
        name=model_name,
        ver=version,
        path=path,
    )
    raise NotImplementedError("Model registry is not yet implemented.")
