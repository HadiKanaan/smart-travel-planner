"""Webhook schemas keep outbound payloads explicit and versionable."""

from datetime import datetime

from pydantic import BaseModel, Field, HttpUrl


class AgentCompletionWebhook(BaseModel):
    """Webhook event schema supports durable integrations without implicit payload contracts."""

    event_type: str = "agent.completed"
    user_id: str
    prompt: str
    destination: str
    response_summary: str
    created_at: datetime


class WebhookTarget(BaseModel):
    """Webhook target schema validates sink endpoint before outbound delivery attempts."""

    url: HttpUrl
    timeout_seconds: float = Field(default=5.0, ge=1.0, le=30.0)
