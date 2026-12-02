from fastapi import APIRouter

router = APIRouter(tags=["health"])


@router.get("/health/live")
async def liveness() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/health/ready")
async def readiness() -> dict[str, str]:
    # Readiness will include database, cache and media-service checks
    # when those production dependencies are connected.
    return {"status": "foundation-ready", "dependencies": "not-configured"}
