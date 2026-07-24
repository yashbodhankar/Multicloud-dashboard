from app.domain.entities.finding import Finding
from app.domain.services.risk_engine import RiskEngine


def test_risk_engine_summarizes_open_findings():
    findings = [
        Finding(
            id="finding-1",
            cloud_provider="aws",
            account_id="account-a",
            severity="critical",
            title="Public bucket",
            description="Bucket allows public access.",
            source="s3",
            resource="bucket-a",
            category="storage_security",
            recommendation="Block public access.",
            compliance_mapping=["CIS AWS Foundations 2.1.1"],
            risk_score=10,
        ),
        Finding(
            id="finding-2",
            cloud_provider="external",
            account_id="repo-a",
            severity="high",
            title="Secret exposure",
            description="Repository contains a credential.",
            source="trufflehog",
            resource="repo-a",
            category="secret_exposure",
            recommendation="Rotate the exposed secret.",
            compliance_mapping=["ISO 27001 A.8.12"],
            risk_score=7,
        ),
    ]

    summary = RiskEngine().summarize(findings)

    assert summary.total_findings == 2
    assert summary.open_findings == 2
    assert summary.risk_points == 17
    assert summary.security_score == 83
    assert summary.severity_counts == {"critical": 1, "high": 1}
    assert summary.compliance_counts["CIS AWS Foundations 2.1.1"] == 1
