from pydantic import BaseModel, Field


class ScanHistoryResponse(BaseModel):
    id: str
    scan_type: str
    target: str
    requested_by: str
    status: str
    finding_count: int = 0
    started_at: str
    finished_at: str | None = None
    metadata: dict = Field(default_factory=dict)
