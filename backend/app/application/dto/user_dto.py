from pydantic import BaseModel, Field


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
    email: str | None = Field(default=None, min_length=5, max_length=254)
    full_name: str | None = Field(default=None, min_length=2, max_length=120)
    preferred_clouds: list[str] | None = None
    cloud_api_key: str | None = Field(default=None, max_length=512)


class SubscriptionUpdateRequest(BaseModel):
    plan: str = Field(default="starter")
    seats: int = Field(default=1, ge=1, le=500)
    billing_cycle: str = Field(default="monthly")
