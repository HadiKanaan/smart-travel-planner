"""Webhook routes support delivery tests and future target management operations."""

from datetime import UTC, datetime

from fastapi import APIRouter, Depends

from app.config import Settings
from app.dependencies import get_http_client, get_runtime_settings
from app.schemas.webhooks import AgentCompletionWebhook, WebhookTarget
from app.services.webhook_service import WebhookService

router = APIRouter(tags=["webhooks"])


@router.post("/webhooks/test")
async def test_webhook(
    settings: Settings = Depends(get_runtime_settings),
    http_client=Depends(get_http_client),
) -> dict:
    """Expose a lightweight delivery check endpoint to validate webhook configuration quickly."""

    service = WebhookService(http_client)
    payload = AgentCompletionWebhook(
        user_id="demo-user",
        prompt="test",
        destination="Lisbon",
        response_summary="Webhook test event",
        created_at=datetime.now(UTC),
    )
    await service.try_send_completion(WebhookTarget(url=settings.webhook_discord_url), payload)
    return {"ok": True}
