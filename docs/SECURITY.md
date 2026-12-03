# TALORA security and privacy baseline

## Repository handling

This repository is currently public. Never commit API keys, passwords, signing keys, private certificates, real customer information, call recordings or transcripts. Use deployment secret managers and rotate any credential exposed accidentally.

## Authentication and authorization

The API verifies OIDC access tokens using a configured issuer, audience and JWKS endpoint. It validates RS256 signatures and required claims. Conversation reads and media-token issuance require participant membership; invitation creation and revocation are host-only. Client-supplied user IDs, roles or room names are never authorization proof.

## LiveKit media credentials

- LiveKit API key and secret remain server-side only.
- The backend issues tokens only after checking membership and joinable conversation status.
- Each token is scoped to one opaque room and one opaque participant identity.
- Tokens expire after ten minutes.
- Production media URLs must use secure WebSockets.
- The endpoint does not grant room administration or recording privileges.
- Provider credentials must never be included in web or Android bundles.

A valid token is not proof that the media client, network path, camera/microphone permissions or LiveKit deployment are operational. End-to-end media testing is still required.

## Invitations

Invitation tokens are high-entropy, single-use, expire within at most seven days, and are stored only as SHA-256 digests. Acceptance is bound to the authenticated account and adds membership transactionally. Hosts can revoke unused invitations. Add rate limits and abuse monitoring before public launch.

## Release blockers

- Complete sign-in UI, account recovery, session revocation and account deletion.
- Add rate limits and abuse controls to authentication and invitation endpoints.
- Restrict CORS to exact production origins.
- Enforce TLS for all network traffic.
- Encrypt stored media and sensitive metadata; document key management.
- Make recording opt-in and consent-led, with visible in-call indicators.
- Define retention periods and user-initiated export/deletion.
- Add audit events and security monitoring.
- Validate file uploads and scan attachments before processing.
- Do not log raw audio, transcripts, invitation tokens, access tokens or secrets by default.
- Add dependency scanning, secret scanning and a vulnerability response process.

This document is an engineering baseline, not a legal compliance certification. Obtain qualified legal and security review before production recording or launch.
