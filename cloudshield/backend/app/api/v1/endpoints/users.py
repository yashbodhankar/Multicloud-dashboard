from fastapi import APIRouter, Depends, HTTPException, status

from app.api.dependencies.security import require_roles
from app.config.constants import ROLE_ADMIN
from app.repositories.users_repository import UsersRepository
from app.schemas.users import UserCreate, UserPublic
from app.services.password_service import PasswordService

router = APIRouter(prefix="/users", tags=["users"])


def get_users_repository() -> UsersRepository:
    return UsersRepository()


@router.get("", response_model=list[UserPublic])
async def list_users(
    _: object = Depends(require_roles(ROLE_ADMIN)),
    users_repository: UsersRepository = Depends(get_users_repository),
) -> list[dict]:
    return await users_repository.list(limit=100)


@router.post("", response_model=UserPublic, status_code=status.HTTP_201_CREATED)
async def create_user(
    payload: UserCreate,
    _: object = Depends(require_roles(ROLE_ADMIN)),
    users_repository: UsersRepository = Depends(get_users_repository),
) -> dict:
    existing = await users_repository.get_by_email(payload.email)
    if existing is not None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered",
        )

    password_hash = PasswordService().hash_password(payload.password)
    return await users_repository.create(
        {
            "email": payload.email.lower(),
            "name": payload.name,
            "role": payload.role,
            "status": payload.status,
            "password_hash": password_hash,
            "email_verified": True,
            "email_verification_token_hash": None,
            "email_verification_token_expires_at": None,
            "password_reset_token_hash": None,
            "password_reset_token_expires_at": None,
            "project_ids": [],
        }
    )
