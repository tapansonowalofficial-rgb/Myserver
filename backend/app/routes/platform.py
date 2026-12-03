from fastapi import APIRouter

from app.config import get_settings

router = APIRouter(tags=["platform"])


@router.get("/status")
async def platform_status() -> dict:
    settings = get_settings()
    oidc_configured = all(
        (settings.oidc_issuer, settings.oidc_audience, settings.oidc_jwks_url)
    )
    database_configured = bool(settings.database_url)
    livekit_configured = all(
        (settings.livekit_url, settings.livekit_api_key, settings.livekit_api_secret)
    )

    return {
        "product": "TALORA",
        "stage": "backend-foundation",
        "services": {
            "website": "static-prototype",
            "authentication": "oidc-configured" if oidc_configured else "not-configured",
            "database": "configured" if database_configured else "not-configured",
            "media_token_issuance": "ready" if livekit_configured else "not-configured",
            "voice_video_clients": "not-implemented",
            "live_translation": "not-connected",
            "recording": "not-connected",
            "transcription": "not-connected",
            "meeting_intelligence": "not-connected",
        },
        "notice": (
            "The backend can issue a short-lived, membership-scoped LiveKit token when configured. "
            "Web and Android media clients are not yet implemented; this API does not capture "
            "microphone, camera or recording data."
        ),
    }
