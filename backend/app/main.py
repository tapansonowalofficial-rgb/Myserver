from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.routes import account, conversations, health, invitations, media, platform

settings = get_settings()

app = FastAPI(
    title=settings.app_name,
    description="Backend foundation for TALORA's real-time multilingual communication platform.",
    version="0.1.0",
    docs_url="/docs" if settings.environment != "production" else None,
    redoc_url=None,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["Authorization", "Content-Type", "X-Request-ID"],
)

app.include_router(health.router)
app.include_router(platform.router, prefix=settings.api_prefix)
app.include_router(account.router, prefix=settings.api_prefix)
app.include_router(conversations.router, prefix=settings.api_prefix)
app.include_router(invitations.router, prefix=settings.api_prefix)
app.include_router(media.router, prefix=settings.api_prefix)


@app.get("/", tags=["service"])
async def root() -> dict[str, str]:
    return {"service": settings.app_name, "status": "online", "stage": "foundation"}
