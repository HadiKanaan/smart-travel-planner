"""E2E test validates agent route contracts while mocking external side effects."""

from datetime import date

from app.schemas.trips import TripRequest
from app.services.agent_service import AgentContext, AgentService


async def test_agent_service_runs_all_tools() -> None:
    async def rag_tool(_req: TripRequest):
        return type("Result", (), {"success": True, "error": None})()

    async def classifier_tool(_req: TripRequest):
        return type("Result", (), {"success": True, "error": None})()

    async def live_tool(_req: TripRequest):
        return type("Result", (), {"success": False, "error": "upstream timeout"})()

    service = AgentService(
        rag_tool=rag_tool,
        classifier_tool=classifier_tool,
        live_conditions_tool=live_tool,
    )

    recommendation = await service.run(
        request=TripRequest(
            budget_usd=1500,
            start_date=date(2026, 9, 1),
            end_date=date(2026, 9, 8),
            preferences=["culture"],
            origin_city="Paris",
        ),
        context=AgentContext(cheap_model=None, strong_model=None, user_id="demo"),
    )
    assert recommendation.destination
    assert len(recommendation.traces) == 3
