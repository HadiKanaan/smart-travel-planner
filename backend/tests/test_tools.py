"""Tool tests isolate each capability with fake dependencies for deterministic behavior."""

from datetime import date

import httpx

from app.config import Settings
from app.schemas.trips import TripRequest
from app.services.ml_service import MlService
from app.services.rag_service import RagService
from app.tools.classifier_tool import run_classifier_tool
from app.tools.live_conditions_tool import run_live_conditions_tool
from app.tools.rag_tool import run_rag_tool


class DummyModel:
    pass


async def test_rag_tool_handles_missing_store() -> None:
    service = RagService(vector_store=None)
    request = TripRequest(
        budget_usd=1200,
        start_date=date(2026, 7, 1),
        end_date=date(2026, 7, 10),
        preferences=["culture"],
        origin_city="Boston",
    )
    result = await run_rag_tool(request, rag_service=service)
    assert result.success is False


async def test_classifier_tool_success() -> None:
    service = MlService(model=DummyModel())
    request = TripRequest(
        budget_usd=1200,
        start_date=date(2026, 7, 1),
        end_date=date(2026, 7, 10),
        preferences=["adventure"],
        origin_city="Boston",
    )
    result = await run_classifier_tool(request, ml_service=service)
    assert result.success is True


async def test_live_conditions_tool_success() -> None:
    request = TripRequest(
        budget_usd=1200,
        start_date=date(2026, 7, 1),
        end_date=date(2026, 7, 10),
        preferences=["relaxation"],
        origin_city="Boston",
    )
    settings = Settings(
        DATABASE_URL="postgresql+asyncpg://postgres:postgres@localhost:5432/smart_travel",
        JWT_SECRET_KEY="secret",
        AZURE_OPENAI_API_KEY="key",
        AZURE_OPENAI_ENDPOINT="https://example-resource.openai.azure.com/",
        AZURE_OPENAI_API_VERSION="2024-12-01-preview",
        LANGSMITH_API_KEY="key",
        WEATHER_API_BASE_URL="https://api.open-meteo.com/v1",
        FLIGHTS_API_BASE_URL="https://api.aviationstack.com/v1",
        FX_API_BASE_URL="https://api.exchangerate.host",
        WEBHOOK_DISCORD_URL="https://discord.com/api/webhooks/test",
    )
    async with httpx.AsyncClient() as client:
        result = await run_live_conditions_tool(request, settings=settings, client=client)
    assert result.success is True
