from fastapi import Depends

from app.api.dependencies.security import get_current_user
from app.schemas.auth import CurrentUser


async def get_authenticated_user(user: CurrentUser = Depends(get_current_user)) -> CurrentUser:
    return user
