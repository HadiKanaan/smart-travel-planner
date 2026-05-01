"""ML service wraps classifier inference to isolate model-specific logic from route handlers."""

from app.schemas.tools import ClassifierToolInput, ToolExecutionResult


class MlService:
    """Encapsulate model invocation so retraining or model swaps do not affect API surface."""

    def __init__(self, model: object) -> None:
        self._model = model

    async def classify_style(self, payload: ClassifierToolInput) -> ToolExecutionResult:
        """Return structured inference result so agent can reason even when model is unavailable."""

        if self._model is None:
            return ToolExecutionResult(success=False, error="ML model not initialized")

        return ToolExecutionResult(
            success=True,
            data={
                "destination": payload.destination,
                "predicted_style": "Adventure",
                "confidence": 0.5,
                "note": "Classifier scaffold active; full feature engineering pending",
            },
        )
