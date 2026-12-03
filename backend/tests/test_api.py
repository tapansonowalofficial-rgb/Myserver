from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_liveness_endpoint() -> None:
    response = client.get("/health/live")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_readiness_reports_unconfigured_database_honestly() -> None:
    response = client.get("/health/ready")
    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "foundation-ready"
    assert payload["dependencies"]["database"] == "not-configured"


def test_platform_status_is_transparent_about_unavailable_services(monkeypatch) -> None:
    from app.config import get_settings

    for key in ("OIDC_ISSUER", "OIDC_AUDIENCE", "OIDC_JWKS_URL",
                "DATABASE_URL", "LIVEKIT_URL", "LIVEKIT_API_KEY", "LIVEKIT_API_SECRET"):
        monkeypatch.delenv(key, raising=False)
    get_settings.cache_clear()
    try:
        response = client.get("/api/v1/status")
        assert response.status_code == 200
        payload = response.json()
        assert payload["product"] == "TALORA"
        assert payload["services"]["media_token_issuance"] == "not-configured"
        assert payload["services"]["voice_video_clients"] == "not-implemented"
        assert payload["services"]["live_translation"] == "not-connected"
    finally:
        get_settings.cache_clear()


def test_platform_status_reports_livekit_configuration_without_claiming_calls_work(monkeypatch) -> None:
    from app.config import get_settings

    monkeypatch.setenv("LIVEKIT_URL", "wss://media.example")
    monkeypatch.setenv("LIVEKIT_API_KEY", "test-key")
    monkeypatch.setenv("LIVEKIT_API_SECRET", "test-secret")
    get_settings.cache_clear()
    try:
        payload = client.get("/api/v1/status").json()
        assert payload["services"]["media_token_issuance"] == "ready"
        assert payload["services"]["voice_video_clients"] == "not-implemented"
    finally:
        get_settings.cache_clear()


def test_account_endpoint_rejects_missing_token_when_provider_is_configured(
    monkeypatch,
) -> None:
    from app.config import get_settings

    monkeypatch.setenv("OIDC_JWKS_URL", "https://identity.example/.well-known/jwks.json")
    monkeypatch.setenv("OIDC_ISSUER", "https://identity.example/")
    monkeypatch.setenv("OIDC_AUDIENCE", "talora-api")
    get_settings.cache_clear()
    try:
        response = client.get("/api/v1/account/me")
        assert response.status_code == 401
        assert response.json()["detail"]["code"] == "authentication_required"
    finally:
        get_settings.cache_clear()
