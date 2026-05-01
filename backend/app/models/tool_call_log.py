"""ToolCallLog stores per-tool decisions and outputs for transparency and debugging."""

from sqlalchemy import ForeignKey, String
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, TimestampMixin, UUIDPrimaryKeyMixin


class ToolCallLog(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Fine-grained tool telemetry explains how final recommendations were constructed."""

    __tablename__ = "tool_call_logs"

    run_id: Mapped[str] = mapped_column(UUID(as_uuid=True), ForeignKey("agent_runs.id"), nullable=False)
    tool_name: Mapped[str] = mapped_column(String(100), nullable=False)
    tool_input: Mapped[dict] = mapped_column(JSONB, nullable=False)
    tool_output: Mapped[dict] = mapped_column(JSONB, nullable=False)
    success: Mapped[bool] = mapped_column(nullable=False, default=True)
