# TALORA API Contracts

Status: initial typed contracts; not yet exposed as authenticated endpoints.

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

## Security boundary

Pydantic validation checks payload shape only. It is not authentication or authorization.

Before any endpoint returns or mutates conversation data, the backend must:
1. Verify the identity-provider token.
2. Resolve the authenticated user to an internal user record.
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

The initial PostgreSQL schema is in `backend/migrations/0001_initial.sql`. It deliberately excludes transcript and recording payload tables until retention, encryption, deletion and consent workflows are ready.

## Not implemented by these contracts

These files do not provide authentication, room tokens, calls, media transport, translation, recording, database persistence or live transcript delivery. Those require separate implementation, authorization and integration tests.
