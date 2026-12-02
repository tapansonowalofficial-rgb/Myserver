from types import SimpleNamespace

import jwt
import pytest
from fastapi import HTTPException
from fastapi.security import HTTPAuthorizationCredentials

from app import auth
from app.config import get_settings


def test_auth_fails_closed_when_oidc_is_not_configured(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("OIDC_JWKS_URL", raising=False)
    monkeypatch.delenv("OIDC_ISSUER", raising=False)
    monkeypatch.delenv("OIDC_AUDIENCE", raising=False)
    get_settings.cache_clear()
    try:
        with pytest.raises(HTTPException) as error:
            auth.get_current_identity(None)
        assert error.value.status_code == 503
        assert error.value.detail["code"] == "authentication_not_configured"
    finally:
        get_settings.cache_clear()


def test_auth_rejects_missing_bearer_token(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("OIDC_JWKS_URL", "https://identity.example/.well-known/jwks.json")
    monkeypatch.setenv("OIDC_ISSUER", "https://identity.example/")
    monkeypatch.setenv("OIDC_AUDIENCE", "talora-api")
    get_settings.cache_clear()
    try:
        with pytest.raises(HTTPException) as error:
            auth.get_current_identity(None)
        assert error.value.status_code == 401
    finally:
        get_settings.cache_clear()


def test_auth_verifies_signature_issuer_audience_and_required_claims(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("OIDC_JWKS_URL", "https://identity.example/.well-known/jwks.json")
    monkeypatch.setenv("OIDC_ISSUER", "https://identity.example/")
    monkeypatch.setenv("OIDC_AUDIENCE", "talora-api")
    get_settings.cache_clear()

    class FakeClient:
        def get_signing_key_from_jwt(self, token: str) -> SimpleNamespace:
            assert token == "signed-token"
            return SimpleNamespace(key="public-key")

    monkeypatch.setattr(auth, "get_jwks_client", lambda url: FakeClient())

    def fake_decode(token: str, key: str, **kwargs: object) -> dict[str, str]:
        assert token == "signed-token"
        assert key == "public-key"
        assert kwargs["algorithms"] == ["RS256"]
        assert kwargs["issuer"] == "https://identity.example/"
        assert kwargs["audience"] == "talora-api"
        return {"sub": "user-123", "iss": "https://identity.example/"}

    monkeypatch.setattr(jwt, "decode", fake_decode)
    try:
        result = auth.get_current_identity(
            HTTPAuthorizationCredentials(scheme="Bearer", credentials="signed-token")
        )
        assert result == {"sub": "user-123", "issuer": "https://identity.example/"}
    finally:
        get_settings.cache_clear()
