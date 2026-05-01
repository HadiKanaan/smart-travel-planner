"""Centralized settings enforce typed startup config and avoid scattered env lookups."""

from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Typed settings fail fast at startup so runtime behavior is predictable."""

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = Field(default="Smart Travel Planner API", alias="APP_NAME")
    app_env: str = Field(default="dev", alias="APP_ENV")
    app_debug: bool = Field(default=True, alias="APP_DEBUG")
    api_v1_prefix: str = Field(default="/api/v1", alias="API_V1_PREFIX")

    database_url: str = Field(alias="DATABASE_URL")
    jwt_secret_key: str = Field(alias="JWT_SECRET_KEY")
    jwt_algorithm: str = Field(default="HS256", alias="JWT_ALGORITHM")
    jwt_expire_minutes: int = Field(default=60, alias="JWT_EXPIRE_MINUTES")

    azure_openai_api_key: str = Field(alias="AZURE_OPENAI_API_KEY")
    azure_openai_endpoint: str = Field(alias="AZURE_OPENAI_ENDPOINT")
    azure_openai_api_version: str = Field(alias="AZURE_OPENAI_API_VERSION")
    azure_openai_cheap_deployment: str = Field(
        default="gpt-4.1-mini",
        alias="AZURE_OPENAI_CHEAP_DEPLOYMENT",
    )
    azure_openai_strong_deployment: str = Field(
        default="gpt-4.1",
        alias="AZURE_OPENAI_STRONG_DEPLOYMENT",
    )
    cheap_llm_model: str = Field(default="gpt-4o-mini", alias="CHEAP_LLM_MODEL")
    strong_llm_model: str = Field(default="gpt-4.1", alias="STRONG_LLM_MODEL")

    # Cost estimates (USD per 1k tokens). These are configurable and used for run cost reporting.
    cheap_llm_cost_per_1k: float = Field(default=0.003, alias="CHEAP_LLM_COST_PER_1K")
    strong_llm_cost_per_1k: float = Field(default=0.03, alias="STRONG_LLM_COST_PER_1K")

    langsmith_tracing: bool = Field(default=True, alias="LANGSMITH_TRACING")
    langsmith_api_key: str = Field(alias="LANGSMITH_API_KEY")
    langsmith_project: str = Field(default="smart-travel-planner", alias="LANGSMITH_PROJECT")

    weather_api_base_url: str = Field(alias="WEATHER_API_BASE_URL")
    flights_api_base_url: str = Field(alias="FLIGHTS_API_BASE_URL")
    fx_api_base_url: str = Field(alias="FX_API_BASE_URL")

    webhook_discord_url: str = Field(alias="WEBHOOK_DISCORD_URL")


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Cache settings once because environment should be immutable during process lifetime."""

    return Settings()
