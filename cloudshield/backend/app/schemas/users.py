from datetime import datetime
from typing import Literal

from pydantic import BaseModel, EmailStr, Field, field_validator

from app.schemas.auth import Role


class UserBase(BaseModel):
    email: EmailStr
    name: str
    role: Role
    status: Literal["active", "disabled"] = "active"


class UserCreate(UserBase):
    password: str = Field(min_length=12, max_length=128)

    @field_validator("password")
    @classmethod
    def validate_password(cls, password: str) -> str:
        checks = (
            any(character.islower() for character in password),
            any(character.isupper() for character in password),
            any(character.isdigit() for character in password),
            any(not character.isalnum() for character in password),
        )
        if not all(checks):
            raise ValueError("Password must include lowercase, uppercase, number, and symbol")
        return password


class UserPublic(UserBase):
    id: str
    email_verified: bool
    created_at: datetime
    updated_at: datetime
