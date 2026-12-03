from datetime import timedelta
from uuid import uuid4

from fastapi.testclient import TestClient

from app.auth import get_current_identity
from app.config import get_settings
from app.database import get_db_session
from app.main import app


class FakeResult:
    def __init__(self, scalar=None):
        self.scalar = scalar

    def scalar_one_or_none(self):
        return self.scalar


class FakeSession:
    def __init__(self, user_id, status):
        self.user_id = user_id
        self.status = status
        self.calls = []

    async def execute(self, statement, params):
        self.calls.append((str(statement), params))
        if len(self.calls) == 1:
            return FakeResult(self.user_id)
        return FakeResult(self.status)


def install_overrides(session):
    async def identity():
        return {"sub": "verified-user", "issuer": "https://identity.example/"}

    async def database():
        yield session

    app.dependency_overrides[get_current_identity] = identity
    app.dependency_overrides[get_db_session] = database


def clear_overrides():
    app.dependency_overrides.clear()
    get_settings.cache_clear()


def test_media_token_is_not_issued_for_non_member(monkeypatch):
    monkeypatch.setenv("LIVEKIT_URL", "wss://media.example")
    monkeypatch.setenv("LIVEKIT_API_KEY", "test-key")
    monkeypatch.setenv("LIVEKIT_API_SECRET", "test-secret")
    get_settings.cache_clear()
    session = FakeSession(uuid4(), None)
    install_overrides(session)
    try:
        response = TestClient(app).post(f"/api/v1/conversations/{uuid4()}/media-token")
        assert response.status_code == 404
        assert len(session.calls) == 2
    finally:
        clear_overrides()


def test_media_token_requires_livekit_provider_configuration(monkeypatch):
    monkeypatch.delenv("LIVEKIT_URL", raising=False)
    monkeypatch.delenv("LIVEKIT_API_KEY", raising=False)
    monkeypatch.delenv("LIVEKIT_API_SECRET", raising=False)
    get_settings.cache_clear()
    session = FakeSession(uuid4(), "scheduled")
    install_overrides(session)
    try:
        response = TestClient(app).post(f"/api/v1/conversations/{uuid4()}/media-token")
        assert response.status_code == 503
        assert response.json()["detail"]["code"] == "media_provider_not_configured"
    finally:
        clear_overrides()


def test_media_token_uses_opaque_identity_scoped_room_and_short_ttl(monkeypatch):
    from livekit import api
    import app.routes.media as media

    user_id = uuid4()
    conversation_id = uuid4()
    monkeypatch.setenv("LIVEKIT_URL", "wss://media.example")
    monkeypatch.setenv("LIVEKIT_API_KEY", "test-key")
    monkeypatch.setenv("LIVEKIT_API_SECRET", "test-secret")
    get_settings.cache_clear()

    captured = {}

    class FakeGrants:
        def __init__(self, **kwargs):
            captured["grants"] = kwargs

    class FakeAccessToken:
        def __init__(self, key, secret):
            captured["key"] = key
            captured["secret"] = secret

        def with_identity(self, identity):
            captured["identity"] = identity
            return self

        def with_grants(self, grants):
            captured["grant_object"] = grants
            return self

        def with_ttl(self, ttl):
            captured["ttl"] = ttl
            return self

        def to_jwt(self):
            return "signed-test-token-" + ("x" * 40)

    monkeypatch.setattr(api, "VideoGrants", FakeGrants)
    monkeypatch.setattr(api, "AccessToken", FakeAccessToken)
    session = FakeSession(user_id, "active")
    install_overrides(session)
    try:
        response = TestClient(app).post(
            f"/api/v1/conversations/{conversation_id}/media-token"
        )
        assert response.status_code == 200
        body = response.json()
        assert body["server_url"] == "wss://media.example"
        assert body["participant_token"] == "signed-test-token-" + ("x" * 40)
        assert body["room_name"] == f"talora-{conversation_id}"
        assert captured["identity"] == str(user_id)
        assert captured["grants"] == {
            "room_join": True,
            "room": f"talora-{conversation_id}",
            "can_publish": True,
            "can_subscribe": True,
            "can_publish_data": True,
        }
        assert captured["ttl"] == timedelta(seconds=600)
        assert "test-secret" not in body["participant_token"]
    finally:
        clear_overrides()


def test_ended_conversation_cannot_receive_media_token(monkeypatch):
    monkeypatch.setenv("LIVEKIT_URL", "wss://media.example")
    monkeypatch.setenv("LIVEKIT_API_KEY", "test-key")
    monkeypatch.setenv("LIVEKIT_API_SECRET", "test-secret")
    get_settings.cache_clear()
    session = FakeSession(uuid4(), "ended")
    install_overrides(session)
    try:
        response = TestClient(app).post(f"/api/v1/conversations/{uuid4()}/media-token")
        assert response.status_code == 409
        assert response.json()["detail"]["code"] == "conversation_not_joinable"
    finally:
        clear_overrides()


def test_production_rejects_insecure_livekit_websocket(monkeypatch):
    monkeypatch.setenv("ENVIRONMENT", "production")
    monkeypatch.setenv("LIVEKIT_URL", "ws://media.example")
    monkeypatch.setenv("LIVEKIT_API_KEY", "test-key")
    monkeypatch.setenv("LIVEKIT_API_SECRET", "test-secret")
    get_settings.cache_clear()
    session = FakeSession(uuid4(), "active")
    install_overrides(session)
    try:
        response = TestClient(app).post(f"/api/v1/conversations/{uuid4()}/media-token")
        assert response.status_code == 503
        assert response.json()["detail"]["code"] == "media_provider_configuration_invalid"
    finally:
        clear_overrides()
