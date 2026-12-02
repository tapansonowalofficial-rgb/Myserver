from datetime import datetime, timezone
from uuid import uuid4

import pytest
from pydantic import ValidationError

from app.schemas import UserProfile, UserProfileUpdate


def test_profile_response_contains_only_public_profile_fields() -> None:
    profile = UserProfile(
        id=uuid4(),
        display_name="TALORA User",
        primary_language="en",
        created_at=datetime.now(timezone.utc),
    )
    assert set(profile.model_dump()) == {
        "id", "display_name", "primary_language", "created_at"
    }


def test_profile_update_rejects_unknown_fields() -> None:
    with pytest.raises(ValidationError):
        UserProfileUpdate.model_validate({"role": "owner"})


def test_profile_update_validates_language_code() -> None:
    with pytest.raises(ValidationError):
        UserProfileUpdate.model_validate({"primary_language": "not-a-language-code"})
