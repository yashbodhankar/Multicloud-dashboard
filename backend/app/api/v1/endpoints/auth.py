from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, HTTPException, Request, status

from app.api.v1.endpoints.user_helpers import (
    mask_secret,
    normalize_clouds,
    normalize_subscription_plan,
)
from app.application.dto.auth_dto import LoginRequest, LoginResponse, RegisterRequest
from app.core.security import (
    create_access_token,
    encrypt_secret,
    hash_password,
    validate_password_strength,
    verify_password,
)
from app.infrastructure.db.mongo import get_database

router = APIRouter()

FAILED_LOGIN_WINDOW = timedelta(minutes=5)
MAX_FAILED_LOGINS = 6
_failed_logins: dict[str, list[datetime]] = {}


def _rate_limit_key(request: Request, username: str) -> str:
    client_host = request.client.host if request.client else "unknown"
    return f"{client_host}:{username}"


def _prune_attempts(key: str) -> list[datetime]:
    now = datetime.now(timezone.utc)
    attempts = [
        attempt for attempt in _failed_logins.get(key, []) if now - attempt < FAILED_LOGIN_WINDOW
    ]
    _failed_logins[key] = attempts
    return attempts


def _ensure_not_throttled(key: str) -> None:
    if len(_prune_attempts(key)) >= MAX_FAILED_LOGINS:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Too many failed login attempts. Try again later.",
        )


def _record_failed_login(key: str) -> None:
    attempts = _prune_attempts(key)
    attempts.append(datetime.now(timezone.utc))
    _failed_logins[key] = attempts


def _clear_failed_logins(key: str) -> None:
    _failed_logins.pop(key, None)


@router.post("/login", response_model=LoginResponse)
async def login(payload: LoginRequest, request: Request) -> LoginResponse:
    username = payload.username.strip().lower()
    throttle_key = _rate_limit_key(request, username)
    _ensure_not_throttled(throttle_key)

    user_doc = await get_database()["users"].find_one({"username": username})
    if user_doc is not None and user_doc.get("password_hash"):
        if not verify_password(payload.password, user_doc["password_hash"]):
            _record_failed_login(throttle_key)
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid username or password",
            )
        token = create_access_token(subject=username, role=user_doc.get("role", "viewer"))
        await get_database()["users"].update_one(
            {"username": username},
            {"$set": {"last_login_at": datetime.now(timezone.utc)}},
        )
        _clear_failed_logins(throttle_key)
        return LoginResponse(access_token=token, role=user_doc.get("role", "viewer"))

    _record_failed_login(throttle_key)
    raise HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid username or password",
    )


@router.post("/register", response_model=LoginResponse, status_code=status.HTTP_201_CREATED)
async def register(payload: RegisterRequest) -> LoginResponse:
    try:
        validate_password_strength(payload.password)
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc

    users = get_database()["users"]
    username = payload.username.strip().lower()
    email = payload.email.strip().lower()
    existing = await users.find_one({"$or": [{"username": username}, {"email": email}]})
    if existing is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Username or email is already registered",
        )

    role = "admin" if await users.count_documents({}) == 0 else "analyst"
    now = datetime.now(timezone.utc)
    user_doc = {
        "username": username,
        "email": email,
        "full_name": payload.full_name.strip(),
        "role": role,
        "password_hash": hash_password(payload.password),
        "preferences": {
            "preferred_clouds": normalize_clouds(payload.preferred_clouds),
            "cloud_api_key_masked": mask_secret(payload.cloud_api_key),
            "cloud_api_key_encrypted": encrypt_secret(payload.cloud_api_key),
        },
        "subscription": {
            "plan": normalize_subscription_plan(payload.subscription_plan),
            "status": "active",
            "seats": 1,
            "billing_cycle": "monthly",
        },
        "created_at": now,
        "updated_at": now,
    }
    await users.insert_one(user_doc)
    token = create_access_token(subject=username, role=role)
    return LoginResponse(access_token=token, role=role)
