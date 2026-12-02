-- Add language preferences to conversations before enabling conversation APIs.
ALTER TABLE conversations
    ADD COLUMN source_language VARCHAR(8);

ALTER TABLE conversations
    ADD CONSTRAINT conversations_source_language_format
    CHECK (
        source_language IS NULL
        OR source_language ~ '^[a-z]{2,3}(-[A-Z]{2})?$'
    );

CREATE TABLE conversation_target_languages (
    conversation_id UUID NOT NULL REFERENCES conversations(id) ON DELETE CASCADE,
    language_code VARCHAR(8) NOT NULL
        CHECK (language_code ~ '^[a-z]{2,3}(-[A-Z]{2})?$'),
    created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
    PRIMARY KEY (conversation_id, language_code)
);
