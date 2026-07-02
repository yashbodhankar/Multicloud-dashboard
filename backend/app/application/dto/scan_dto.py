from pydantic import BaseModel


class TriggerScanRequest(BaseModel):
    scan_type: str
    target: str


class TriggerScanResponse(BaseModel):
    task_id: str
    message: str
