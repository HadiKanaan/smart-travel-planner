"""Classifier tool scores destination style compatibility for user constraints."""

from app.schemas.tools import ClassifierToolInput, ToolExecutionResult
from app.schemas.trips import TripRequest
from app.services.ml_service import MlService


async def run_classifier_tool(request: TripRequest, ml_service: MlService) -> ToolExecutionResult:
    """Validate and pass feature payload into classifier service for travel-style prediction."""

    payload = ClassifierToolInput(
        destination="Lisbon",
        budget_usd=request.budget_usd,
        preferences=request.preferences,
    )
    return await ml_service.classify_style(payload)
