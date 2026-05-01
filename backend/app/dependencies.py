"""Dependency factories keep shared resources injectable and testable."""

from collections.abc import AsyncGenerator
from typing import Any

import httpx
from fastapi import Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import Settings, get_settings
from app.models.db import get_db_session
from app.services.ml_service import MlService
from app.services.rag_service import RagService
from app.services.webhook_service import WebhookService


def get_app_state(request: Request) -> Any:
    """Read app state so routes and services can access startup singletons through DI."""

    return request.app.state


def get_http_client(state: Any = Depends(get_app_state)) -> httpx.AsyncClient:
    """Expose the singleton AsyncClient to avoid per-request connection churn."""

    return state.http_client


def get_ml_model(state: Any = Depends(get_app_state)) -> Any:
    """Expose preloaded classifier pipeline; loading per request would be a performance bug."""

    return state.ml_model


def get_vector_store(state: Any = Depends(get_app_state)) -> Any:
    """Expose vector store handle loaded at startup for consistent retrieval performance."""

    return state.vector_store


def get_llm_clients(state: Any = Depends(get_app_state)) -> dict[str, Any]:
    """Provide cheap and strong model handles from lifespan-initialized resources."""

    return state.llm_clients


def get_rag_service(vector_store: Any = Depends(get_vector_store)) -> RagService:
    """Construct retrieval service through DI so routes avoid inline instantiation patterns."""

    return RagService(vector_store)


def get_ml_service(model: Any = Depends(get_ml_model)) -> MlService:
    """Construct ML service through DI for test overrides and cleaner route handlers."""

    return MlService(model)


def get_webhook_service(client: httpx.AsyncClient = Depends(get_http_client)) -> WebhookService:
    """Construct webhook service through DI to keep side-effect policies centralized."""

    return WebhookService(client)


def get_current_user_id() -> str:
    """Placeholder auth dependency for scaffold stage; replaced with JWT validation in auth phase."""

    return "demo-user-id"


async def get_session() -> AsyncGenerator[AsyncSession, None]:
    """Yield async DB sessions so request handlers can compose transactions safely."""

    async for session in get_db_session():
        yield session


def get_runtime_settings() -> Settings:
    """Expose settings dependency to keep handlers and services pure and configurable."""

    return get_settings()
