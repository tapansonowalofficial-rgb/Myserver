from uuid import uuid4

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth import get_current_identity
from app.database import get_db_session
from app.schemas import UserProfile, UserProfileUpdate

router = APIRouter(prefix="/account", tags=["account"])


@router.get("/me", response_model=UserProfile)
async def current_account(
    identity: dict = Depends(get_current_identity),
    session: AsyncSession = Depends(get_db_session),
) -> UserProfile:
    """Provision the verified OIDC subject once, then return its TALORA profile."""
    result = await session.execute(
        text(
            """
            INSERT INTO app_users (id, auth_subject)
            VALUES (:id, :auth_subject)
            ON CONFLICT (auth_subject)
            DO UPDATE SET updated_at = now()
            RETURNING id, display_name, primary_language, created_at
            """
        ),
        {"id": uuid4(), "auth_subject": identity["sub"]},
    )
    row = result.mappings().one()
    await session.commit()
    return UserProfile(**row)


@router.patch("/me", response_model=UserProfile)
async def update_current_account(
    changes: UserProfileUpdate,
    identity: dict = Depends(get_current_identity),
    session: AsyncSession = Depends(get_db_session),
) -> UserProfile:
    """Update only the authenticated user's own editable profile fields."""
    values = changes.model_dump(exclude_unset=True)
    if not values:
        raise HTTPException(status_code=422, detail="Provide at least one profile field")

    result = await session.execute(
        text(
            """
            UPDATE app_users
            SET display_name = CASE WHEN :display_name_set THEN :display_name ELSE display_name END,
                primary_language = CASE WHEN :primary_language_set THEN :primary_language ELSE primary_language END,
                updated_at = now()
            WHERE auth_subject = :auth_subject
            RETURNING id, display_name, primary_language, created_at
            """
        ),
        {
            "auth_subject": identity["sub"],
            "display_name": values.get("display_name"),
            "display_name_set": "display_name" in values,
            "primary_language": values.get("primary_language"),
            "primary_language_set": "primary_language" in values,
        },
    )
    row = result.mappings().one_or_none()
    if row is None:
        raise HTTPException(status_code=404, detail="Account profile not found; fetch it first")
    await session.commit()
    return UserProfile(**row)
