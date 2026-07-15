from functools import lru_cache

from app.repositories.findings_repository import FindingsRepository
from app.repositories.scan_jobs_repository import ScanJobsRepository
from app.scanners.manager import ScannerManager


@lru_cache
def get_scanner_manager() -> ScannerManager:
    return ScannerManager(
        scan_jobs_repository=ScanJobsRepository(),
        findings_repository=FindingsRepository(),
    )
