"""LiveKit join-token endpoint.

Provider secrets stay server-side. Tokens are minted only after verifying that
the caller is a participant in a joinable conversation.
"""
from datetime import timedelta
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from livekit import api
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import get_settings
from app.database import get_db_session
from app.routes.conversations import get_current_user_id
from app.schemas import LiveKitJoinToken

router = APIRouter(prefix="/conversations", tags=["media"])

TOKEN_TTL_SECONDS = 600


@router.post("/{conversation_id}/media-token", response_model=LiveKitJoinToken)
async def create_media_join_token(
    conversation_id: UUID,
    user_id: UUID = Depends(get_current_user_id),
    session: AsyncSession = Depends(get_db_session),
) -> LiveKitJoinToken:
    membership = await session.execute(
        text(
            """
            SELECT c.status
            FROM conversations AS c
            INNER JOIN conversation_participants AS p
                ON p.conversation_id = c.id
            WHERE c.id = :conversation_id
              AND p.user_id = :user_id
            """
        ),
        {"conversation_id": conversation_id, "user_id": user_id},
    )
    conversation_status = membership.scalar_one_or_none()
    if conversation_status is None:
        raise HTTPException(status_code=404, detail="Conversation not found")
    if conversation_status in {"ended", "cancelled"}:
        raise HTTPException(
            status_code=409,
            detail={"code": "conversation_not_joinable", "message": "This conversation is no longer joinable"},
        )

    settings = get_settings()
    if not all((settings.livekit_url, settings.livekit_api_key, settings.livekit_api_secret)):
        raise HTTPException(
            status_code=503,
            detail={"code": "media_provider_not_configured", "message": "Real-time media service is not configured"},
        )
    if not settings.livekit_url.startswith(("wss://", "ws://")):
        raise HTTPException(
            status_code=503,
            detail={"code": "media_provider_configuration_invalid", "message": "LiveKit URL must use a WebSocket scheme"},
        )
    if settings.environment == "production" and not settings.livekit_url.startswith("wss://"):
        raise HTTPException(
            status_code=503,
            detail={"code": "media_provider_configuration_invalid", "message": "Production media connections require secure WebSockets"},
        )

    # Opaque internal UUID avoids leaking email addresses or display names into
    # LiveKit logs and traces. The room identifier is similarly non-PII.
    room_name = f"talora-{conversation_id}"
    try:
        participant_token = (
            api.AccessToken(settings.livekit_api_key, settings.livekit_api_secret)
            .with_identity(str(user_id))
            .with_grants(
                api.VideoGrants(
                    room_join=True,
                    room=room_name,
                    can_publish=True,
                    can_subscribe=True,
                    can_publish_data=True,
                )
            )
            .with_ttl(timedelta(seconds=TOKEN_TTL_SECONDS))
            .to_jwt()
        )
    except Exception:
        raise HTTPException(
            status_code=503,
            detail={"code": "media_token_unavailable", "message": "Unable to issue a media access token"},
        ) from None

    return LiveKitJoinToken(
        server_url=settings.livekit_url,
        participant_token=participant_token,
        room_name=room_name,
        expires_in_seconds=TOKEN_TTL_SECONDS,
    )
