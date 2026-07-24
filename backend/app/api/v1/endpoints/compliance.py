from fastapi import APIRouter, Depends

from app.api.deps import CurrentUser, require_roles
from app.application.dto.compliance_dto import ComplianceControl, ComplianceSummaryResponse
from app.infrastructure.db.mongo import get_database

router = APIRouter()

CONTROLS = [
    ComplianceControl(
        framework="CIS AWS Foundations",
        control_id="2.1.1",
        title="Ensure S3 buckets are not publicly readable",
        category="storage_security",
    ),
    ComplianceControl(
        framework="NIST CSF",
        control_id="PR.DS",
        title="Protect data at rest and in transit",
        category="cloud_posture",
    ),
    ComplianceControl(
        framework="ISO 27001",
        control_id="A.8.12",
        title="Prevent data leakage from secrets and source repositories",
        category="secret_exposure",
    ),
    ComplianceControl(
        framework="PCI DSS",
        control_id="6.2",
        title="Protect public-facing applications from vulnerabilities",
        category="application_security",
    ),
]


@router.get("/summary", response_model=ComplianceSummaryResponse)
async def compliance_summary(
    user: CurrentUser = Depends(require_roles("admin", "analyst", "viewer")),
):
    findings = await get_database()["findings"].find({}, {"compliance_mapping": 1}).to_list(500)
    framework_counts: dict[str, int] = {}
    mapped_controls: set[str] = set()

    for finding in findings:
        for mapping in finding.get("compliance_mapping", []):
            mapped_controls.add(mapping)
            framework = mapping.split(" ", 1)[0]
            if mapping.startswith("CIS"):
                framework = "CIS"
            elif mapping.startswith("ISO"):
                framework = "ISO 27001"
            elif mapping.startswith("NIST"):
                framework = "NIST CSF"
            elif mapping.startswith("PCI"):
                framework = "PCI DSS"
            framework_counts[framework] = framework_counts.get(framework, 0) + 1

    return ComplianceSummaryResponse(
        total_controls_mapped=len(mapped_controls),
        framework_counts=framework_counts,
        controls=CONTROLS,
    )
