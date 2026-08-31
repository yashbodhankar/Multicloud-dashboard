from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator

from app.application.dto.auth_dto import _validate_cloud_api_key


class UserPreferences(BaseModel):
    preferred_clouds: list[str] = Field(default_factory=list)
    cloud_api_key_masked: str | None = None


class Subscription(BaseModel):
    plan: str = "starter"
    status: str = "active"
    seats: int = 1
    billing_cycle: str = "monthly"


class UserProfileResponse(BaseModel):
    username: str
    email: str
    full_name: str
    role: str
    preferences: UserPreferences
    subscription: Subscription
    created_at: str


class UserProfileUpdateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    email: str | None = Field(
        default=None,
        min_length=5,
        max_length=254,
        pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$",
    )
    full_name: str | None = Field(
        default=None,
        min_length=2,
        max_length=120,
        pattern=r"^[a-zA-Z0-9 ._'()-]+$",
    )
    preferred_clouds: list[str] | None = None
    cloud_api_key: str | None = Field(default=None, max_length=512)

    @field_validator("preferred_clouds")
    @classmethod
    def validate_preferred_clouds(cls, value: list[str] | None) -> list[str] | None:
        if value is not None and len(value) > 4:
            raise ValueError("Too many preferred clouds")
        return value

    @field_validator("cloud_api_key")
    @classmethod
    def validate_cloud_api_key(cls, value: str | None) -> str | None:
        return _validate_cloud_api_key(value)


class SubscriptionUpdateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    plan: Literal["starter", "team", "business", "enterprise"] = "starter"
    seats: int = Field(default=1, ge=1, le=500)
    billing_cycle: Literal["monthly", "annual"] = "monthly"
