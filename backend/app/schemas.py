"""Validated API contracts for TALORA's first application workflows.

These models describe payload shapes only. They do not authenticate callers,
authorize access to rooms, or persist data.
"""
from datetime import datetime
from enum import Enum
from typing import Annotated
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, StringConstraints, field_validator, model_validator


ShortText = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=120)]
LanguageCode = Annotated[str, StringConstraints(pattern=r"^[a-z]{2,3}(-[A-Z]{2})?$", max_length=8)]


class ContractModel(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class ConversationKind(str, Enum):
    voice = "voice"
    video = "video"
    meeting = "meeting"


class ConversationStatus(str, Enum):
    scheduled = "scheduled"
    waiting = "waiting"
    active = "active"
    ended = "ended"
    cancelled = "cancelled"


class ParticipantRole(str, Enum):
    host = "host"
    moderator = "moderator"
    participant = "participant"


class ConversationCreate(ContractModel):
    title: ShortText
    kind: ConversationKind
    starts_at: datetime | None = None
    source_language: LanguageCode | None = None
    target_languages: list[LanguageCode] = Field(default_factory=list, max_length=20)

    @field_validator("starts_at")
    @classmethod
    def validate_starts_at_timezone(cls, value: datetime | None) -> datetime | None:
        if value is not None and value.utcoffset() is None:
            raise ValueError("starts_at must include a timezone")
        return value

    @field_validator("target_languages")
    @classmethod
    def validate_unique_target_languages(cls, value: list[str]) -> list[str]:
        if len(value) != len(set(value)):
            raise ValueError("target_languages must not contain duplicates")
        return value


class ConversationSummary(ContractModel):
    id: UUID
    title: ShortText
    kind: ConversationKind
    status: ConversationStatus
    starts_at: datetime | None = None
    created_at: datetime


class ConversationInvite(ContractModel):
    email: Annotated[str, StringConstraints(strip_whitespace=True, min_length=3, max_length=254)]
    role: ParticipantRole = ParticipantRole.participant


class LanguagePair(ContractModel):
    source: LanguageCode
    target: LanguageCode


class TranscriptState(str, Enum):
    interim = "interim"
    confirmed = "confirmed"
    corrected = "corrected"


class TranscriptSegment(ContractModel):
    id: UUID
    speaker_id: UUID | None = None
    language: LanguageCode
    text: Annotated[str, StringConstraints(max_length=8000)]
    state: TranscriptState
    started_at_ms: int = Field(ge=0)
    ended_at_ms: int = Field(ge=0)
    revision: int = Field(default=1, ge=1)

    @model_validator(mode="after")
    def validate_timing(self) -> "TranscriptSegment":
        if self.ended_at_ms < self.started_at_ms:
            raise ValueError("ended_at_ms must be greater than or equal to started_at_ms")
        return self


class ConsentPurpose(str, Enum):
    recording = "recording"
    transcription = "transcription"
    ai_processing = "ai_processing"


class ConsentDecision(str, Enum):
    granted = "granted"
    denied = "denied"
    revoked = "revoked"


class ConsentEventCreate(ContractModel):
    conversation_id: UUID
    purpose: ConsentPurpose
    decision: ConsentDecision
    policy_version: ShortText


class ServiceCapability(str, Enum):
    available = "available"
    beta = "beta"
    coming_soon = "coming-soon"
    unavailable = "unavailable"


class ServiceCapabilityItem(ContractModel):
    capability: ShortText
    status: ServiceCapability
    detail: str = Field(max_length=500)


class ApiError(ContractModel):
    code: ShortText
    message: Annotated[str, StringConstraints(min_length=1, max_length=500)]
    request_id: str | None = Field(default=None, max_length=100)


class UserProfile(ContractModel):
    id: UUID
    display_name: ShortText | None = None
    primary_language: LanguageCode | None = None
    created_at: datetime


class UserProfileUpdate(ContractModel):
    display_name: ShortText | None = Field(default=None, max_length=120)
    primary_language: LanguageCode | None = None


class ConversationInvitationCreate(ContractModel):
    expires_in_hours: int = Field(default=24, ge=1, le=168)


class ConversationInvitationCreated(ContractModel):
    invitation_id: UUID
    token: Annotated[str, StringConstraints(min_length=32, max_length=128)]
    expires_at: datetime


class ConversationInvitationAccept(ContractModel):
    token: Annotated[str, StringConstraints(min_length=32, max_length=128)]


class ConversationInvitationAccepted(ContractModel):
    conversation: ConversationSummary


class LiveKitJoinToken(ContractModel):
    server_url: Annotated[str, StringConstraints(min_length=8, max_length=500)]
    participant_token: Annotated[str, StringConstraints(min_length=32, max_length=10000)]
    room_name: Annotated[str, StringConstraints(min_length=1, max_length=120)]
    expires_in_seconds: int = Field(ge=60, le=900)
