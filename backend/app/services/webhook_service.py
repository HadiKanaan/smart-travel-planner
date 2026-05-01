"""Webhook service decouples outbound notifications from user-facing request latency and reliability."""

import httpx
from tenacity import retry, stop_after_attempt, wait_exponential

from app.logging import get_logger
from app.schemas.webhooks import AgentCompletionWebhook, WebhookTarget

logger = get_logger("app.services.webhook")


class WebhookService:
    """Dispatch completion events with retries while isolating failures from primary response path."""

    def __init__(self, client: httpx.AsyncClient) -> None:
        self._client = client

    @retry(wait=wait_exponential(multiplier=1, min=1, max=8), stop=stop_after_attempt(3), reraise=True)
    async def send_completion(self, target: WebhookTarget, payload: AgentCompletionWebhook) -> None:
        """Retry transient network errors to improve delivery success for non-critical integrations."""

        response = await self._client.post(
            str(target.url),
            json=payload.model_dump(mode="json"),
            timeout=target.timeout_seconds,
        )
        response.raise_for_status()

    async def try_send_completion(self, target: WebhookTarget, payload: AgentCompletionWebhook) -> None:
        """Log failures instead of raising so webhook issues never fail user-visible planner responses."""

        try:
            await self.send_completion(target=target, payload=payload)
            logger.info("webhook_delivered", target=str(target.url))
        except Exception as exc:
            logger.error("webhook_delivery_failed", target=str(target.url), error=str(exc))
