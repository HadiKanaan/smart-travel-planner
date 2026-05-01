"""RAG tool provides destination context retrieval with strict schema validation."""

from app.schemas.tools import RagToolInput, ToolExecutionResult
from app.schemas.trips import TripRequest
from app.services.rag_service import RagService


async def run_rag_tool(request: TripRequest, rag_service: RagService) -> ToolExecutionResult:
    """Translate trip request into retrieval query and return structured context for synthesis."""

    payload = RagToolInput(query=f"Best destinations for {', '.join(request.preferences)}")
    return await rag_service.retrieve(payload)
