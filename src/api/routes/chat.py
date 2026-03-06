import logging
from typing import Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from src.services.ollama_service import OllamaService

logger = logging.getLogger(__name__)

router = APIRouter(tags=["chat"])

# Singleton service instance — created on first request
_ollama_service: Optional[OllamaService] = None


def _get_ollama_service() -> OllamaService:
    global _ollama_service
    if _ollama_service is None:
        _ollama_service = OllamaService()
    return _ollama_service


# ── Request / Response models ───────────────────────────────────────────────
class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, description="User message to the assistant")
    session_id: str = Field(
        default="default",
        description="Session ID for conversation history (use different IDs for separate conversations)",
    )


class ChatResponse(BaseModel):
    reply: str = Field(..., description="Assistant response")
    session_id: str = Field(..., description="Session ID used")


# ── Endpoints ───────────────────────────────────────────────────────────────
@router.post("/chat/", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Send a natural-language message to the Ollama-powered personal assistant.

    The assistant can manage your **todos**, **reminders**, and **calendar events**
    by calling the appropriate tools automatically.
    """
    service = _get_ollama_service()

    if not service.health_check():
        raise HTTPException(
            status_code=503,
            detail="Ollama server is not reachable. Make sure Ollama is running (ollama serve).",
        )

    try:
        reply = await service.chat(request.message, request.session_id)
        return ChatResponse(reply=reply, session_id=request.session_id)
    except Exception as e:
        logger.error(f"Chat error: {e}")
        raise HTTPException(status_code=500, detail=f"Chat failed: {str(e)}")


@router.get("/chat/health")
async def chat_health():
    """Check if the Ollama backend is reachable."""
    service = _get_ollama_service()
    healthy = service.health_check()
    return {
        "status": "ok" if healthy else "unavailable",
        "model": service.settings.ollama_model,
        "base_url": service.settings.ollama_base_url,
    }
