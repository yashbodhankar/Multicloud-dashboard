from pydantic import BaseModel, Field


class ComplianceControl(BaseModel):
    framework: str
    control_id: str
    title: str
    category: str


class ComplianceSummaryResponse(BaseModel):
    total_controls_mapped: int
    framework_counts: dict[str, int] = Field(default_factory=dict)
    controls: list[ComplianceControl] = Field(default_factory=list)
