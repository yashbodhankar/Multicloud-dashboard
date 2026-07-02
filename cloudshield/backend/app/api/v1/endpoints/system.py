from fastapi import APIRouter, Depends

from app.api.dependencies.security import require_roles
from app.schemas.auth import CurrentUser

router = APIRouter()


@router.get("/me", tags=["system"])
async def current_principal(
    user: CurrentUser = Depends(require_roles("admin", "analyst", "viewer")),
) -> dict[str, str]:
    return {"subject": user.subject, "role": user.role}
