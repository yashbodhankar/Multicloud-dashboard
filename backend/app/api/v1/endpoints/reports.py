import csv
import io

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse

from app.api.deps import CurrentUser, require_roles
from app.api.v1.endpoints.findings import to_finding_response
from app.application.dto.finding_dto import RiskSummaryResponse
from app.application.dto.report_dto import FindingsReportResponse
from app.infrastructure.container import get_list_findings_use_case, get_summarize_risk_use_case

router = APIRouter()


@router.get("/findings.json", response_model=FindingsReportResponse)
async def findings_json_report(
    user: CurrentUser = Depends(require_roles("admin", "analyst", "viewer")),
):
    findings = await get_list_findings_use_case().execute(limit=500)
    summary = await get_summarize_risk_use_case().execute(limit=500)
    summary_response = RiskSummaryResponse(
        total_findings=summary.total_findings,
        open_findings=summary.open_findings,
        risk_points=summary.risk_points,
        security_score=summary.security_score,
        severity_counts=summary.severity_counts,
        compliance_counts=summary.compliance_counts,
        remediation_counts=summary.remediation_counts,
    )
    return FindingsReportResponse(
        executive_summary=(
            f"CloudShield found {summary.open_findings} open findings "
            f"with a security score of {summary.security_score}."
        ),
        security_score=summary.security_score,
        total_findings=summary.total_findings,
        open_findings=summary.open_findings,
        risk_points=summary.risk_points,
        findings=[to_finding_response(item) for item in findings],
        summary=summary_response,
    )


@router.get("/findings.csv")
async def findings_csv_report(
    user: CurrentUser = Depends(require_roles("admin", "analyst", "viewer")),
):
    findings = await get_list_findings_use_case().execute(limit=500)
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(
        [
            "id",
            "severity",
            "source",
            "resource",
            "category",
            "risk_score",
            "status",
            "compliance_mapping",
            "recommendation",
        ]
    )
    for item in findings:
        writer.writerow(
            [
                item.id,
                item.severity,
                item.source,
                item.resource,
                item.category,
                item.risk_score,
                item.status,
                "; ".join(item.compliance_mapping),
                item.recommendation,
            ]
        )
    output.seek(0)
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=cloudshield-findings.csv"},
    )
