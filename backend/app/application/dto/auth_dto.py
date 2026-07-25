from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class LoginRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    username: str = Field(min_length=3, max_length=64, pattern=r"^[a-zA-Z0-9_.-]+$")
    password: str = Field(min_length=1, max_length=128)


class LoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    role: str


class RegisterRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    username: str = Field(min_length=3, max_length=64, pattern=r"^[a-zA-Z0-9_.-]+$")
    password: str = Field(min_length=8, max_length=128)
    email: str = Field(min_length=5, max_length=254, pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    full_name: str = Field(min_length=2, max_length=120, pattern=r"^[a-zA-Z0-9 ._'()-]+$")
    preferred_clouds: list[str] = Field(default_factory=lambda: ["aws"])
    cloud_api_key: str | None = Field(default=None, max_length=512)
    subscription_plan: Literal["starter", "team", "business", "enterprise"] = "starter"

    @field_validator("preferred_clouds")
    @classmethod
    def validate_preferred_clouds(cls, value: list[str]) -> list[str]:
        if len(value) > 4:
            raise ValueError("Too many preferred clouds")
        return value
