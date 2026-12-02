from fastapi import APIRouter, Depends

from app.auth import get_current_identity

router = APIRouter(prefix="/account", tags=["account"])


@router.get("/me")
async def current_account(identity: dict = Depends(get_current_identity)) -> dict[str, str]:
    """Return the verified identity subject; never accept an ID from the client."""
    return {"subject": identity["sub"], "identity_provider": identity["issuer"]}
