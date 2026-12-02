# TALORA API Contracts

Status: typed request contracts and a protected identity endpoint; conversation workflows remain unimplemented.

## Purpose

Keep the web client, Android client and backend aligned before integrating identity, database and media providers.

## Initial contract groups

- Conversation creation and summary.
- Conversation invitations and participant roles.
- Language pairs.
- Transcript segments with interim, confirmed and corrected states.
- Explicit consent events for recording, transcription and AI processing.
- Service capability states and normalized API errors.

The Python definitions live in `backend/app/schemas.py`.

## Authentication foundation

`GET /api/v1/account/me` is protected by an OIDC bearer-token verifier. Configure `OIDC_ISSUER`, `OIDC_AUDIENCE` and `OIDC_JWKS_URL` from the trusted identity provider's official discovery metadata. The verifier pins accepted tokens to RS256, validates signature, issuer, audience and required time/identity claims, and fails closed when configuration is absent. A JWKS connectivity failure returns 503; an invalid or missing token returns 401.

The account endpoints now provision an internal `app_users` row on first authenticated profile read and allow the user to update only their own display name and primary language. This requires the reviewed PostgreSQL migrations to be applied. It does not implement sign-in UI, account recovery, organization membership or conversation authorization. Do not use an ID token or token from an unrelated application unless the configured provider explicitly issues it for the TALORA API audience.

## Security boundary

Pydantic validation checks payload shape only. Authentication is not authorization.

Before any endpoint returns or mutates conversation data, the backend must:
1. Verify the identity-provider access token.
2. Resolve the authenticated subject to an internal user record.
3. Check conversation membership and role for the requested action.
4. Apply organization and resource-level access rules.
5. Log security-relevant events without logging secrets or transcript content.

A client-provided user ID, role, organization ID or conversation ID is never proof of access.

## Consent model

Consent is an auditable event scoped to a participant, conversation, purpose and policy version. Recording must remain off by default. A recording workflow must verify the required participant consent state before starting and stop or pause according to the applicable policy if consent is withdrawn.

## Transcript integrity

- Preserve original transcript text.
- Store corrections as new revisions rather than silently overwriting prior content.
- Keep source language and translated language distinct.
- Attach timestamps and speaker attribution when available.
- Mark interim text as provisional.
- Do not treat translation output as a replacement for the original utterance.

## Database foundation

The initial PostgreSQL schema is in `backend/migrations/0001_initial.sql`; `0002_user_profile_language_check.sql` adds a database constraint matching the API's language-tag validation; `0003_conversation_languages.sql` adds source and target language storage. Apply migrations in numeric order after reviewing backups. Transcript and recording payload tables remain excluded until retention, encryption, deletion and consent workflows are ready.

## Not implemented

Authenticated conversation APIs now support create, list and detail reads. The creator is inserted as the host participant; list and detail queries are scoped through the participant membership table, and non-members receive 404. Conversation target languages are persisted separately. Invitations, organization sharing, role changes, room-token issuance, calls, media transport, translation, recording and live transcript delivery are not implemented.
