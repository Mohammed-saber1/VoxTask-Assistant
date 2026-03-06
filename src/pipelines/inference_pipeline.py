"""Inference pipeline orchestration.

Provides a high-level function to wire together the Ollama service
for end-to-end inference without going through the HTTP API layer.
"""

from __future__ import annotations

from src.models.predict import OllamaService
from src.utils.logger import get_logger

logger = get_logger(__name__)

# Module-level singleton (lazy-initialised)
_service: OllamaService | None = None


def get_inference_service() -> OllamaService:
    """Return a cached :class:`OllamaService` singleton.

    Returns:
        The shared ``OllamaService`` instance.
    """
    global _service
    if _service is None:
        _service = OllamaService()
    return _service


async def run_inference(message: str, session_id: str = "default") -> str:
    """Run an end-to-end inference pass.

    Args:
        message: User's natural-language input.
        session_id: Conversation session identifier.

    Returns:
        The assistant's text response.
    """
    service = get_inference_service()
    logger.info(
        "Inference pipeline — session={sid}, message_length={n}",
        sid=session_id,
        n=len(message),
    )
    return await service.chat(message, session_id)
