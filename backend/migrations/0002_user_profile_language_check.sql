-- Enforce the same compact BCP-47 language-tag shape used by API contracts.
-- Apply after 0001_initial.sql. Existing invalid non-null values must be corrected first.
ALTER TABLE app_users
    ADD CONSTRAINT app_users_primary_language_format
    CHECK (
        primary_language IS NULL
        OR primary_language ~ '^[a-z]{2,3}(-[A-Z]{2})?$'
    );
