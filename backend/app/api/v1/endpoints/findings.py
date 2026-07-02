from fastapi import APIRouter, Depends, Query, status

from app.api.deps import CurrentUser, require_roles
from app.application.dto.finding_dto import CreateFindingRequest, FindingResponse
from app.infrastructure.container import (
    get_create_finding_use_case,
    get_list_findings_use_case,
)

router = APIRouter()


@router.get("", response_model=list[FindingResponse])
async def list_findings(
    limit: int = Query(default=100, ge=1, le=500),
    user: CurrentUser = Depends(require_roles("admin", "analyst", "viewer")),
):
    use_case = get_list_findings_use_case()
    findings = await use_case.execute(limit=limit)
    return [
        FindingResponse(
            id=item.id,
            cloud_provider=item.cloud_provider,
            account_id=item.account_id,
            severity=item.severity,
            title=item.title,
            description=item.description,
            source=item.source,
            status=item.status,
            metadata=item.metadata,
            created_at=item.created_at.isoformat(),
        )
        for item in findings
    ]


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
        metadata=payload.metadata,
    )
    return FindingResponse(
        id=item.id,
        cloud_provider=item.cloud_provider,
        account_id=item.account_id,
        severity=item.severity,
        title=item.title,
        description=item.description,
        source=item.source,
        status=item.status,
        metadata=item.metadata,
        created_at=item.created_at.isoformat(),
    )
