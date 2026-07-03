from fastapi import APIRouter, Depends

from app.api.dependencies.security import require_roles
from app.config.constants import ROLE_ADMIN, ROLE_SECURITY_ANALYST, ROLE_VIEWER
from app.schemas.auth import CurrentUser

router = APIRouter()


@router.get("/me", tags=["system"])
async def current_principal(
    user: CurrentUser = Depends(require_roles(ROLE_ADMIN, ROLE_SECURITY_ANALYST, ROLE_VIEWER)),
) -> dict[str, str]:
    return {"user_id": user.user_id, "email": user.email, "role": user.role}
