from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class CloudAccountCreateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    name: str = Field(min_length=2, max_length=100, pattern=r"^[a-zA-Z0-9 ._\-()]+$")
    provider: Literal["aws", "gcp", "google", "google_cloud"] = "aws"
    account_id: str = Field(min_length=3, max_length=128, pattern=r"^[a-zA-Z0-9_.:\-/]+$")
    auth_type: Literal["access_key", "role", "api_key"] = "access_key"
    region: str = Field(default="us-east-1", min_length=2, max_length=64, pattern=r"^[a-zA-Z0-9-]+$")
    access_key_id: str | None = Field(default=None, max_length=128)
    secret_access_key: str | None = Field(default=None, max_length=256)
    api_key: str | None = Field(default=None, max_length=512)
    service_account_json: str | None = Field(default=None, max_length=12000)
    role_arn: str | None = Field(default=None, max_length=256)
    project_id: str | None = Field(default=None, max_length=128, pattern=r"^[a-zA-Z0-9_.:\-]+$")

    @field_validator("provider")
    @classmethod
    def provider_matches_auth(cls, value: str) -> str:
        return "gcp" if value in {"google", "google_cloud"} else value


class CloudAccountResponse(BaseModel):
    id: str
    name: str
    provider: str
    account_id: str
    auth_type: str
    region: str
    access_key_id_masked: str | None = None
    api_key_masked: str | None = None
    role_arn: str | None = None
    project_id: str | None = None
    validation_status: str
    inventory_status: str = "pending"
    resources: list[dict] = Field(default_factory=list)
    service_counts: dict[str, int] = Field(default_factory=dict)
    estimated_monthly_cost: float = 0
    last_synced_at: str | None = None
    created_by: str
    created_at: str
