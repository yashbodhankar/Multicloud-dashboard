from datetime import datetime, timedelta, timezone
from uuid import uuid4

from jose import JWTError, jwt
from pydantic import ValidationError

from app.config.settings import settings
from app.schemas.auth import TokenPayload


class TokenError(ValueError):
    pass


def create_access_token(
    subject: str,
    email: str,
    role: str,
    token_type: str = "access",
    jti: str | None = None,
) -> str:
    expires_at = datetime.now(timezone.utc) + timedelta(minutes=settings.jwt_access_token_expire_minutes)
    payload = {
        "sub": subject,
        "email": email,
        "role": role,
        "token_type": token_type,
        "jti": jti or str(uuid4()),
        "exp": expires_at,
    }
    return jwt.encode(payload, settings.jwt_secret, algorithm=settings.jwt_algorithm)


def create_refresh_token(subject: str, email: str, role: str, jti: str | None = None) -> str:
    expires_at = datetime.now(timezone.utc) + timedelta(days=settings.jwt_refresh_token_expire_days)
    payload = {
        "sub": subject,
        "email": email,
        "role": role,
        "token_type": "refresh",
        "jti": jti or str(uuid4()),
        "exp": expires_at,
    }
    return jwt.encode(payload, settings.jwt_secret, algorithm=settings.jwt_algorithm)


def decode_access_token(token: str) -> TokenPayload:
    try:
        payload = jwt.decode(token, settings.jwt_secret, algorithms=[settings.jwt_algorithm])
        return TokenPayload.model_validate(payload)
    except (JWTError, ValidationError) as exc:
        raise TokenError("Invalid or expired token") from exc
