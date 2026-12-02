# TALORA security and privacy baseline

## Repository handling

This repository is currently public. Never commit API keys, passwords, signing keys, private certificates, real customer information, call recordings or transcripts. Use deployment secret managers and rotate any credential exposed accidentally.

## Release blockers

- Implement real authentication and server-side authorization before creating rooms or issuing media tokens.
- Use short-lived, room-scoped media tokens. Never expose provider secrets to browser or Android clients.
- Restrict CORS to the exact production origins.
- Enforce TLS for all network traffic.
- Encrypt stored media and sensitive metadata; document key management.
- Make recording opt-in and consent-led, with visible in-call indicators.
- Define retention periods and user-initiated export/deletion.
- Add rate limits, abuse controls, audit events and security monitoring.
- Validate file uploads and scan attachments before processing.
- Do not log raw audio, transcripts, tokens or secrets by default.
- Add dependency scanning, secret scanning and a vulnerability response process.

## Data minimization

Collect only the data needed for a stated feature. Keep identity data, consent records, transcript metadata and media objects logically separated. Apply least-privilege access to every service.

## Important

This document is an engineering baseline, not a legal compliance certification. Obtain qualified legal and security review before production recording or launch.
