import hashlib
from datetime import datetime, timedelta, timezone
from uuid import uuid4

from app.auth.jwt import create_access_token as create_jwt_access_token, create_refresh_token as create_jwt_refresh_token
from app.config.settings import settings


class TokenService:
    def generate_jti(self) -> str:
        return str(uuid4())

    def hash_token(self, token: str) -> str:
        return hashlib.sha256(token.encode("utf-8")).hexdigest()

    def create_access_token(self, subject: str, email: str, role: str) -> tuple[str, datetime, str]:
        jti = self.generate_jti()
        token = create_jwt_access_token(
            subject=subject,
            email=email,
            role=role,
            token_type="access",
            jti=jti,
        )
        expires_at = datetime.now(timezone.utc) + timedelta(minutes=settings.jwt_access_token_expire_minutes)
        return token, expires_at, jti

    def create_refresh_token(self, subject: str, email: str, role: str) -> tuple[str, datetime, str]:
        jti = self.generate_jti()
        token = create_jwt_refresh_token(subject=subject, email=email, role=role, jti=jti)
        expires_at = datetime.now(timezone.utc) + timedelta(days=settings.jwt_refresh_token_expire_days)
        return token, expires_at, jti
