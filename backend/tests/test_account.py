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
