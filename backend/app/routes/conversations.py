from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth import get_current_identity
from app.database import get_db_session
from app.schemas import ConversationCreate, ConversationSummary, ParticipantRole

router = APIRouter(prefix="/conversations", tags=["conversations"])


async def get_current_user_id(
    identity: dict = Depends(get_current_identity),
    session: AsyncSession = Depends(get_db_session),
) -> UUID:
    result = await session.execute(
        text("SELECT id FROM app_users WHERE auth_subject = :auth_subject"),
        {"auth_subject": identity["sub"]},
    )
    user_id = result.scalar_one_or_none()
    if user_id is None:
        raise HTTPException(
            status_code=403,
            detail={
                "code": "account_profile_required",
                "message": "Fetch your account profile before using conversations",
            },
        )
    return user_id


@router.post("", response_model=ConversationSummary, status_code=201)
async def create_conversation(
    payload: ConversationCreate,
    user_id: UUID = Depends(get_current_user_id),
    session: AsyncSession = Depends(get_db_session),
) -> ConversationSummary:
    conversation_id = uuid4()
    result = await session.execute(
        text(
            """
            INSERT INTO conversations
                (id, created_by, title, kind, starts_at, source_language)
            VALUES
                (:id, :created_by, :title, :kind, :starts_at, :source_language)
            RETURNING id, title, kind, status, starts_at, created_at
            """
        ),
        {
            "id": conversation_id,
            "created_by": user_id,
            "title": payload.title,
            "kind": payload.kind.value,
            "starts_at": payload.starts_at,
            "source_language": payload.source_language,
        },
    )
    row = result.mappings().one()

    await session.execute(
        text(
            """
            INSERT INTO conversation_participants (conversation_id, user_id, role)
            VALUES (:conversation_id, :user_id, :role)
            """
        ),
        {
            "conversation_id": conversation_id,
            "user_id": user_id,
            "role": ParticipantRole.host.value,
        },
    )

    if payload.target_languages:
        await session.execute(
            text(
                """
                INSERT INTO conversation_target_languages (conversation_id, language_code)
                VALUES (:conversation_id, :language_code)
                """
            ),
            [
                {"conversation_id": conversation_id, "language_code": language}
                for language in payload.target_languages
            ],
        )

    await session.commit()
    return ConversationSummary(**row)


@router.get("", response_model=list[ConversationSummary])
async def list_conversations(
    user_id: UUID = Depends(get_current_user_id),
    session: AsyncSession = Depends(get_db_session),
    limit: int = Query(default=30, ge=1, le=100),
) -> list[ConversationSummary]:
    result = await session.execute(
        text(
            """
            SELECT c.id, c.title, c.kind, c.status, c.starts_at, c.created_at
            FROM conversations AS c
            INNER JOIN conversation_participants AS p
                ON p.conversation_id = c.id
            WHERE p.user_id = :user_id
            ORDER BY c.created_at DESC
            LIMIT :limit
            """
        ),
        {"user_id": user_id, "limit": limit},
    )
    return [ConversationSummary(**row) for row in result.mappings().all()]


@router.get("/{conversation_id}", response_model=ConversationSummary)
async def get_conversation(
    conversation_id: UUID,
    user_id: UUID = Depends(get_current_user_id),
    session: AsyncSession = Depends(get_db_session),
) -> ConversationSummary:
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
    row = result.mappings().one_or_none()
    if row is None:
        raise HTTPException(status_code=404, detail="Conversation not found")
    return ConversationSummary(**row)
