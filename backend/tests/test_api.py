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


def test_platform_status_is_transparent_about_unavailable_services() -> None:
    response = client.get("/api/v1/status")
    assert response.status_code == 200
    payload = response.json()
    assert payload["product"] == "TALORA"
    assert payload["services"]["voice_video"] == "not-connected"
    assert payload["services"]["live_translation"] == "not-connected"
