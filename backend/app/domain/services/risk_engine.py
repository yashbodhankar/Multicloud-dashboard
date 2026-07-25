from dataclasses import dataclass, field

from app.domain.entities.finding import Finding

SEVERITY_WEIGHTS = {
    "critical": 10,
    "high": 7,
    "medium": 5,
    "low": 2,
    "info": 1,
}


@dataclass
class RiskSummary:
    total_findings: int
    open_findings: int
    risk_points: int
    security_score: int
    severity_counts: dict[str, int] = field(default_factory=dict)
    compliance_counts: dict[str, int] = field(default_factory=dict)
    remediation_counts: dict[str, int] = field(default_factory=dict)


class RiskEngine:
    def score_finding(self, finding: Finding) -> int:
        return SEVERITY_WEIGHTS.get(finding.severity.lower(), 1)

    def summarize(self, findings: list[Finding]) -> RiskSummary:
        severity_counts: dict[str, int] = {}
        compliance_counts: dict[str, int] = {}
        remediation_counts: dict[str, int] = {}
        risk_points = 0
        open_findings = 0

        for finding in findings:
            severity = finding.severity.lower()
            severity_counts[severity] = severity_counts.get(severity, 0) + 1

            remediation_counts[finding.remediation_state] = (
                remediation_counts.get(finding.remediation_state, 0) + 1
            )

            if finding.status.lower() in {"open", "in_progress"}:
                open_findings += 1
                risk_points += finding.risk_score or self.score_finding(finding)

            for control in finding.compliance_mapping:
                compliance_counts[control] = compliance_counts.get(control, 0) + 1

        return RiskSummary(
            total_findings=len(findings),
            open_findings=open_findings,
            risk_points=risk_points,
            security_score=max(0, 100 - min(risk_points, 100)),
            severity_counts=severity_counts,
            compliance_counts=compliance_counts,
            remediation_counts=remediation_counts,
        )
