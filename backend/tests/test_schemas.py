from datetime import datetime, timezone
from uuid import uuid4

import pytest
from pydantic import ValidationError

from app.schemas import (
    ConsentEventCreate,
    ConsentDecision,
    ConsentPurpose,
    ConversationCreate,
    ConversationKind,
    LanguagePair,
    TranscriptSegment,
    TranscriptState,
)


def test_conversation_create_accepts_supported_payload() -> None:
    payload = ConversationCreate(
        title="Product review",
        kind=ConversationKind.meeting,
        source_language="en",
        target_languages=["kn", "hi"],
    )
    assert payload.title == "Product review"
    assert payload.target_languages == ["kn", "hi"]


def test_conversation_create_rejects_unknown_fields() -> None:
    with pytest.raises(ValidationError):
        ConversationCreate(title="Call", kind="voice", is_admin=True)


def test_language_pair_requires_language_codes() -> None:
    assert LanguagePair(source="en", target="kn").target == "kn"
    with pytest.raises(ValidationError):
        LanguagePair(source="English", target="kn")


def test_transcript_segment_preserves_state_and_revision() -> None:
    segment = TranscriptSegment(
        id=uuid4(),
        language="en",
        text="Hello there",
        state=TranscriptState.confirmed,
        started_at_ms=100,
        ended_at_ms=900,
    )
    assert segment.revision == 1
    assert segment.state == TranscriptState.confirmed


def test_consent_event_requires_explicit_decision_and_policy() -> None:
    event = ConsentEventCreate(
        conversation_id=uuid4(),
        purpose=ConsentPurpose.recording,
        decision=ConsentDecision.granted,
        policy_version="recording-v1",
    )
    assert event.decision == ConsentDecision.granted
    with pytest.raises(ValidationError):
        ConsentEventCreate(
            conversation_id=uuid4(),
            purpose="recording",
            decision="yes",
            policy_version="recording-v1",
        )

def test_transcript_segment_rejects_negative_duration() -> None:
    with pytest.raises(ValidationError):
        TranscriptSegment(
            id=uuid4(),
            language="en",
            text="Invalid timing",
            state=TranscriptState.confirmed,
            started_at_ms=900,
            ended_at_ms=100,
        )
