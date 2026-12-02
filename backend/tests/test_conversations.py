from datetime import datetime, timezone
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from app.auth import get_current_identity
from app.database import get_db_session
from app.main import app
from app.schemas import ConversationCreate


def test_conversation_rejects_naive_start_time() -> None:
    with pytest.raises(ValidationError):
        ConversationCreate.model_validate(
            {"title": "Planning", "kind": "meeting", "starts_at": "2026-12-03T10:00:00"}
        )


def test_conversation_rejects_duplicate_target_languages() -> None:
    with pytest.raises(ValidationError):
        ConversationCreate.model_validate(
            {
                "title": "Planning",
                "kind": "meeting",
                "target_languages": ["en", "en"],
            }
        )


class FakeResult:
    def __init__(self, *, scalar=None, row=None):
        self.scalar = scalar
        self.row = row

    def scalar_one_or_none(self):
        return self.scalar

    def mappings(self):
        return self

    def one_or_none(self):
        return self.row


class FakeSession:
    def __init__(self, row):
        self.user_id = uuid4()
        self.row = row
        self.calls = []

    async def execute(self, statement, params):
        self.calls.append((str(statement), params))
        if len(self.calls) == 1:
            return FakeResult(scalar=self.user_id)
        return FakeResult(row=self.row)

    async def commit(self):
        return None


def test_conversation_detail_query_is_scoped_to_authenticated_membership() -> None:
    conversation_id = uuid4()
    session = FakeSession(
        {
            "id": conversation_id,
            "title": "Private call",
            "kind": "voice",
            "status": "scheduled",
            "starts_at": None,
            "created_at": datetime.now(timezone.utc),
        }
    )

    async def current_identity():
        return {"sub": "verified-oidc-sub", "issuer": "https://identity.example/"}

    async def database_session():
        yield session

    app.dependency_overrides[get_current_identity] = current_identity
    app.dependency_overrides[get_db_session] = database_session
    try:
        response = TestClient(app).get(f"/api/v1/conversations/{conversation_id}")
        assert response.status_code == 200
        assert response.json()["title"] == "Private call"
        query, params = session.calls[1]
        assert "p.user_id = :user_id" in query
        assert params["user_id"] == session.user_id
    finally:
        app.dependency_overrides.clear()


def test_conversation_not_found_for_non_member() -> None:
    session = FakeSession(None)

    async def current_identity():
        return {"sub": "verified-oidc-sub", "issuer": "https://identity.example/"}

    async def database_session():
        yield session

    app.dependency_overrides[get_current_identity] = current_identity
    app.dependency_overrides[get_db_session] = database_session
    try:
        response = TestClient(app).get(f"/api/v1/conversations/{uuid4()}")
        assert response.status_code == 404
    finally:
        app.dependency_overrides.clear()
