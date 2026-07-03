from datetime import datetime

from pydantic import BaseModel, EmailStr

from app.schemas.auth import Role


class UserBase(BaseModel):
    email: EmailStr
    name: str
    role: Role
    status: str


class UserCreate(UserBase):
    password: str


class UserPublic(UserBase):
    id: str
    created_at: datetime
    updated_at: datetime
