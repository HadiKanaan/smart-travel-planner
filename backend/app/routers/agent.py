"""Agent routes orchestrate tool execution and persistence for per-user planning sessions."""

from datetime import UTC, datetime

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import Settings
from app.dependencies import (
    get_current_user_id,
    get_http_client,
    get_llm_clients,
    get_ml_service,
    get_rag_service,
    get_runtime_settings,
    get_session,
    get_webhook_service,
)
from app.models.agent_run import AgentRun
from app.schemas.trips import TripRecommendation, TripRequest
from app.schemas.webhooks import AgentCompletionWebhook, WebhookTarget
from app.services.agent_service import AgentContext, AgentService
from app.services.ml_service import MlService
from app.services.rag_service import RagService
from app.services.webhook_service import WebhookService
from app.tools.classifier_tool import run_classifier_tool
from app.tools.live_conditions_tool import run_live_conditions_tool
from app.tools.rag_tool import run_rag_tool

router = APIRouter(tags=["agent"])


@router.post("/agent/run", response_model=TripRecommendation)
async def run_agent(
    payload: TripRequest,
    user_id: str = Depends(get_current_user_id),
    session: AsyncSession = Depends(get_session),
    settings: Settings = Depends(get_runtime_settings),
    http_client=Depends(get_http_client),
    ml_service: MlService = Depends(get_ml_service),
    rag_service: RagService = Depends(get_rag_service),
    webhook_service: WebhookService = Depends(get_webhook_service),
    llm_clients=Depends(get_llm_clients),
) -> TripRecommendation:
    """Execute the planner flow with explicit tool allowlist and non-fatal webhook side effects."""

    _ = http_client

    async def rag_tool(req: TripRequest):
        return await run_rag_tool(req, rag_service=rag_service)

    async def classifier_tool(req: TripRequest):
        return await run_classifier_tool(req, ml_service=ml_service)

    async def live_tool(req: TripRequest):
        return await run_live_conditions_tool(req, settings=settings, client=http_client)

    service = AgentService(
        rag_tool=rag_tool,
        classifier_tool=classifier_tool,
        live_conditions_tool=live_tool,
    )

    context = AgentContext(
        cheap_model=llm_clients.get("cheap"),
        strong_model=llm_clients.get("strong"),
        user_id=user_id,
    )

    recommendation, token_usage = await service.run(request=payload, context=context)

    run = AgentRun(
        user_id=user_id,
        prompt=payload.model_dump_json(),
        response=recommendation.model_dump_json(),
        status="completed",
        token_usage=token_usage,
    )
    session.add(run)
    await session.commit()

    await webhook_service.try_send_completion(
        target=WebhookTarget(url=settings.webhook_discord_url),
        payload=AgentCompletionWebhook(
            user_id=user_id,
            prompt=payload.model_dump_json(),
            destination=recommendation.destination,
            response_summary=recommendation.rationale,
            created_at=datetime.now(UTC),
        ),
    )

    return recommendation
