from datetime import datetime, timedelta, timezone
from typing import Any

from app.auth.jwt import TokenError, decode_access_token
from app.config.constants import ALLOWED_ROLES, ROLE_VIEWER
from app.config.settings import settings
from app.repositories.auth_events_repository import AuthEventsRepository
from app.repositories.auth_tokens_repository import AuthTokensRepository
from app.repositories.users_repository import UsersRepository
from app.schemas.auth import AuthTokenResponse
from app.services.password_service import PasswordService
from app.services.token_service import TokenService
from app.utils.mongo import parse_object_id


class AuthService:
    def __init__(
        self,
        users_repository: UsersRepository,
        auth_tokens_repository: AuthTokensRepository,
        auth_events_repository: AuthEventsRepository,
        password_service: PasswordService | None = None,
        token_service: TokenService | None = None,
    ) -> None:
        self.users_repository = users_repository
        self.auth_tokens_repository = auth_tokens_repository
        self.auth_events_repository = auth_events_repository
        self.password_service = password_service or PasswordService()
        self.token_service = token_service or TokenService()

    async def register(
        self,
        email: str,
        name: str,
        password: str,
        role: str = ROLE_VIEWER,
        context: dict[str, Any] | None = None,
    ) -> dict:
        role = self._normalize_role(role)
        existing = await self.users_repository.get_by_email(email)
        if existing is not None:
            raise ValueError("Email already registered")

        password_hash = self.password_service.hash_password(password)
        verification_token = self.password_service.generate_token()
        verification_hash = self.token_service.hash_token(verification_token)
        verification_expires_at = datetime.now(timezone.utc) + timedelta(
            hours=settings.email_verification_token_expire_hours
        )

        user = await self.users_repository.create(
            {
                "email": email.lower(),
                "name": name,
                "role": role,
                "status": "active",
                "password_hash": password_hash,
                "email_verified": False,
                "email_verification_token_hash": verification_hash,
                "email_verification_token_expires_at": verification_expires_at,
                "password_reset_token_hash": None,
                "password_reset_token_expires_at": None,
                "project_ids": [],
            }
        )
        await self._record_auth_event(
            "register",
            user["email"],
            user_id=user["id"],
            context=context,
            metadata={"role": role},
        )
        return {"user": user, "verification_token": verification_token}

    async def login(
        self,
        email: str,
        password: str,
        context: dict[str, Any] | None = None,
    ) -> AuthTokenResponse:
        user = await self.users_repository.get_by_email(email)
        if user is None:
            await self._record_auth_event("login_failed", email, context=context)
            raise ValueError("Invalid credentials")
        if user.get("status") != "active":
            await self._record_auth_event("login_blocked", user["email"], user_id=user["id"], context=context)
            raise ValueError("User is disabled")
        if not self.password_service.verify_password(password, user["password_hash"]):
            await self._record_auth_event("login_failed", user["email"], user_id=user["id"], context=context)
            raise ValueError("Invalid credentials")
        if not user.get("email_verified", False):
            await self._record_auth_event("login_unverified", user["email"], user_id=user["id"], context=context)
            raise ValueError("Email not verified")

        role = self._normalize_role(user["role"])
        access_token, access_expires_at, access_jti = self.token_service.create_access_token(
            user["id"],
            user["email"],
            role,
        )
        refresh_token, refresh_expires_at, refresh_jti = self.token_service.create_refresh_token(
            user["id"],
            user["email"],
            role,
        )
        await self.auth_tokens_repository.create(
            {
                "user_id": parse_object_id(user["id"]),
                "token_type": "refresh",
                "token_hash": self.token_service.hash_token(refresh_token),
                "expires_at": refresh_expires_at,
                "revoked": False,
                "rotated_from_token_id": None,
                "jti": refresh_jti,
            }
        )
        await self._record_auth_event(
            "login",
            user["email"],
            user_id=user["id"],
            context=context,
            metadata={"access_jti": access_jti, "refresh_jti": refresh_jti},
        )
        return AuthTokenResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            expires_at=access_expires_at,
            role=role,
        )

    async def refresh(
        self,
        refresh_token: str,
        context: dict[str, Any] | None = None,
    ) -> AuthTokenResponse:
        token_hash = self.token_service.hash_token(refresh_token)
        token_record = await self.auth_tokens_repository.get_by_hash(token_hash)
        try:
            payload = decode_access_token(refresh_token)
        except TokenError as exc:
            raise ValueError("Invalid refresh token") from exc

        if payload.token_type != "refresh":
            raise ValueError("Invalid refresh token")

        if token_record is None:
            await self._record_auth_event(
                "refresh_failed",
                payload.email,
                user_id=payload.sub,
                context=context,
                metadata={"reason": "unknown_token"},
            )
            raise ValueError("Invalid refresh token")

        if token_record.get("revoked"):
            await self.auth_tokens_repository.revoke_by_user(str(token_record["user_id"]))
            await self._record_auth_event(
                "refresh_reuse_detected",
                payload.email,
                user_id=payload.sub,
                context=context,
                metadata={"token_id": token_record["id"]},
            )
            raise ValueError("Invalid refresh token")

        if self._is_expired(token_record.get("expires_at")):
            await self.auth_tokens_repository.revoke_token(token_hash)
            raise ValueError("Refresh token expired")

        user = await self.users_repository.get_by_id(str(token_record["user_id"]))
        if user is None or user.get("status") != "active":
            raise ValueError("User unavailable")

        role = self._normalize_role(user["role"])
        await self.auth_tokens_repository.revoke_token(token_hash)

        access_token, access_expires_at, access_jti = self.token_service.create_access_token(
            user["id"], user["email"], role
        )
        next_refresh_token, refresh_expires_at, refresh_jti = self.token_service.create_refresh_token(
            user["id"], user["email"], role
        )
        await self.auth_tokens_repository.create(
            {
                "user_id": parse_object_id(user["id"]),
                "token_type": "refresh",
                "token_hash": self.token_service.hash_token(next_refresh_token),
                "expires_at": refresh_expires_at,
                "revoked": False,
                "rotated_from_token_id": parse_object_id(token_record["id"]),
                "jti": refresh_jti,
            }
        )
        await self._record_auth_event(
            "refresh",
            user["email"],
            user_id=user["id"],
            context=context,
            metadata={
                "access_jti": access_jti,
                "refresh_jti": refresh_jti,
                "rotated_from_token_id": token_record["id"],
            },
        )
        return AuthTokenResponse(
            access_token=access_token,
            refresh_token=next_refresh_token,
            expires_at=access_expires_at,
            role=role,
        )

    async def logout(
        self,
        refresh_token: str,
        email: str | None = None,
        context: dict[str, Any] | None = None,
    ) -> None:
        token_hash = self.token_service.hash_token(refresh_token)
        token_record = await self.auth_tokens_repository.revoke_token(token_hash)
        await self._record_auth_event(
            "logout",
            (email or "unknown").lower(),
            context=context,
            metadata={"token_revoked": token_record is not None},
        )

    async def request_password_reset(
        self,
        email: str,
        context: dict[str, Any] | None = None,
    ) -> str:
        user = await self.users_repository.get_by_email(email)
        if user is None:
            await self._record_auth_event("password_reset_requested", email, context=context)
            return ""

        reset_token = self.password_service.generate_token()
        reset_hash = self.token_service.hash_token(reset_token)
        expires_at = datetime.now(timezone.utc) + timedelta(hours=settings.password_reset_token_expire_hours)
        await self.users_repository.update_by_id(
            user["id"],
            {
                "password_reset_token_hash": reset_hash,
                "password_reset_token_expires_at": expires_at,
            },
        )
        await self._record_auth_event(
            "password_reset_requested",
            user["email"],
            user_id=user["id"],
            context=context,
        )
        return reset_token

    async def confirm_password_reset(
        self,
        token: str,
        new_password: str,
        context: dict[str, Any] | None = None,
    ) -> None:
        token_hash = self.token_service.hash_token(token)
        user = await self.users_repository.get_by_password_reset_token_hash(token_hash)
        if user is None:
            raise ValueError("Invalid reset token")

        if self._is_expired(user.get("password_reset_token_expires_at")):
            raise ValueError("Reset token expired")

        new_password_hash = self.password_service.hash_password(new_password)
        await self.users_repository.update_by_id(
            user["id"],
            {
                "password_hash": new_password_hash,
                "password_reset_token_hash": None,
                "password_reset_token_expires_at": None,
            },
        )
        await self.auth_tokens_repository.revoke_by_user(user["id"])
        await self._record_auth_event(
            "password_reset_confirmed",
            user["email"],
            user_id=user["id"],
            context=context,
        )

    async def verify_email(
        self,
        token: str,
        context: dict[str, Any] | None = None,
    ) -> None:
        token_hash = self.token_service.hash_token(token)
        user = await self.users_repository.get_by_verification_token_hash(token_hash)
        if user is None:
            raise ValueError("Invalid verification token")

        if self._is_expired(user.get("email_verification_token_expires_at")):
            raise ValueError("Verification token expired")

        await self.users_repository.update_by_id(
            user["id"],
            {
                "email_verified": True,
                "email_verification_token_hash": None,
                "email_verification_token_expires_at": None,
            },
        )
        await self._record_auth_event(
            "email_verified",
            user["email"],
            user_id=user["id"],
            context=context,
        )

    async def _record_auth_event(
        self,
        event_type: str,
        email: str,
        user_id: str | None = None,
        context: dict[str, Any] | None = None,
        metadata: dict[str, Any] | None = None,
    ) -> None:
        payload: dict[str, Any] = {
            "event_type": event_type,
            "email": email.lower(),
            "metadata": metadata or {},
        }
        if user_id:
            payload["user_id"] = parse_object_id(user_id)
        if context:
            payload["ip_address"] = context.get("ip_address")
            payload["user_agent"] = context.get("user_agent")
        await self.auth_events_repository.create(payload)

    @staticmethod
    def _normalize_role(role: str) -> str:
        normalized = role.lower()
        if normalized == "analyst":
            normalized = "security_analyst"
        if normalized not in ALLOWED_ROLES:
            raise ValueError("Invalid role")
        return normalized

    @staticmethod
    def _is_expired(expires_at: datetime | None) -> bool:
        if expires_at is None:
            return False
        if expires_at.tzinfo is None:
            expires_at = expires_at.replace(tzinfo=timezone.utc)
        return expires_at <= datetime.now(timezone.utc)
