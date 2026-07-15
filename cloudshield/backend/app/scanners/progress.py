from datetime import datetime, timezone
from typing import Any


class ScanProgressTracker:
    def __init__(self, scan_job_id: str, scan_jobs_repository=None) -> None:
        self.scan_job_id = scan_job_id
        self.scan_jobs_repository = scan_jobs_repository
        self.current: dict[str, Any] = {
            "percent": 0,
            "stage": "queued",
            "message": None,
            "updated_at": datetime.now(timezone.utc),
        }

    async def update(self, percent: int, stage: str, message: str | None = None) -> dict[str, Any]:
        normalized_percent = max(0, min(100, percent))
        self.current = {
            "percent": normalized_percent,
            "stage": stage,
            "message": message,
            "updated_at": datetime.now(timezone.utc),
        }
        if self.scan_jobs_repository is not None:
            await self.scan_jobs_repository.update_by_id(self.scan_job_id, {"progress": self.current})
        return self.current
