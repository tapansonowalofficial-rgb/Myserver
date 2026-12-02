from fastapi import APIRouter, HTTPException

from app.database import check_database

router = APIRouter(tags=["health"])


@router.get("/health/live")
async def liveness() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/health/ready")
async def readiness() -> dict[str, object]:
    try:
        database_status = await check_database()
    except Exception:
        raise HTTPException(
            status_code=503,
            detail={
                "status": "not-ready",
                "dependencies": {"database": "unavailable"},
            },
        ) from None

    return {
        "status": "foundation-ready",
        "dependencies": {"database": database_status},
    }
