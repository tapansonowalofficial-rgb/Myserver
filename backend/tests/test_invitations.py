from datetime import datetime, timezone
from hashlib import sha256
from uuid import uuid4

from fastapi.testclient import TestClient

from app.auth import get_current_identity
from app.database import get_db_session
from app.main import app


class FakeResult:
    def __init__(self, *, scalar=None, row=None):
        self.scalar = scalar
        self.row = row

    def scalar_one_or_none(self):
        return self.scalar

    def mappings(self):
        return self

    def one(self):
        return self.row

    def one_or_none(self):
        return self.row


class FakeSession:
    def __init__(self, results):
        self.results = list(results)
        self.calls = []
        self.commits = 0

    async def execute(self, statement, params):
        self.calls.append((str(statement), params))
        return self.results.pop(0)

    async def commit(self):
        self.commits += 1


def install_overrides(session):
    async def identity():
        return {"sub": "verified-user", "issuer": "https://identity.example/"}

    async def database():
        yield session

    app.dependency_overrides[get_current_identity] = identity
    app.dependency_overrides[get_db_session] = database


def clear_overrides():
    app.dependency_overrides.clear()


def test_host_can_create_one_time_invitation_and_only_hash_is_persisted():
    user_id = uuid4()
    conversation_id = uuid4()
    invitation_id = uuid4()
    expires_at = datetime.now(timezone.utc)
    session = FakeSession([
        FakeResult(scalar=user_id),
        FakeResult(scalar='scheduled'),
        FakeResult(row={"expires_at": expires_at}),
    ])
    install_overrides(session)
    try:
        response = TestClient(app).post(
            f"/api/v1/conversations/{conversation_id}/invitations",
            json={"expires_in_hours": 48},
        )
        assert response.status_code == 201
        body = response.json()
        assert body["invitation_id"]
        raw_token = body["token"]
        assert len(raw_token) >= 32
        insert_sql, params = session.calls[2]
        assert "token_hash" in insert_sql
        assert params["token_hash"] == sha256(raw_token.encode()).hexdigest()
        assert raw_token not in str(params)
        assert session.commits == 1
    finally:
        clear_overrides()


def test_non_host_cannot_create_invitation():
    session = FakeSession([
        FakeResult(scalar=uuid4()),
        FakeResult(scalar=None),
    ])
    install_overrides(session)
    try:
        response = TestClient(app).post(
            f"/api/v1/conversations/{uuid4()}/invitations",
            json={},
        )
        assert response.status_code == 404
        assert len(session.calls) == 2
        assert session.commits == 0
    finally:
        clear_overrides()


def test_invitation_acceptance_uses_digest_and_adds_authenticated_user():
    user_id = uuid4()
    conversation_id = uuid4()
    token = "a" * 48
    now = datetime.now(timezone.utc)
    session = FakeSession([
        FakeResult(scalar=user_id),
        FakeResult(row={"conversation_id": conversation_id}),
        FakeResult(),
        FakeResult(row={
            "id": conversation_id,
            "title": "Team call",
            "kind": "meeting",
            "status": "scheduled",
            "starts_at": None,
            "created_at": now,
        }),
    ])
    install_overrides(session)
    try:
        response = TestClient(app).post(
            "/api/v1/conversations/invitations/accept",
            json={"token": token},
        )
        assert response.status_code == 200
        assert response.json()["conversation"]["id"] == str(conversation_id)
        assert session.calls[1][1]["token_hash"] == sha256(token.encode()).hexdigest()
        assert "c.status IN ('scheduled', 'waiting', 'active')" in session.calls[1][0]
        assert session.calls[2][1]["user_id"] == user_id
        assert session.commits == 1
    finally:
        clear_overrides()


def test_expired_or_reused_invitation_is_rejected():
    session = FakeSession([
        FakeResult(scalar=uuid4()),
        FakeResult(row=None),
    ])
    install_overrides(session)
    try:
        response = TestClient(app).post(
            "/api/v1/conversations/invitations/accept",
            json={"token": "b" * 48},
        )
        assert response.status_code == 404
        assert response.json()["detail"]["code"] == "invitation_unavailable"
        assert len(session.calls) == 2
        assert session.commits == 0
    finally:
        clear_overrides()


def test_invitation_expiry_is_bounded():
    from pydantic import ValidationError
    from app.schemas import ConversationInvitationCreate

    try:
        ConversationInvitationCreate(expires_in_hours=999)
        assert False, "expiry beyond seven days must be rejected"
    except ValidationError:
        pass


def test_ended_conversation_cannot_create_new_invitations():
    session = FakeSession([
        FakeResult(scalar=uuid4()),
        FakeResult(scalar="ended"),
    ])
    install_overrides(session)
    try:
        response = TestClient(app).post(
            f"/api/v1/conversations/{uuid4()}/invitations",
            json={},
        )
        assert response.status_code == 404
        assert len(session.calls) == 2
        assert session.commits == 0
    finally:
        clear_overrides()


def test_host_can_revoke_unused_invitation():
    user_id = uuid4()
    invitation_id = uuid4()
    session = FakeSession([
        FakeResult(scalar=user_id),
        FakeResult(scalar=invitation_id),
    ])
    install_overrides(session)
    try:
        response = TestClient(app).delete(
            f"/api/v1/conversations/invitations/{invitation_id}"
        )
        assert response.status_code == 204
        query, params = session.calls[1]
        assert "p.role = 'host'" in query
        assert params["user_id"] == user_id
        assert session.commits == 1
    finally:
        clear_overrides()


def test_non_host_cannot_revoke_invitation():
    session = FakeSession([
        FakeResult(scalar=uuid4()),
        FakeResult(scalar=None),
    ])
    install_overrides(session)
    try:
        response = TestClient(app).delete(
            f"/api/v1/conversations/invitations/{uuid4()}"
        )
        assert response.status_code == 404
        assert session.commits == 0
    finally:
        clear_overrides()
