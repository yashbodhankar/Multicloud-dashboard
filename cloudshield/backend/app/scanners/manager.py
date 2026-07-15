import logging
from dataclasses import dataclass, field
from datetime import datetime, timezone

from app.scanners.base import BaseScanner, ScanContext, ScannerHealth
from app.scanners.errors import ScannerExecutionError, ScannerNotFoundError
from app.scanners.normalizer import ResultNormalizer
from app.scanners.progress import ScanProgressTracker
from app.scanners.retry import RetryPolicy

logger = logging.getLogger(__name__)


@dataclass(slots=True)
class ScanRunSummary:
    scan_job_id: str
    scanner_name: str
    status: str
    findings_count: int = 0
    attempts: int = 0
    error_message: str | None = None
    started_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    completed_at: datetime | None = None


class ScannerManager:
    def __init__(
        self,
        normalizer: ResultNormalizer | None = None,
        retry_policy: RetryPolicy | None = None,
        scan_jobs_repository=None,
        findings_repository=None,
    ) -> None:
        self.normalizer = normalizer or ResultNormalizer()
        self.retry_policy = retry_policy or RetryPolicy()
        self.scan_jobs_repository = scan_jobs_repository
        self.findings_repository = findings_repository
        self._scanners: dict[str, BaseScanner] = {}

    def register(self, scanner: BaseScanner) -> None:
        if not isinstance(scanner, BaseScanner):
            raise TypeError("Scanner must inherit from BaseScanner")
        self._scanners[scanner.name] = scanner

    def get(self, scanner_name: str) -> BaseScanner:
        scanner = self._scanners.get(scanner_name)
        if scanner is None:
            raise ScannerNotFoundError(f"Scanner not registered: {scanner_name}", scanner_name=scanner_name)
        return scanner

    def list_scanners(self) -> list[dict[str, str]]:
        return [
            {
                "name": scanner.name,
                "provider": scanner.provider,
                "scan_type": scanner.scan_type,
                "version": scanner.version,
            }
            for scanner in self._scanners.values()
        ]

    async def run_scan(self, scanner_name: str, context: ScanContext) -> ScanRunSummary:
        scanner = self.get(scanner_name)
        progress = ScanProgressTracker(context.scan_job_id, self.scan_jobs_repository)
        summary = ScanRunSummary(scan_job_id=context.scan_job_id, scanner_name=scanner.name, status="running")

        await self._update_scan_job(
            context.scan_job_id,
            {
                "status": "running",
                "started_at": summary.started_at,
                "scanner_name": scanner.name,
                "attempt_count": 0,
            },
        )
        await progress.update(5, "starting", "Preparing scanner")

        async def operation(attempt: int):
            summary.attempts = attempt
            await self._update_scan_job(context.scan_job_id, {"attempt_count": attempt})
            logger.info("scanner_attempt_started", extra={"scanner": scanner.name, "scan_job_id": context.scan_job_id, "attempt": attempt})
            await scanner.validate(context)
            await progress.update(20, "scanning", "Scanner execution started")
            return await scanner.scan(context, progress)

        async def on_retry(attempt: int, exc: Exception) -> None:
            logger.warning(
                "scanner_retry",
                extra={"scanner": scanner.name, "scan_job_id": context.scan_job_id, "attempt": attempt, "error": str(exc)},
            )
            await progress.update(20, "retrying", str(exc))

        try:
            result = await self.retry_policy.run(operation, on_retry=on_retry)
            findings = self.normalizer.normalize(result, context)
            for finding in findings:
                if self.findings_repository is not None:
                    await self.findings_repository.create(finding)

            summary.status = "succeeded"
            summary.findings_count = len(findings)
            summary.completed_at = datetime.now(timezone.utc)
            await progress.update(100, "completed", "Scanner execution completed")
            await self._update_scan_job(
                context.scan_job_id,
                {
                    "status": "succeeded",
                    "completed_at": summary.completed_at,
                    "findings_count": summary.findings_count,
                    "error_message": None,
                },
            )
            logger.info(
                "scanner_completed",
                extra={"scanner": scanner.name, "scan_job_id": context.scan_job_id, "findings_count": summary.findings_count},
            )
            return summary
        except Exception as exc:
            summary.status = "failed"
            summary.error_message = str(exc)
            summary.completed_at = datetime.now(timezone.utc)
            await progress.update(progress.current["percent"], "failed", str(exc))
            await self._update_scan_job(
                context.scan_job_id,
                {
                    "status": "failed",
                    "completed_at": summary.completed_at,
                    "error_message": str(exc),
                    "attempt_count": summary.attempts,
                },
            )
            logger.exception("scanner_failed", extra={"scanner": scanner.name, "scan_job_id": context.scan_job_id})
            raise ScannerExecutionError(str(exc), scanner_name=scanner.name) from exc

    async def health(self) -> list[ScannerHealth]:
        checks: list[ScannerHealth] = []
        for scanner in self._scanners.values():
            try:
                checks.append(await scanner.health())
            except Exception as exc:
                checks.append(ScannerHealth(scanner_name=scanner.name, status="unhealthy", message=str(exc)))
        return checks

    async def _update_scan_job(self, scan_job_id: str, updates: dict) -> None:
        if self.scan_jobs_repository is not None:
            await self.scan_jobs_repository.update_by_id(scan_job_id, updates)
