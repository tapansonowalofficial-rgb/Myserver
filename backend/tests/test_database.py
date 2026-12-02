import pytest

from app.database import check_database, get_engine


@pytest.mark.asyncio
async def test_database_is_not_created_without_configuration(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("DATABASE_URL", raising=False)
    get_engine.cache_clear()
    try:
        assert await check_database() == "not-configured"
    finally:
        get_engine.cache_clear()


def test_database_url_requires_async_postgres_driver(monkeypatch: pytest.MonkeyPatch) -> None:
    from app.config import get_settings

    monkeypatch.setenv("DATABASE_URL", "postgres://example.invalid/db")
    get_settings.cache_clear()
    get_engine.cache_clear()
    try:
        with pytest.raises(ValueError, match="postgresql\+asyncpg"):
            get_engine()
    finally:
        get_engine.cache_clear()
        get_settings.cache_clear()
