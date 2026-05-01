"""Trips routes expose request/response contracts for planner UI integration."""

from fastapi import APIRouter

from app.schemas.trips import ToolTrace, TripRecommendation, TripRequest

router = APIRouter(tags=["trips"])


@router.post("/trips/recommendation", response_model=TripRecommendation)
async def get_trip_recommendation(payload: TripRequest) -> TripRecommendation:
    """Provide a simple async placeholder endpoint while full agent orchestration is implemented."""

    _ = payload
    return TripRecommendation(
        destination="Lisbon",
        rationale="Endpoint scaffold is active; full recommendation synthesis is implemented in agent route.",
        confidence=0.5,
        traces=[ToolTrace(tool_name="none", success=True, summary="scaffold")],
    )
