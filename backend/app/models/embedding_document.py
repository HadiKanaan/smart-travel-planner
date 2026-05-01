"""EmbeddingDocument stores retrievable chunks in the same transactional database as app data."""

from sqlalchemy import String, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, TimestampMixin, UUIDPrimaryKeyMixin


class EmbeddingDocument(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Persist vectorized corpus metadata for reproducible RAG behavior and filtering."""

    __tablename__ = "embedding_documents"

    source: Mapped[str] = mapped_column(String(255), nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    chunk_text: Mapped[str] = mapped_column(Text, nullable=False)
    document_metadata: Mapped[dict] = mapped_column("metadata", JSONB, nullable=False, default=dict)
