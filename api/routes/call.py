"""Outbound call API route.

Provides the ``/make_call/`` endpoint for initiating outbound
voice calls via Vapi AI.
"""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends

from api.dependencies import get_validated_tool_call
from api.schemas.request_response import (
    CallRequest,
    ToolResponse,
    ValidatedToolCall,
)
from api.services.call_service import CallService
from src.utils.logger import get_logger

logger = get_logger(__name__)

router = APIRouter(tags=["call"])


def get_call_service() -> CallService:
    """Provide a fresh ``CallService`` instance.

    Returns:
        An initialised ``CallService``.
    """
    return CallService()


@router.post("/make_call/", response_model=ToolResponse)
async def make_call(
    validated: Annotated[
        ValidatedToolCall[CallRequest],
        Depends(get_validated_tool_call("makeCall", CallRequest)),
    ],
    service: Annotated[CallService, Depends(get_call_service)],
):
    """Initiate an outbound voice call via the Vapi API."""
    result = await service.make_call(validated.args)
    return ToolResponse.create(validated.tool_call_id, result)
