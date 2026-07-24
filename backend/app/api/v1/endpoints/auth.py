from datetime import datetime, timezone

from fastapi import APIRouter, HTTPException, status

from app.api.v1.endpoints.user_helpers import (
    mask_secret,
    normalize_clouds,
    normalize_subscription_plan,
)
from app.application.dto.auth_dto import LoginRequest, LoginResponse, RegisterRequest
from app.core.security import create_access_token, hash_password, verify_password
from app.infrastructure.db.mongo import get_database

router = APIRouter()

# Replace with enterprise identity provider integration (OIDC/SAML/SSO) in production.
DEMO_USERS = {
    "admin": {"password": "admin123", "role": "admin"},
    "analyst": {"password": "analyst123", "role": "analyst"},
    "viewer": {"password": "viewer123", "role": "viewer"},
}


@router.post("/login", response_model=LoginResponse)
async def login(payload: LoginRequest) -> LoginResponse:
    username = payload.username.strip().lower()
    user_doc = await get_database()["users"].find_one({"username": username})
    if user_doc is not None and user_doc.get("password_hash"):
        if not verify_password(payload.password, user_doc["password_hash"]):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid username or password",
            )
        token = create_access_token(subject=username, role=user_doc.get("role", "viewer"))
        return LoginResponse(access_token=token, role=user_doc.get("role", "viewer"))

    user = DEMO_USERS.get(username)
    if user is None or user["password"] != payload.password:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password",
        )

    token = create_access_token(subject=username, role=user["role"])
    return LoginResponse(access_token=token, role=user["role"])


@router.post("/register", response_model=LoginResponse, status_code=status.HTTP_201_CREATED)
async def register(payload: RegisterRequest) -> LoginResponse:
    users = get_database()["users"]
    username = payload.username.strip().lower()
    existing = await users.find_one({"username": username})
    if existing is not None or username in DEMO_USERS:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Username is already registered",
        )

    role = "admin"
    user_doc = {
        "username": username,
        "email": payload.email.strip().lower(),
        "full_name": payload.full_name.strip(),
        "role": role,
        "password_hash": hash_password(payload.password),
        "preferences": {
            "preferred_clouds": normalize_clouds(payload.preferred_clouds),
            "cloud_api_key_masked": mask_secret(payload.cloud_api_key),
        },
        "subscription": {
            "plan": normalize_subscription_plan(payload.subscription_plan),
            "status": "active",
            "seats": 1,
            "billing_cycle": "monthly",
        },
        "created_at": datetime.now(timezone.utc),
        "updated_at": datetime.now(timezone.utc),
    }
    await users.insert_one(user_doc)
    token = create_access_token(subject=username, role=role)
    return LoginResponse(access_token=token, role=role)
