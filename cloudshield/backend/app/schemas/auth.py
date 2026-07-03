from datetime import datetime
from typing import Literal

from pydantic import BaseModel, EmailStr, Field, field_validator

from app.config.constants import ROLE_ADMIN, ROLE_SECURITY_ANALYST, ROLE_VIEWER

Role = Literal["admin", "security_analyst", "viewer"]


class TokenPayload(BaseModel):
    sub: str
    email: str
    role: Role
    token_type: str = "access"
    jti: str | None = None
    exp: int | None = None


class CurrentUser(BaseModel):
    user_id: str
    email: str
    role: Role
    token_type: str = "access"


class RegisterRequest(BaseModel):
    email: EmailStr
    name: str = Field(min_length=2, max_length=120)
    password: str = Field(min_length=12, max_length=128)

    @field_validator("password")
    @classmethod
    def validate_password(cls, password: str) -> str:
        _validate_password_strength(password)
        return password


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class RefreshRequest(BaseModel):
    refresh_token: str


class LogoutRequest(BaseModel):
    refresh_token: str


class PasswordResetRequest(BaseModel):
    email: EmailStr


class PasswordResetConfirmRequest(BaseModel):
    token: str
    new_password: str = Field(min_length=12, max_length=128)

    @field_validator("new_password")
    @classmethod
    def validate_new_password(cls, password: str) -> str:
        _validate_password_strength(password)
        return password


class EmailVerificationRequest(BaseModel):
    token: str


class AuthTokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_at: datetime
    role: Role


class MessageResponse(BaseModel):
    message: str


class MeResponse(BaseModel):
    user_id: str
    email: str
    role: Role


def _validate_password_strength(password: str) -> None:
    checks = (
        any(character.islower() for character in password),
        any(character.isupper() for character in password),
        any(character.isdigit() for character in password),
        any(not character.isalnum() for character in password),
    )
    if not all(checks):
        raise ValueError("Password must include lowercase, uppercase, number, and symbol")


__all__ = [
    "ROLE_ADMIN",
    "ROLE_SECURITY_ANALYST",
    "ROLE_VIEWER",
    "AuthTokenResponse",
    "CurrentUser",
    "EmailVerificationRequest",
    "LoginRequest",
    "LogoutRequest",
    "MeResponse",
    "MessageResponse",
    "PasswordResetConfirmRequest",
    "PasswordResetRequest",
    "RefreshRequest",
    "RegisterRequest",
    "Role",
    "TokenPayload",
]
