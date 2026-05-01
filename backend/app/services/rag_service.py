"""RAG service centralizes retrieval strategy so agent behavior stays consistent across routes."""

from app.schemas.tools import RagToolInput, ToolExecutionResult


class RagService:
    """Encapsulate destination knowledge retrieval to keep tool function lightweight and reusable."""

    def __init__(self, vector_store: object) -> None:
        self._vector_store = vector_store

    async def retrieve(self, payload: RagToolInput) -> ToolExecutionResult:
        """Return structured retrieval output to avoid cascading failures in agent loops."""

        if self._vector_store is None:
            return ToolExecutionResult(success=False, error="Vector store not initialized")

        return ToolExecutionResult(
            success=True,
            data={
                "query": payload.query,
                "documents": [],
                "message": "RAG retrieval scaffold connected; ingestion pending implementation",
            },
        )
