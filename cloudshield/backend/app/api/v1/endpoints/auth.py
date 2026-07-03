from fastapi import APIRouter, Depends, HTTPException, Request, status

from app.api.dependencies.security import get_current_user, require_roles
from app.config.constants import ROLE_ADMIN, ROLE_SECURITY_ANALYST
from app.repositories.auth_events_repository import AuthEventsRepository
from app.repositories.auth_tokens_repository import AuthTokensRepository
from app.repositories.users_repository import UsersRepository
from app.schemas.auth import (
    AuthTokenResponse,
    EmailVerificationRequest,
    LoginRequest,
    LogoutRequest,
    MeResponse,
    MessageResponse,
    PasswordResetConfirmRequest,
    PasswordResetRequest,
    RefreshRequest,
    RegisterRequest,
)
from app.services.auth_service import AuthService

router = APIRouter(prefix="/auth")


def get_auth_service() -> AuthService:
    return AuthService(
        users_repository=UsersRepository(),
        auth_tokens_repository=AuthTokensRepository(),
        auth_events_repository=AuthEventsRepository(),
    )


def get_request_context(request: Request) -> dict[str, str | None]:
    forwarded_for = request.headers.get("X-Forwarded-For")
    ip_address = forwarded_for.split(",", maxsplit=1)[0].strip() if forwarded_for else None
    if ip_address is None and request.client:
        ip_address = request.client.host
    return {
        "ip_address": ip_address,
        "user_agent": request.headers.get("User-Agent"),
    }


@router.post("/register", response_model=MessageResponse, status_code=status.HTTP_201_CREATED)
async def register(
    payload: RegisterRequest,
    request: Request,
    service: AuthService = Depends(get_auth_service),
) -> MessageResponse:
    try:
        await service.register(payload.email, payload.name, payload.password, context=get_request_context(request))
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    return MessageResponse(message="Registered successfully. Verify email to continue.")


@router.post("/login", response_model=AuthTokenResponse)
async def login(
    payload: LoginRequest,
    request: Request,
    service: AuthService = Depends(get_auth_service),
) -> AuthTokenResponse:
    try:
        return await service.login(payload.email, payload.password, context=get_request_context(request))
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(exc)) from exc


@router.post("/refresh", response_model=AuthTokenResponse)
async def refresh(
    payload: RefreshRequest,
    request: Request,
    service: AuthService = Depends(get_auth_service),
) -> AuthTokenResponse:
    try:
        return await service.refresh(payload.refresh_token, context=get_request_context(request))
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(exc)) from exc


@router.post("/logout", response_model=MessageResponse)
async def logout(
    payload: LogoutRequest,
    request: Request,
    service: AuthService = Depends(get_auth_service),
) -> MessageResponse:
    try:
        await service.logout(payload.refresh_token, context=get_request_context(request))
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    return MessageResponse(message="Logged out")


@router.post("/password-reset/request", response_model=MessageResponse)
async def request_password_reset(
    payload: PasswordResetRequest,
    request: Request,
    service: AuthService = Depends(get_auth_service),
) -> MessageResponse:
    await service.request_password_reset(payload.email, context=get_request_context(request))
    return MessageResponse(message="Password reset link sent")


@router.post("/password-reset/confirm", response_model=MessageResponse)
async def confirm_password_reset(
    payload: PasswordResetConfirmRequest,
    request: Request,
    service: AuthService = Depends(get_auth_service),
) -> MessageResponse:
    try:
        await service.confirm_password_reset(payload.token, payload.new_password, context=get_request_context(request))
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    return MessageResponse(message="Password updated")


@router.post("/email-verification", response_model=MessageResponse)
async def verify_email(
    payload: EmailVerificationRequest,
    request: Request,
    service: AuthService = Depends(get_auth_service),
) -> MessageResponse:
    try:
        await service.verify_email(payload.token, context=get_request_context(request))
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    return MessageResponse(message="Email verified")


@router.get("/me", response_model=MeResponse)
async def me(user=Depends(get_current_user)) -> MeResponse:
    return MeResponse(user_id=user.user_id, email=user.email, role=user.role)


@router.get("/admin-only")
async def admin_only(_: object = Depends(require_roles(ROLE_ADMIN))) -> dict[str, str]:
    return {"message": "admin access granted"}


@router.get("/security-analyst-only")
async def security_analyst_only(
    _: object = Depends(require_roles(ROLE_ADMIN, ROLE_SECURITY_ANALYST)),
) -> dict[str, str]:
    return {"message": "security analyst access granted"}
