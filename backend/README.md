# TALORA API foundation

## Local development

Requires Python 3.11 or newer (CI currently uses Python 3.12).

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
cp .env.example .env
PYTHONPATH=. uvicorn app.main:app --reload --port 8000
```

Open `http://localhost:8000/health/live` for liveness and `http://localhost:8000/docs` for development API documentation.

## Tests

```bash
PYTHONPATH=. pytest -q
```

## PostgreSQL

Set `DATABASE_URL` in local untracked `.env` or a deployment secret manager. Use the `postgresql+asyncpg://` driver scheme. Apply migrations `0001` through `0004` in order only after selecting a managed database, backup and rollback process.

## OIDC authentication

Configure `OIDC_ISSUER`, `OIDC_AUDIENCE` and `OIDC_JWKS_URL` using the trusted identity provider's official metadata. The verifier accepts RS256 access tokens and checks signature, issuer, audience and required claims.

## LiveKit media

The backend uses the LiveKit Server API SDK to mint room-scoped participant tokens. Configure `LIVEKIT_URL`, `LIVEKIT_API_KEY` and `LIVEKIT_API_SECRET` in a server-side secret manager. Production requires a `wss://` URL. Never place these credentials in a browser or Android build.

The token endpoint is `POST /api/v1/conversations/{id}/media-token`. It requires a provisioned user profile and conversation membership, and issues a ten-minute token for that conversation only. The endpoint does not itself implement a calling UI or connect media tracks; the web and Android clients still need to integrate the LiveKit client SDK.

## Explicit limitations

The API does not yet implement client sign-in UI, email delivery, live translation, transcription, recording, AI summaries, or production deployment. Do not claim end-to-end calls work until the web and Android clients connect to a configured LiveKit deployment and pass real-device/network tests.
