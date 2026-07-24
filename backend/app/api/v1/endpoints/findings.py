from fastapi import APIRouter, Depends, HTTPException, Query, status

from app.api.deps import CurrentUser, require_roles
from app.application.dto.finding_dto import (
    CreateFindingRequest,
    FindingResponse,
    RiskSummaryResponse,
    UpdateFindingRequest,
)
from app.infrastructure.container import (
    get_create_finding_use_case,
    get_list_findings_use_case,
    get_summarize_risk_use_case,
)
from app.infrastructure.db.mongo import get_database

router = APIRouter()


def to_finding_response(item) -> FindingResponse:
    return FindingResponse(
        id=item.id,
        cloud_provider=item.cloud_provider,
        account_id=item.account_id,
        severity=item.severity,
        title=item.title,
        description=item.description,
        source=item.source,
        resource=item.resource,
        category=item.category,
        recommendation=item.recommendation,
        compliance_mapping=item.compliance_mapping,
        status=item.status,
        remediation_state=item.remediation_state,
        risk_score=item.risk_score,
        metadata=item.metadata,
        created_at=item.created_at.isoformat(),
    )


@router.get("/summary", response_model=RiskSummaryResponse)
async def summarize_risk(
    user: CurrentUser = Depends(require_roles("admin", "analyst", "viewer")),
):
    use_case = get_summarize_risk_use_case()
    summary = await use_case.execute(limit=500)
    return RiskSummaryResponse(
        total_findings=summary.total_findings,
        open_findings=summary.open_findings,
        risk_points=summary.risk_points,
        security_score=summary.security_score,
        severity_counts=summary.severity_counts,
        compliance_counts=summary.compliance_counts,
        remediation_counts=summary.remediation_counts,
    )


@router.get("", response_model=list[FindingResponse])
async def list_findings(
    limit: int = Query(default=100, ge=1, le=500),
    user: CurrentUser = Depends(require_roles("admin", "analyst", "viewer")),
):
    use_case = get_list_findings_use_case()
    findings = await use_case.execute(limit=limit)
    return [to_finding_response(item) for item in findings]


@router.post("", response_model=FindingResponse, status_code=status.HTTP_201_CREATED)
async def create_finding(
    payload: CreateFindingRequest,
    user: CurrentUser = Depends(require_roles("admin", "analyst")),
):
    use_case = get_create_finding_use_case()
    item = await use_case.execute(
        cloud_provider=payload.cloud_provider,
        account_id=payload.account_id,
        severity=payload.severity,
        title=payload.title,
        description=payload.description,
        source=payload.source,
        resource=payload.resource,
        category=payload.category,
        recommendation=payload.recommendation,
        compliance_mapping=payload.compliance_mapping,
        remediation_state=payload.remediation_state,
        metadata=payload.metadata,
    )
    return to_finding_response(item)


@router.patch("/{finding_id}", response_model=FindingResponse)
async def update_finding(
    finding_id: str,
    payload: UpdateFindingRequest,
    user: CurrentUser = Depends(require_roles("admin", "analyst")),
):
    update = {}
    if payload.status is not None:
        update["status"] = payload.status
    if payload.remediation_state is not None:
        update["remediation_state"] = payload.remediation_state
    if payload.recommendation is not None:
        update["recommendation"] = payload.recommendation

    if not update:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No changes provided")

    collection = get_database()["findings"]
    result = await collection.update_one({"id": finding_id}, {"$set": update})
    if result.matched_count == 0:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Finding not found")

    docs = await collection.find({"id": finding_id}).to_list(1)
    item = (await get_list_findings_use_case().execute(limit=500))
    for finding in item:
        if finding.id == docs[0]["id"]:
            return to_finding_response(finding)

    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Finding not found")
