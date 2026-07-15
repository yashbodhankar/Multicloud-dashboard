from dataclasses import asdict

from app.scanners.manager import ScannerManager


class ScannerHealthMonitor:
    def __init__(self, manager: ScannerManager) -> None:
        self.manager = manager

    async def status(self) -> dict:
        checks = await self.manager.health()
        unhealthy = [check for check in checks if check.status != "healthy"]
        return {
            "status": "degraded" if unhealthy else "healthy",
            "registered_scanners": len(checks),
            "checks": [asdict(check) for check in checks],
        }
