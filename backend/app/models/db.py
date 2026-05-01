"""Async engine/session management is centralized for dependency injection and testing."""

from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker, create_async_engine

from app.models.base import Base

engine: AsyncEngine | None = None
session_factory: async_sessionmaker[AsyncSession] | None = None


def init_engine(database_url: str) -> None:
    """Initialize singleton engine once during startup so pools are shared efficiently."""

    global engine, session_factory
    if engine is None:
        engine = create_async_engine(database_url, pool_pre_ping=True)
        session_factory = async_sessionmaker(engine, expire_on_commit=False)


async def close_engine() -> None:
    """Dispose engine at shutdown to release network sockets and pooled connections cleanly."""

    global engine
    if engine is not None:
        await engine.dispose()


async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    """Provide per-request async sessions from the singleton session factory."""

    if session_factory is None:
        raise RuntimeError("Session factory was not initialized in lifespan startup")
    async with session_factory() as session:
        yield session


async def create_all_tables() -> None:
    """Development helper keeps schema bootstrap scriptable before full migration workflow."""

    if engine is None:
        raise RuntimeError("Engine not initialized")
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)
