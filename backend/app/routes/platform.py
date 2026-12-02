from fastapi import APIRouter

router = APIRouter(tags=["platform"])


@router.get("/status")
async def platform_status() -> dict:
    return {
        "product": "TALORA",
        "stage": "foundation",
        "services": {
            "website": "prototype",
            "authentication": "not-connected",
            "voice_video": "not-connected",
            "live_translation": "not-connected",
            "recording": "not-connected",
            "transcription": "not-connected",
            "meeting_intelligence": "not-connected",
        },
        "notice": "No calls are placed and no microphone, camera or recording data is accessed by this API foundation.",
    }
