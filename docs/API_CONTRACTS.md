# TALORA API Contracts

Status: authenticated accounts, membership-scoped conversations, secure invitations and protected LiveKit join-token issuance.

## Account and conversation endpoints

- `GET /api/v1/account/me` provisions or returns the verified user's own profile.
- `PATCH /api/v1/account/me` updates only the caller's display name and primary language.
- `POST /api/v1/conversations` creates a conversation and makes the creator its host.
- `GET /api/v1/conversations` lists only conversations where the caller is a participant.
- `GET /api/v1/conversations/{id}` returns a conversation only to its participants.
- Host-only invitation creation, acceptance and revocation are available under `/api/v1/conversations`.

## Media token endpoint

`POST /api/v1/conversations/{id}/media-token` checks authenticated membership and conversation state before issuing a short-lived LiveKit access token. The room name and participant identity are opaque internal UUID-based identifiers; user email and display name are not sent to LiveKit. The token grants room join, publish, subscribe and data permissions for that one room and expires after ten minutes. Production requires a secure `wss://` server URL.

LiveKit API credentials are read only from server-side environment configuration. If the provider is not configured, the endpoint returns 503. It never creates a token from client-supplied identity, room, role or permissions.

This endpoint only supplies credentials. A web or Android LiveKit client must still connect, publish media tracks, handle permissions/device failures, reconnect and leave the room. No completed end-to-end call UI is claimed yet.

## Invitation security

Invitation tokens are generated with a cryptographically secure random source. Only a SHA-256 digest is stored; the raw token is returned once to the creator. Tokens expire after a caller-selected interval from 1 to 168 hours, are single-use, and can be revoked by the host. The accepting user's identity is taken from the verified OIDC token, never from the request body. The invitation acceptance and participant insertion run in one database transaction.

## Database migrations

Apply migrations in numeric order:
1. `0001_initial.sql`
2. `0002_user_profile_language_check.sql`
3. `0003_conversation_languages.sql`
4. `0004_conversation_invitations.sql`

## Not implemented

There is no sign-in UI, account recovery, email delivery, browser/Android call interface, live translation, recording, transcript streaming, or AI meeting summary pipeline yet.
