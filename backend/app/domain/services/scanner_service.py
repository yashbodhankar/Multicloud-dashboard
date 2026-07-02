from abc import ABC, abstractmethod


class ScannerService(ABC):
    @abstractmethod
    async def trigger_scan(self, scan_type: str, target: str, requested_by: str) -> str:
        raise NotImplementedError
