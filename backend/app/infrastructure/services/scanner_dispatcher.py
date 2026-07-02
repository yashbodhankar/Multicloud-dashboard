import asyncio

from app.domain.services.scanner_service import ScannerService
from app.infrastructure.tasks.scan_tasks import (
    aws_security_hub_scan_task,
    s3_scan_task,
    trufflehog_scan_task,
    zap_scan_task,
)


class CeleryScannerDispatcher(ScannerService):
    async def trigger_scan(self, scan_type: str, target: str, requested_by: str) -> str:
        mapping = {
            "aws_security_hub": aws_security_hub_scan_task,
            "s3": s3_scan_task,
            "trufflehog": trufflehog_scan_task,
            "zap": zap_scan_task,
        }
        task = mapping.get(scan_type)
        if task is None:
            raise ValueError(f"Unsupported scan type: {scan_type}")

        # Celery send is sync; keep endpoint async by isolating call in thread.
        result = await asyncio.to_thread(task.delay, target, requested_by)
        return str(result.id)
