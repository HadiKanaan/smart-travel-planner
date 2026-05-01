"""Application entrypoint wires lifespan singletons and route modules."""

from contextlib import asynccontextmanager
from pathlib import Path

import httpx
import joblib
from fastapi import FastAPI

from app.config import get_settings
from app.logging import configure_logging, get_logger
from app.models.db import close_engine, init_engine
from app.routers import agent, auth, trips, webhooks

logger = get_logger("app.main")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Create expensive resources once because re-instantiation per request is wasteful and fragile."""

    settings = get_settings()
    configure_logging()
    init_engine(settings.database_url)

    model_path = Path("app/ml/saved/destination_classifier.joblib")
    # Singleton note: model should always be loaded once at startup.
    app.state.ml_model = joblib.load(model_path) if model_path.exists() else None
    app.state.vector_store = None

    # Create a shared HTTP client first so LLM wrappers can reuse the same pool.
    app.state.http_client = httpx.AsyncClient(timeout=httpx.Timeout(30.0))

    # Wire real Azure OpenAI clients for cheap and strong deployments when available.
    try:
        from app.utils.azure_openai import AzureOpenAIClient

        # reuse settings already obtained above
        cheap_client = AzureOpenAIClient(
            app.state.http_client,
            settings.azure_openai_endpoint,
            settings.azure_openai_api_key,
            settings.azure_openai_api_version,
            settings.azure_openai_cheap_deployment,
        )
        strong_client = AzureOpenAIClient(
            app.state.http_client,
            settings.azure_openai_endpoint,
            settings.azure_openai_api_key,
            settings.azure_openai_api_version,
            settings.azure_openai_strong_deployment,
        )
        app.state.llm_clients = {"cheap": cheap_client, "strong": strong_client}
    except Exception:
        # If wiring fails, keep simulated/None clients to maintain runnable scaffold.
        app.state.llm_clients = {"cheap": None, "strong": None}

    logger.info("startup_complete", env=settings.app_env)
    try:
        yield
    finally:
        await app.state.http_client.aclose()
        await close_engine()
        logger.info("shutdown_complete")


def create_app() -> FastAPI:
    """App factory keeps startup deterministic for production runtime and test harnesses."""

    settings = get_settings()
    application = FastAPI(title=settings.app_name, debug=settings.app_debug, lifespan=lifespan)
    application.include_router(auth.router, prefix=settings.api_v1_prefix)
    application.include_router(trips.router, prefix=settings.api_v1_prefix)
    application.include_router(agent.router, prefix=settings.api_v1_prefix)
    application.include_router(webhooks.router, prefix=settings.api_v1_prefix)
    return application


app: FastAPI = create_app()
