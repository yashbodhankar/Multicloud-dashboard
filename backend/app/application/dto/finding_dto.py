from pydantic import BaseModel, Field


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
    cloud_provider: str
    account_id: str
    severity: str
    title: str
    description: str
    source: str
    resource: str = "unknown"
    category: str = "security"
    recommendation: str = "Review the finding and apply the recommended control."
    compliance_mapping: list[str] = Field(default_factory=list)
    remediation_state: str = "not_started"
    metadata: dict = Field(default_factory=dict)


class UpdateFindingRequest(BaseModel):
    status: str | None = None
    remediation_state: str | None = None
    recommendation: str | None = None


class RiskSummaryResponse(BaseModel):
    total_findings: int
    open_findings: int
    risk_points: int
    security_score: int
    severity_counts: dict[str, int] = Field(default_factory=dict)
    compliance_counts: dict[str, int] = Field(default_factory=dict)
    remediation_counts: dict[str, int] = Field(default_factory=dict)
