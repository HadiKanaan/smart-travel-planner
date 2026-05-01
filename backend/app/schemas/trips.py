"""Trip schemas define planner input and output contracts with strict validation at the edge."""

from datetime import date

from pydantic import BaseModel, Field


class TripRequest(BaseModel):
    """Trip request captures user constraints required for recommendation quality."""

    budget_usd: int = Field(ge=100, le=50000)
    start_date: date
    end_date: date
    preferences: list[str] = Field(min_length=1)
    origin_city: str = Field(min_length=2, max_length=100)


class ToolTrace(BaseModel):
    """Tool trace item powers transparency UI and persisted run diagnostics."""

    tool_name: str
    success: bool
    summary: str


class TripRecommendation(BaseModel):
    """Final recommendation includes rationale and transparent evidence references."""

    destination: str
    rationale: str
    confidence: float = Field(ge=0.0, le=1.0)
    traces: list[ToolTrace]
