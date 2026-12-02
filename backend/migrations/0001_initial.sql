-- TALORA PostgreSQL foundation schema.
-- Apply only after selecting a managed PostgreSQL provider and reviewing backups.
-- Authentication credentials remain with the chosen identity provider.
-- Application authorization must be enforced server-side on every query.

CREATE TABLE app_users (
    id UUID PRIMARY KEY,
    auth_subject VARCHAR(255) NOT NULL UNIQUE,
    display_name VARCHAR(120),
    primary_language VARCHAR(8),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE organizations (
    id UUID PRIMARY KEY,
    name VARCHAR(160) NOT NULL,
    created_by UUID NOT NULL REFERENCES app_users(id),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE organization_memberships (
    organization_id UUID NOT NULL REFERENCES organizations(id) ON DELETE CASCADE,
    user_id UUID NOT NULL REFERENCES app_users(id) ON DELETE CASCADE,
    role VARCHAR(24) NOT NULL CHECK (role IN ('owner', 'admin', 'member')),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (organization_id, user_id)
);

CREATE TABLE conversations (
    id UUID PRIMARY KEY,
    organization_id UUID REFERENCES organizations(id) ON DELETE CASCADE,
    created_by UUID NOT NULL REFERENCES app_users(id),
    title VARCHAR(120) NOT NULL,
    kind VARCHAR(16) NOT NULL CHECK (kind IN ('voice', 'video', 'meeting')),
    status VARCHAR(16) NOT NULL DEFAULT 'scheduled'
        CHECK (status IN ('scheduled', 'waiting', 'active', 'ended', 'cancelled')),
    starts_at TIMESTAMPTZ,
    ended_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    CHECK (ended_at IS NULL OR starts_at IS NULL OR ended_at >= starts_at)
);

CREATE TABLE conversation_participants (
    conversation_id UUID NOT NULL REFERENCES conversations(id) ON DELETE CASCADE,
    user_id UUID NOT NULL REFERENCES app_users(id) ON DELETE CASCADE,
    role VARCHAR(16) NOT NULL DEFAULT 'participant'
        CHECK (role IN ('host', 'moderator', 'participant')),
    joined_at TIMESTAMPTZ,
    left_at TIMESTAMPTZ,
    PRIMARY KEY (conversation_id, user_id),
    CHECK (left_at IS NULL OR joined_at IS NULL OR left_at >= joined_at)
);

CREATE TABLE consent_events (
    id UUID PRIMARY KEY,
    conversation_id UUID NOT NULL REFERENCES conversations(id) ON DELETE CASCADE,
    user_id UUID NOT NULL REFERENCES app_users(id) ON DELETE CASCADE,
    purpose VARCHAR(24) NOT NULL
        CHECK (purpose IN ('recording', 'transcription', 'ai_processing')),
    decision VARCHAR(16) NOT NULL CHECK (decision IN ('granted', 'denied', 'revoked')),
    policy_version VARCHAR(120) NOT NULL,
    recorded_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX conversations_created_by_created_at_idx
    ON conversations (created_by, created_at DESC);
CREATE INDEX conversation_participants_user_idx
    ON conversation_participants (user_id, conversation_id);
CREATE INDEX consent_events_conversation_user_idx
    ON consent_events (conversation_id, user_id, recorded_at DESC);

-- Transcript, recording and AI-derived data tables are intentionally deferred
-- until retention, encryption, consent and deletion workflows are implemented.
-- Do not store media objects or transcript text in this initial schema.
