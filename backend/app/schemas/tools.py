"""Tool schemas enforce strict validation before tool functions execute."""

from pydantic import BaseModel, Field


class RagToolInput(BaseModel):
    """RAG input controls retrieval query and top-k behavior at boundary."""

    query: str = Field(min_length=3, max_length=500)
    top_k: int = Field(default=4, ge=1, le=10)


class ClassifierToolInput(BaseModel):
    """Classifier input captures normalized destination features for style prediction."""

    destination: str = Field(min_length=2, max_length=100)
    budget_usd: int = Field(ge=100, le=50000)
    preferences: list[str] = Field(min_length=1)


class LiveConditionsToolInput(BaseModel):
    """Live tool input limits API fan-out by requiring concrete destination and currency context."""

    destination: str = Field(min_length=2, max_length=100)
    from_currency: str = Field(min_length=3, max_length=3)
    to_currency: str = Field(min_length=3, max_length=3)


class ToolExecutionResult(BaseModel):
    """Uniform tool result allows agent loop to continue even on partial failures."""

    success: bool
    data: dict = Field(default_factory=dict)
    error: str | None = None
