import json
import re
from typing import Any, Literal, Self

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


AWS_ACCOUNT_ID_RE = re.compile(r"^\d{12}$")
AWS_ACCESS_KEY_ID_RE = re.compile(r"^(A3T[A-Z0-9]|AKIA|ASIA)[A-Z0-9]{16}$")
AWS_SECRET_ACCESS_KEY_RE = re.compile(r"^[A-Za-z0-9/+=]{40}$")
AWS_ROLE_ARN_RE = re.compile(r"^arn:(aws|aws-us-gov|aws-cn):iam::\d{12}:role/[A-Za-z0-9+=,.@_\-/]+$")
GENERIC_API_KEY_RE = re.compile(r"^[A-Za-z0-9._~+/=\-]{16,512}$")
GOOGLE_API_KEY_RE = re.compile(r"^AIza[0-9A-Za-z\-_]{35}$")
GCP_PROJECT_ID_RE = re.compile(r"^[a-z][a-z0-9-]{4,28}[a-z0-9]$")

OPTIONAL_SECRET_FIELDS = {
    "access_key_id",
    "secret_access_key",
    "api_key",
    "service_account_json",
    "role_arn",
    "project_id",
}


def _load_service_account_json(value: str) -> dict[str, Any]:
    try:
        data = json.loads(value)
    except json.JSONDecodeError as exc:
        raise ValueError("Google Cloud service account key must be valid JSON") from exc

    if not isinstance(data, dict):
        raise ValueError("Google Cloud service account key must be a JSON object")
    required_fields = {"type", "project_id", "private_key", "client_email", "token_uri"}
    missing = sorted(field for field in required_fields if not data.get(field))
    if missing:
        raise ValueError(f"Google Cloud service account key is missing: {', '.join(missing)}")
    if data.get("type") != "service_account":
        raise ValueError("Google Cloud service account key must have type=service_account")
    if not str(data["client_email"]).endswith(".gserviceaccount.com"):
        raise ValueError("Google Cloud service account email must end with .gserviceaccount.com")
    if "BEGIN PRIVATE KEY" not in str(data["private_key"]):
        raise ValueError("Google Cloud service account private_key is not a valid private key")
    return data


class CloudAccountCreateRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    name: str = Field(min_length=2, max_length=100, pattern=r"^[a-zA-Z0-9 ._\-()]+$")
    provider: Literal["aws", "gcp", "google", "google_cloud"] = "aws"
    account_id: str = Field(min_length=3, max_length=128, pattern=r"^[a-zA-Z0-9_.:\-/]+$")
    auth_type: Literal["access_key", "role", "service_account", "api_key"] = "access_key"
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

    @field_validator(*OPTIONAL_SECRET_FIELDS, mode="before")
    @classmethod
    def blank_strings_are_missing(cls, value: str | None) -> str | None:
        if value is None:
            return None
        if isinstance(value, str) and not value.strip():
            return None
        return value

    @field_validator("access_key_id")
    @classmethod
    def validate_access_key_id(cls, value: str | None) -> str | None:
        if value is not None and not AWS_ACCESS_KEY_ID_RE.fullmatch(value):
            raise ValueError("AWS access key ID must be a 20-character AKIA/ASIA access key")
        return value

    @field_validator("secret_access_key")
    @classmethod
    def validate_secret_access_key(cls, value: str | None) -> str | None:
        if value is not None and not AWS_SECRET_ACCESS_KEY_RE.fullmatch(value):
            raise ValueError("AWS secret access key must be 40 characters and contain no spaces")
        return value

    @field_validator("api_key")
    @classmethod
    def validate_api_key(cls, value: str | None) -> str | None:
        if value is not None and not GENERIC_API_KEY_RE.fullmatch(value):
            raise ValueError("API key must be at least 16 characters and contain no whitespace")
        return value

    @field_validator("role_arn")
    @classmethod
    def validate_role_arn(cls, value: str | None) -> str | None:
        if value is not None and not AWS_ROLE_ARN_RE.fullmatch(value):
            raise ValueError("AWS role ARN must be a valid IAM role ARN")
        return value

    @model_validator(mode="after")
    def validate_provider_credentials(self) -> Self:
        if self.provider == "aws":
            if not AWS_ACCOUNT_ID_RE.fullmatch(self.account_id):
                raise ValueError("AWS account ID must be exactly 12 digits")
            if self.auth_type == "access_key":
                if not self.access_key_id or not self.secret_access_key:
                    raise ValueError("AWS access key authentication requires access_key_id and secret_access_key")
                return self
            if self.auth_type == "role":
                if not self.role_arn:
                    raise ValueError("AWS role authentication requires role_arn")
                return self
            raise ValueError("AWS accounts require access_key or role authentication")

        if self.provider == "gcp":
            if self.auth_type == "api_key" and self.service_account_json:
                self.auth_type = "service_account"
            elif self.auth_type == "api_key":
                raise ValueError("Google Cloud inventory requires a service account JSON key; API keys are not sufficient")
            elif self.auth_type != "service_account":
                raise ValueError("Google Cloud accounts require service_account authentication")

            if not self.project_id:
                raise ValueError("Google Cloud project_id is required")
            if not GCP_PROJECT_ID_RE.fullmatch(self.project_id):
                raise ValueError("Google Cloud project_id must be 6-30 lowercase letters, numbers, or hyphens")
            if not self.service_account_json:
                raise ValueError("Google Cloud service_account_json is required")

            service_account = _load_service_account_json(self.service_account_json)
            service_project_id = service_account.get("project_id")
            if service_project_id != self.project_id:
                raise ValueError("Google Cloud service account project_id must match the selected project_id")
            if self.api_key and not GOOGLE_API_KEY_RE.fullmatch(self.api_key):
                raise ValueError("Google Cloud API key must start with AIza and be 39 characters long")
            return self

        raise ValueError("Unsupported cloud provider")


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
    validation_error: str | None = None
    inventory_status: str = "pending"
    inventory_error: str | None = None
    resources: list[dict] = Field(default_factory=list)
    service_counts: dict[str, int] = Field(default_factory=dict)
    estimated_monthly_cost: float = 0
    last_synced_at: str | None = None
    created_by: str
    created_at: str


class CloudAccountStatusSummary(BaseModel):
    id: str
    name: str
    provider: str
    account_id: str
    validation_status: str
    validation_error: str | None = None
    inventory_status: str
    inventory_error: str | None = None
    service_counts: dict[str, int] = Field(default_factory=dict)
    resource_count: int = 0
    last_synced_at: str | None = None
    is_healthy: bool = True
    health_message: str = "Operational"


class CloudStatusDashboard(BaseModel):
    total_accounts: int
    healthy_accounts: int
    syncing_accounts: int
    failed_accounts: int
    needs_validation: int
    total_resources: int
    providers_summary: dict[str, dict[str, int]] = Field(default_factory=dict)
    accounts: list[CloudAccountStatusSummary] = Field(default_factory=list)
