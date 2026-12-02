"""Optional async PostgreSQL connectivity.

No connection is created unless DATABASE_URL is configured. This module does
not create tables; schema changes are managed by reviewed migrations.
"""
from collections.abc import AsyncIterator
from functools import lru_cache

from fastapi import HTTPException
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine, AsyncSession, async_sessionmaker, create_async_engine

from app.config import get_settings


@lru_cache
def get_engine() -> AsyncEngine | None:
    database_url = get_settings().database_url
    if not database_url:
        return None
    if not database_url.startswith("postgresql+asyncpg://"):
        raise ValueError("DATABASE_URL must use the postgresql+asyncpg:// driver")
    return create_async_engine(
        database_url,
        pool_pre_ping=True,
        pool_size=5,
        max_overflow=5,
        pool_recycle=1800,
    )


def get_session_factory() -> async_sessionmaker[AsyncSession] | None:
    engine = get_engine()
    if engine is None:
        return None
    return async_sessionmaker(engine, expire_on_commit=False)


async def check_database() -> str:
    engine = get_engine()
    if engine is None:
        return "not-configured"
    async with engine.connect() as connection:
        await connection.execute(text("SELECT 1"))
    return "connected"


async def get_db_session() -> AsyncIterator[AsyncSession]:
    try:
        factory = get_session_factory()
    except ValueError:
        raise HTTPException(
            status_code=503,
            detail={"code": "database_configuration_error", "message": "Database configuration is invalid"},
        ) from None
    if factory is None:
        raise HTTPException(
            status_code=503,
            detail={"code": "database_not_configured", "message": "Database is not configured"},
        )
    async with factory() as session:
        yield session
