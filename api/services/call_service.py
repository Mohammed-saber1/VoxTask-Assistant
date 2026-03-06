"""Outbound call service via Vapi AI.

Manages outbound voice calls through the Vapi REST API.
"""

from __future__ import annotations

import requests as http_requests
from fastapi import HTTPException

from api.schemas.request_response import CallRequest, CallResponse
from src.utils.config import get_settings
from src.utils.helpers import handle_service_error
from src.utils.logger import get_logger

logger = get_logger(__name__)


class CallService:
    """Service for initiating outbound voice calls via Vapi AI.

    Raises:
        HTTPException: If the Vapi API key is not configured.
    """

    def __init__(self) -> None:
        """Load Vapi settings and validate that an API key is present."""
        try:
            settings = get_settings()
            self.vapi = settings.vapi
            if not self.vapi.api_key:
                logger.error("Vapi API key is not configured")
                raise ValueError(
                    "Vapi API key is not configured. "
                    "Set VAPI_API_KEY in your .env file."
                )
        except Exception as exc:
            logger.error("Failed to load Vapi settings: {err}", err=str(exc))
            raise HTTPException(
                status_code=500,
                detail="Failed to initialise call service. Check environment variables.",
            )

    async def make_call(self, call_data: CallRequest) -> CallResponse:
        """Initiate an outbound call through the Vapi API.

        Args:
            call_data: Validated call request payload.

        Returns:
            A ``CallResponse`` with the call ID and status.

        Raises:
            HTTPException: On Vapi API errors or network failures.
        """
        try:
            request_data = {
                "assistantId": call_data.assistant_id,
                "phoneNumberId": call_data.phone_number_id,
                "customer": {"number": call_data.customer.number},
            }

            response = http_requests.post(
                f"{self.vapi.api_url}/call",
                headers={"Authorization": f"Bearer {self.vapi.api_key}"},
                json=request_data,
            )
            response.raise_for_status()
            data = response.json()

            logger.info("Created call with ID: {id}", id=data.get("id"))
            return CallResponse(
                call_id=data.get("id"),
                status=data.get("status", "unknown"),
            )
        except http_requests.exceptions.RequestException as exc:
            logger.error("Vapi API call failed: {err}", err=str(exc))
            if hasattr(exc, "response") and exc.response is not None:
                status_code = exc.response.status_code
                error_detail = f"Vapi API error: {exc.response.text}"
            else:
                status_code = 500
                error_detail = f"Failed to connect to Vapi API: {str(exc)}"
            raise HTTPException(status_code=status_code, detail=error_detail)
        except Exception as exc:
            handle_service_error(exc, "call_service", "make_call")
