from fastapi import APIRouter, Depends, HTTPException, status

from app.api.deps import CurrentUser, require_roles
from app.application.dto.scan_dto import TriggerScanRequest, TriggerScanResponse
from app.infrastructure.container import get_trigger_scan_use_case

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
