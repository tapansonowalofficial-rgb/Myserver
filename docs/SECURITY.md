# TALORA security and privacy baseline

## Repository handling

This repository is currently public. Never commit API keys, passwords, signing keys, private certificates, real customer information, call recordings or transcripts. Use deployment secret managers and rotate any credential exposed accidentally.

## Authentication

The API verifies OIDC access tokens using a configured issuer, audience and JWKS endpoint. It validates RS256 signatures and required claims, and does not trust client-supplied identity fields. Verified subjects are provisioned as internal user profiles. This is not a complete account lifecycle: sign-in UI, recovery, revocation and deletion still need implementation.

## Conversation authorization

- Conversation lists and detail reads are restricted to the authenticated participant.
- Only the host can create or revoke invitation links.
- Invitation acceptance uses the authenticated account identity.
- Invitation tokens are high-entropy, single-use, expire within at most seven days, and are stored only as SHA-256 digests.
- Invitation acceptance and participant insertion are performed in one database transaction.
- Do not expose media-room tokens until membership and role checks are complete for every media operation.

## Release blockers

- Complete sign-in UI, account recovery, session revocation and account deletion with a trusted identity provider.
- Add rate limits and abuse controls to authentication and invitation endpoints.
- Use short-lived, room-scoped media tokens. Never expose provider secrets to browser or Android clients.
- Restrict CORS to exact production origins.
- Enforce TLS for all network traffic.
- Encrypt stored media and sensitive metadata; document key management.
- Make recording opt-in and consent-led, with visible in-call indicators.
- Define retention periods and user-initiated export/deletion.
- Add audit events and security monitoring.
- Validate file uploads and scan attachments before processing.
- Do not log raw audio, transcripts, invitation tokens, access tokens or secrets by default.
- Add dependency scanning, secret scanning and a vulnerability response process.

## Data minimization

Collect only the data needed for a stated feature. Keep identity data, consent records, transcript metadata and media objects logically separated. Apply least-privilege access to every service.

## Important

This document is an engineering baseline, not a legal compliance certification. Obtain qualified legal and security review before production recording or launch.
