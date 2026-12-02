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

Open `http://localhost:8000/health/live` for liveness and `http://localhost:8000/docs` for the development API documentation.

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

This service is a foundation only. It does not authenticate users, create rooms, issue media tokens, access devices, record calls or run speech AI. Do not expose room or media-token endpoints until authentication and authorization are implemented.
