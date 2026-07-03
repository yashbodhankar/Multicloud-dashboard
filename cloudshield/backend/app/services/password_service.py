import secrets

from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class PasswordService:
    def validate_password_strength(self, password: str) -> None:
        checks = (
            len(password) >= 12,
            any(character.islower() for character in password),
            any(character.isupper() for character in password),
            any(character.isdigit() for character in password),
            any(not character.isalnum() for character in password),
        )
        if not all(checks):
            raise ValueError("Password must be at least 12 characters and include lowercase, uppercase, number, and symbol")

    def hash_password(self, password: str) -> str:
        self.validate_password_strength(password)
        return pwd_context.hash(password)

    def verify_password(self, password: str, password_hash: str) -> bool:
        return pwd_context.verify(password, password_hash)

    def generate_token(self, length: int = 48) -> str:
        return secrets.token_urlsafe(length)
