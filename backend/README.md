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

## Docker

From the repository root:

```bash
docker build -t talora-api ./backend
docker run --rm -p 8000:8000 talora-api
```

## OIDC authentication foundation

The protected endpoint `GET /api/v1/account/me` requires a signed bearer access token. Configure `OIDC_ISSUER`, `OIDC_AUDIENCE` and `OIDC_JWKS_URL` in your untracked local `.env` file or deployment secret manager. Values must match the identity provider's official OIDC configuration. The verifier accepts RS256 only and checks signature, issuer, audience, expiry, issued-at and subject claims.

Without provider configuration, the endpoint returns 503. Missing or invalid tokens return 401. No identity provider, sign-in screen or client credentials are included in this repository yet. Do not configure a production provider until a separate TALORA identity project and its API audience are created.

## PostgreSQL connectivity

The backend supports an optional asynchronous PostgreSQL connection through SQLAlchemy and asyncpg.

1. Set `DATABASE_URL` in the local untracked `.env` file or deployment secret manager.
2. Use the `postgresql+asyncpg://` driver scheme.
3. Apply the reviewed SQL migration in `migrations/0001_initial.sql` using your selected migration/deployment process.
4. Check `/health/ready` to see whether the database is configured and reachable.

When no database URL is configured, readiness reports `not-configured`. When a configured database is unreachable, readiness returns HTTP 503.

## Explicit limitations

Authentication verifies an external identity but does not yet provision an internal user or authorize access to organizations/conversations. The service does not yet expose conversation CRUD, issue media tokens, access devices, record calls or run speech AI. Do not expose room/media-token endpoints until resource-level authorization is implemented and tested. Never send database or provider credentials to browser or Android clients.
