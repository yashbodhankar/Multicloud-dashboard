import pytest

from app.application.use_cases.trigger_scan import TriggerScanUseCase


class FakeScannerService:
    async def trigger_scan(self, scan_type: str, target: str, requested_by: str) -> str:
        return f"{scan_type}:{target}:{requested_by}"


@pytest.mark.asyncio
async def test_trigger_scan_use_case_returns_task_id():
    use_case = TriggerScanUseCase(scanner_service=FakeScannerService())
    task_id = await use_case.execute("s3", "bucket-a", "alice")
    assert task_id == "s3:bucket-a:alice"
