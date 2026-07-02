from fastapi import APIRouter, HTTPException, status

from app.application.dto.auth_dto import LoginRequest, LoginResponse
from app.core.security import create_access_token

router = APIRouter()

# Replace with enterprise identity provider integration (OIDC/SAML/SSO) in production.
DEMO_USERS = {
    "admin": {"password": "admin123", "role": "admin"},
    "analyst": {"password": "analyst123", "role": "analyst"},
    "viewer": {"password": "viewer123", "role": "viewer"},
}


@router.post("/login", response_model=LoginResponse)
async def login(payload: LoginRequest) -> LoginResponse:
    user = DEMO_USERS.get(payload.username)
    if user is None or user["password"] != payload.password:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password",
        )

    token = create_access_token(subject=payload.username, role=user["role"])
    return LoginResponse(access_token=token, role=user["role"])
