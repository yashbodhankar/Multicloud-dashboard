from app.domain.services.scanner_service import ScannerService


class TriggerScanUseCase:
    def __init__(self, scanner_service: ScannerService) -> None:
        self.scanner_service = scanner_service

    async def execute(self, scan_type: str, target: str, requested_by: str) -> str:
        return await self.scanner_service.trigger_scan(
            scan_type=scan_type,
            target=target,
            requested_by=requested_by,
        )
