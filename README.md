# TALORA — Every voice. Understood.

A futuristic communication-platform website concept for a standalone AI voice, video, live interpretation and meeting-intelligence product.

## Current status

This repository currently contains the **marketing website and interactive frontend concept**. The workspace preview uses sample data. It does not yet place calls, capture microphones, record meetings, translate live speech, authenticate users or store signups.

## Website files

- `index.html` — landing page and interactive workspace preview
- `styles.css` — responsive visual system
- `app.js` — navigation and demo interactions
- `favicon.svg` — TALORA brand mark

## Run locally

No build step is required. Open `index.html` in a browser, or run a local static server:

```bash
python -m http.server 8000
```

Then visit `http://localhost:8000`.

## Planned platform architecture

- Web application: Next.js / TypeScript
- Android: Kotlin / Jetpack Compose
- Real-time audio/video: LiveKit / WebRTC
- AI speech pipeline: streaming ASR, translation, speech synthesis and speaker attribution
- Backend: FastAPI
- Data: PostgreSQL, Redis and object storage
- Meeting intelligence: timestamp-grounded transcripts, summaries, decisions and action items

## Open-source integration policy

Use upstream projects as dependencies or reviewed integration references. Do not blindly copy entire repositories. Preserve license notices, comply with each project's license, pin versions and review security before production use.

Initial references:
- https://github.com/livekit/livekit
- https://github.com/QuentinFuxa/WhisperLiveKit
- https://github.com/talberthoule/backchannel

## Privacy and safety

Recording must be explicit and consent-led. Do not store API keys in frontend files. The future backend must enforce authorization, retention and deletion controls.

## Brand

TALORA is a working product name. Trademark, domain and app-store availability have not been verified.


## Backend foundation

A FastAPI service skeleton lives in `backend/`. It currently provides health and platform-status endpoints only.

See [backend setup](backend/README.md), [architecture](docs/ARCHITECTURE.md), [security baseline](docs/SECURITY.md) and [implementation roadmap](docs/ROADMAP.md).

The API does not yet provide authentication, calls, recording, live transcription or translation.

## Product and design specifications

- [Product blueprint](docs/PRODUCT_BLUEPRINT.md) — user journeys, product pillars, architecture, data model and delivery gates.
- [Design system](docs/DESIGN_SYSTEM.md) — visual tokens, interaction rules, responsive layouts, accessibility and screen specifications.
