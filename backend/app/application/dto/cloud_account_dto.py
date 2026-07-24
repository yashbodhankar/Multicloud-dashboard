from pydantic import BaseModel, Field


class CloudAccountCreateRequest(BaseModel):
    name: str
    provider: str = Field(default="aws")
    account_id: str
    auth_type: str = Field(default="access_key")
    region: str = Field(default="us-east-1")
    access_key_id: str | None = None
    secret_access_key: str | None = None
    api_key: str | None = None
    role_arn: str | None = None
    project_id: str | None = None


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
