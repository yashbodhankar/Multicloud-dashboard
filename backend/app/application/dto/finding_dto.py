from typing import Literal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class FindingResponse(BaseModel):
    id: str
    cloud_provider: str
    account_id: str
    severity: str
    title: str
    description: str
    source: str
    resource: str
    category: str
    recommendation: str
    compliance_mapping: list[str] = Field(default_factory=list)
    status: str
    remediation_state: str
    risk_score: int
    metadata: dict = Field(default_factory=dict)
    created_at: str


class CreateFindingRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    cloud_provider: Literal["aws", "gcp", "azure", "external"]
    account_id: str = Field(min_length=1, max_length=128)
    severity: Literal["critical", "high", "medium", "low", "info"]
    title: str = Field(min_length=3, max_length=200)
    description: str = Field(min_length=3, max_length=2000)
    source: str = Field(min_length=2, max_length=80, pattern=r"^[a-zA-Z0-9_.-]+$")
    resource: str = Field(default="unknown", min_length=1, max_length=256)
    category: str = Field(default="security", min_length=2, max_length=80, pattern=r"^[a-zA-Z0-9_.-]+$")
    recommendation: str = Field(
        default="Review the finding and apply the recommended control.",
        min_length=3,
        max_length=2000,
    )
    compliance_mapping: list[str] = Field(default_factory=list, max_length=20)
    remediation_state: Literal["not_started", "in_progress", "completed", "accepted_risk"] = (
        "not_started"
    )
    metadata: dict = Field(default_factory=dict)

    @field_validator("metadata")
    @classmethod
    def validate_metadata_size(cls, value: dict) -> dict:
        if len(str(value)) > 4000:
            raise ValueError("Metadata payload is too large")
        return value


class UpdateFindingRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)

    status: Literal["open", "in_progress", "resolved", "suppressed"] | None = None
    remediation_state: Literal["not_started", "in_progress", "completed", "accepted_risk"] | None = None
    recommendation: str | None = Field(default=None, min_length=3, max_length=2000)


class RiskSummaryResponse(BaseModel):
    total_findings: int
    open_findings: int
    risk_points: int
    security_score: int
    severity_counts: dict[str, int] = Field(default_factory=dict)
    compliance_counts: dict[str, int] = Field(default_factory=dict)
    remediation_counts: dict[str, int] = Field(default_factory=dict)
