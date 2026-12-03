"""Secure, shareable conversation invitations.

The raw high-entropy token is shown only when created. The database stores
only its SHA-256 digest. Invitations are host-created, expiring and single-use.
"""
from hashlib import sha256
import secrets
from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db_session
from app.routes.conversations import get_current_user_id
from app.schemas import (
    ConversationInvitationAccept,
    ConversationInvitationAccepted,
    ConversationInvitationCreate,
    ConversationInvitationCreated,
    ConversationSummary,
)

router = APIRouter(prefix="/conversations", tags=["invitations"])


@router.post("/{conversation_id}/invitations", response_model=ConversationInvitationCreated, status_code=201)
async def create_invitation(
    conversation_id: UUID,
    payload: ConversationInvitationCreate,
    user_id=Depends(get_current_user_id),
    session: AsyncSession = Depends(get_db_session),
) -> ConversationInvitationCreated:
    host = await session.execute(
        text(
            """
            SELECT c.status
            FROM conversations AS c
            INNER JOIN conversation_participants AS p
                ON p.conversation_id = c.id
            WHERE c.id = :conversation_id
              AND p.user_id = :user_id
              AND p.role = 'host'
            """
        ),
        {"conversation_id": conversation_id, "user_id": user_id},
    )
    conversation_status = host.scalar_one_or_none()
    if conversation_status not in {"scheduled", "waiting", "active"}:
        raise HTTPException(status_code=404, detail="Conversation not found or no longer accepting participants")

    token = secrets.token_urlsafe(32)
    token_hash = sha256(token.encode("utf-8")).hexdigest()
    invitation_id = uuid4()
    result = await session.execute(
        text(
            """
            INSERT INTO conversation_invitations
                (id, conversation_id, created_by, token_hash, expires_at)
            VALUES
                (:id, :conversation_id, :created_by, :token_hash,
                 now() + (:expires_in_hours * interval '1 hour'))
            RETURNING expires_at
            """
        ),
        {
            "id": invitation_id,
            "conversation_id": conversation_id,
            "created_by": user_id,
            "token_hash": token_hash,
            "expires_in_hours": payload.expires_in_hours,
        },
    )
    row = result.mappings().one()
    await session.commit()
    return ConversationInvitationCreated(
        invitation_id=invitation_id,
        token=token,
        expires_at=row["expires_at"],
    )


@router.post("/invitations/accept", response_model=ConversationInvitationAccepted)
async def accept_invitation(
    payload: ConversationInvitationAccept,
    user_id=Depends(get_current_user_id),
    session: AsyncSession = Depends(get_db_session),
) -> ConversationInvitationAccepted:
    token_hash = sha256(payload.token.encode("utf-8")).hexdigest()
    accepted = await session.execute(
        text(
            """
            UPDATE conversation_invitations AS i
            SET accepted_at = now(), accepted_by = :user_id
            FROM conversations AS c
            WHERE i.conversation_id = c.id
              AND c.status IN ('scheduled', 'waiting', 'active')
              AND i.token_hash = :token_hash
              AND i.accepted_at IS NULL
              AND i.revoked_at IS NULL
              AND i.expires_at > now()
            RETURNING conversation_id
            """
        ),
        {"token_hash": token_hash, "user_id": user_id},
    )
    invitation = accepted.mappings().one_or_none()
    if invitation is None:
        raise HTTPException(
            status_code=404,
            detail={"code": "invitation_unavailable", "message": "Invitation is invalid, expired, revoked, or already used"},
        )

    conversation_id = invitation["conversation_id"]
    await session.execute(
        text(
            """
            INSERT INTO conversation_participants (conversation_id, user_id, role)
            VALUES (:conversation_id, :user_id, 'participant')
            ON CONFLICT (conversation_id, user_id) DO NOTHING
            """
        ),
        {"conversation_id": conversation_id, "user_id": user_id},
    )
    result = await session.execute(
        text(
            """
            SELECT c.id, c.title, c.kind, c.status, c.starts_at, c.created_at
            FROM conversations AS c
            INNER JOIN conversation_participants AS p
                ON p.conversation_id = c.id
            WHERE c.id = :conversation_id AND p.user_id = :user_id
            """
        ),
        {"conversation_id": conversation_id, "user_id": user_id},
    )
    row = result.mappings().one()
    await session.commit()
    return ConversationInvitationAccepted(conversation=ConversationSummary(**row))


@router.delete("/invitations/{invitation_id}", status_code=204)
async def revoke_invitation(
    invitation_id: UUID,
    user_id=Depends(get_current_user_id),
    session: AsyncSession = Depends(get_db_session),
) -> None:
    result = await session.execute(
        text(
            """
            UPDATE conversation_invitations AS i
            SET revoked_at = now()
            FROM conversation_participants AS p
            WHERE i.id = :invitation_id
              AND p.conversation_id = i.conversation_id
              AND p.user_id = :user_id
              AND p.role = 'host'
              AND i.accepted_at IS NULL
              AND i.revoked_at IS NULL
            RETURNING i.id
            """
        ),
        {"invitation_id": invitation_id, "user_id": user_id},
    )
    if result.scalar_one_or_none() is None:
        raise HTTPException(status_code=404, detail="Invitation not found")
    await session.commit()
