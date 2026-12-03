# TALORA API Contracts

Status: authenticated account and membership-scoped conversation foundation, with expiring single-use invitation links.

## Account

- `GET /api/v1/account/me` provisions or returns the verified user's own profile.
- `PATCH /api/v1/account/me` updates only the caller's display name and primary language.

## Conversations

- `POST /api/v1/conversations` creates a conversation and makes the creator its host.
- `GET /api/v1/conversations` lists only conversations where the caller is a participant.
- `GET /api/v1/conversations/{id}` returns a conversation only to its participants.
- `POST /api/v1/conversations/{id}/invitations` lets a host create a shareable invitation.
- `POST /api/v1/conversations/invitations/accept` lets an authenticated account accept an invitation.
- `DELETE /api/v1/conversations/invitations/{id}` lets a host revoke an unused invitation.

## Invitation security

Invitation tokens are generated with a cryptographically secure random source. Only a SHA-256 digest is stored; the raw token is returned once to the creator. Tokens expire after a caller-selected interval from 1 to 168 hours, are single-use, and can be revoked by the host. The accepting user's identity is taken from the verified OIDC token, never from the request body. The invitation acceptance and participant insertion run in one database transaction.

The API does not send email or SMS invitations yet. The host must share the one-time token through a trusted client workflow. Avoid putting tokens in analytics, logs, screenshots or public channels.

## Authentication and authorization

The API verifies OIDC access tokens against a configured trusted issuer, audience and JWKS endpoint. It pins RS256, validates signature and standard claims, and fails closed when configuration is missing. The backend resolves the verified subject to an internal user record.

Conversation reads are membership-scoped. Invitation creation and revocation are host-only. A client-provided user ID, role, organization ID or conversation ID is never proof of access.

## Transcript and consent contracts

- Transcript segments distinguish interim, confirmed and corrected states.
- Original text and translations must remain separate.
- Corrections should create revisions rather than silently overwrite prior text.
- Consent events are scoped to participant, conversation, purpose and policy version.
- Recording remains off by default.

## Database migrations

Apply migrations in numeric order:
1. `0001_initial.sql`
2. `0002_user_profile_language_check.sql`
3. `0003_conversation_languages.sql`
4. `0004_conversation_invitations.sql`

Do not apply migrations to production until the PostgreSQL provider, backups and rollback process are selected and tested.

## Not implemented

There is no sign-in UI, account recovery, email delivery, LiveKit room-token issuance, voice/video transport, live translation, recording, transcript streaming, or AI meeting summary pipeline yet.
