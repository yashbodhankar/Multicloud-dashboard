from fastapi import APIRouter, Depends, HTTPException, status

from app.api.deps import CurrentUser, require_roles
from app.application.dto.scan_dto import TriggerScanRequest, TriggerScanResponse
from app.application.dto.scan_history_dto import ScanHistoryResponse
from app.infrastructure.container import get_trigger_scan_use_case
from app.infrastructure.db.mongo import get_database

router = APIRouter()


@router.post("/trigger", response_model=TriggerScanResponse, status_code=status.HTTP_202_ACCEPTED)
async def trigger_scan(
    payload: TriggerScanRequest,
    user: CurrentUser = Depends(require_roles("admin", "analyst")),
):
    use_case = get_trigger_scan_use_case()
    try:
        task_id = await use_case.execute(
            scan_type=payload.scan_type,
            target=payload.target,
            requested_by=user.user_id,
        )
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc

    return TriggerScanResponse(task_id=task_id, message="Scan queued")


@router.get("/history", response_model=list[ScanHistoryResponse])
async def scan_history(
    user: CurrentUser = Depends(require_roles("admin", "analyst", "viewer")),
):
    docs = await get_database()["scan_runs"].find().sort("started_at", -1).limit(50).to_list(50)
    return [
        ScanHistoryResponse(
            id=doc["id"],
            scan_type=doc["scan_type"],
            target=doc["target"],
            requested_by=doc["requested_by"],
            status=doc["status"],
            finding_count=doc.get("finding_count", 0),
            started_at=doc["started_at"].isoformat(),
            finished_at=doc.get("finished_at").isoformat() if doc.get("finished_at") else None,
            metadata=doc.get("metadata", {}),
        )
        for doc in docs
    ]
