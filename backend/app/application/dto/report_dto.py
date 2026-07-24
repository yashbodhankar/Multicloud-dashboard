from pydantic import BaseModel, Field

from app.application.dto.finding_dto import FindingResponse, RiskSummaryResponse


class FindingsReportResponse(BaseModel):
    executive_summary: str
    security_score: int
    total_findings: int
    open_findings: int
    risk_points: int
    findings: list[FindingResponse] = Field(default_factory=list)
    summary: RiskSummaryResponse
