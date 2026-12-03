from datetime import datetime, timezone
from uuid import uuid4

import pytest
from pydantic import ValidationError

from app.schemas import UserProfile, UserProfileUpdate


def test_profile_response_contains_only_public_profile_fields() -> None:
    profile = UserProfile(
        id=uuid4(),
        display_name="TALORA User",
        primary_language="en",
        created_at=datetime.now(timezone.utc),
    )
    assert set(profile.model_dump()) == {
        "id", "display_name", "primary_language", "created_at"
    }


def test_profile_update_rejects_unknown_fields() -> None:
    with pytest.raises(ValidationError):
        UserProfileUpdate.model_validate({"role": "owner"})


def test_profile_update_validates_language_code() -> None:
    with pytest.raises(ValidationError):
        UserProfileUpdate.model_validate({"primary_language": "not-a-language-code"})


def test_account_profile_requires_database_and_authenticated_identity(monkeypatch) -> None:
    from fastapi.testclient import TestClient

    from app.auth import get_current_identity
    from app.main import app

    monkeypatch.delenv("DATABASE_URL", raising=False)
    from app.database import get_engine
    from app.config import get_settings
    get_settings.cache_clear()
    get_engine.cache_clear()
    app.dependency_overrides[get_current_identity] = lambda: {
        "sub": "oidc-user-1",
        "issuer": "https://identity.example/",
    }
    try:
        response = TestClient(app).get("/api/v1/account/me")
        assert response.status_code == 503
        assert response.json()["detail"]["code"] == "database_not_configured"
    finally:
        app.dependency_overrides.clear()
        get_engine.cache_clear()
        get_settings.cache_clear()


def test_profile_update_rejects_blank_display_name() -> None:
    with pytest.raises(ValidationError):
        UserProfileUpdate.model_validate({"display_name": "   "})


def test_profile_update_allows_explicit_clear_of_optional_fields() -> None:
    update = UserProfileUpdate.model_validate({"display_name": None})
    assert update.model_dump(exclude_unset=True) == {"display_name": None}


def test_get_me_provisions_profile_for_verified_identity(monkeypatch) -> None:
    import asyncio
    from datetime import datetime, timezone
    from uuid import uuid4

    from fastapi.testclient import TestClient

    from app.auth import get_current_identity
    from app.database import get_db_session
    from app.main import app

    user_id = uuid4()
    created_at = datetime.now(timezone.utc)

    class MappingResult:
        def mappings(self):
            return self

        def one(self):
            return {
                "id": user_id,
                "display_name": None,
                "primary_language": None,
                "created_at": created_at,
            }

    class FakeSession:
        async def execute(self, statement, params):
            assert params["auth_subject"] == "oidc-user-42"
            return MappingResult()

        async def commit(self):
            return None

    async def session_override():
        yield FakeSession()

    app.dependency_overrides[get_current_identity] = lambda: {
        "sub": "oidc-user-42",
        "issuer": "https://identity.example/",
    }
    app.dependency_overrides[get_db_session] = session_override
    try:
        response = TestClient(app).get("/api/v1/account/me")
        assert response.status_code == 200
        assert response.json()["id"] == str(user_id)
        assert response.json()["display_name"] is None
    finally:
        app.dependency_overrides.clear()


def test_patch_me_updates_only_authenticated_profile(monkeypatch) -> None:
    from datetime import datetime, timezone
    from uuid import uuid4

    from fastapi.testclient import TestClient

    from app.auth import get_current_identity
    from app.database import get_db_session
    from app.main import app

    user_id = uuid4()
    created_at = datetime.now(timezone.utc)

    class MappingResult:
        def mappings(self):
            return self

        def one_or_none(self):
            return {
                "id": user_id,
                "display_name": "New display",
                "primary_language": "es",
                "created_at": created_at,
            }

    class FakeSession:
        async def execute(self, statement, params):
            assert params["auth_subject"] == "oidc-user-42"
            assert params["display_name"] == "New display"
            assert params["primary_language"] == "es"
            return MappingResult()

        async def commit(self):
            return None

    async def session_override():
        yield FakeSession()

    app.dependency_overrides[get_current_identity] = lambda: {
        "sub": "oidc-user-42",
        "issuer": "https://identity.example/",
    }
    app.dependency_overrides[get_db_session] = session_override
    try:
        response = TestClient(app).patch(
            "/api/v1/account/me",
            json={"display_name": "New display", "primary_language": "es"},
        )
        assert response.status_code == 200
        assert response.json()["display_name"] == "New display"
        assert response.json()["primary_language"] == "es"
    finally:
        app.dependency_overrides.clear()
