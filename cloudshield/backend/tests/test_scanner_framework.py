from bson import ObjectId
import pytest

from app.scanners.base import BaseScanner, RawFinding, ScanContext, ScannerResult
from app.scanners.errors import ScannerRetryableError
from app.scanners.manager import ScannerManager
from app.scanners.retry import RetryPolicy


class FakeScanJobsRepository:
    def __init__(self) -> None:
        self.updates: list[tuple[str, dict]] = []

    async def update_by_id(self, scan_job_id: str, updates: dict) -> dict:
        self.updates.append((scan_job_id, updates))
        return {"id": scan_job_id, **updates}


class FakeFindingsRepository:
    def __init__(self) -> None:
        self.created: list[dict] = []

    async def create(self, payload: dict) -> dict:
        self.created.append(payload)
        return {"id": str(ObjectId()), **payload}


class ExampleScanner(BaseScanner):
    name = "example-config"
    provider = "generic"
    scan_type = "configuration"

    async def scan(self, context: ScanContext, progress) -> ScannerResult:
        await progress.update(60, "collecting", "Collecting configuration")
        return ScannerResult(
            scanner_name=self.name,
            scan_type=self.scan_type,
            findings=[
                RawFinding(
                    resource_id="resource-1",
                    title="Example finding",
                    severity="high",
                    description="Normalized by framework",
                )
            ],
        )


class FlakyScanner(ExampleScanner):
    name = "flaky-config"

    def __init__(self) -> None:
        self.calls = 0

    async def scan(self, context: ScanContext, progress) -> ScannerResult:
        self.calls += 1
        if self.calls == 1:
            raise ScannerRetryableError("Temporary scanner failure", scanner_name=self.name)
        return await super().scan(context, progress)


@pytest.fixture()
def scan_context() -> ScanContext:
    return ScanContext(
        scan_job_id=str(ObjectId()),
        project_id=str(ObjectId()),
        cloud_account_id=str(ObjectId()),
        provider="generic",
        account_identifier="example-account",
    )


@pytest.mark.asyncio
async def test_scanner_manager_runs_and_normalizes_findings(scan_context):
    scan_jobs = FakeScanJobsRepository()
    findings = FakeFindingsRepository()
    manager = ScannerManager(
        retry_policy=RetryPolicy(max_attempts=1, backoff_seconds=0),
        scan_jobs_repository=scan_jobs,
        findings_repository=findings,
    )
    manager.register(ExampleScanner())

    summary = await manager.run_scan("example-config", scan_context)

    assert summary.status == "succeeded"
    assert summary.findings_count == 1
    assert findings.created[0]["source"] == "example-config"
    assert findings.created[0]["severity"] == "high"
    assert any(update[1].get("status") == "running" for update in scan_jobs.updates)
    assert any(update[1].get("status") == "succeeded" for update in scan_jobs.updates)


@pytest.mark.asyncio
async def test_scanner_manager_retries_retryable_errors(scan_context):
    manager = ScannerManager(retry_policy=RetryPolicy(max_attempts=2, backoff_seconds=0))
    scanner = FlakyScanner()
    manager.register(scanner)
    manager.register(ExampleScanner())  # Register another scanner to ensure it doesn't interfere
    manager.register(FlakyScanner())  # Register another instance of FlakyScanner to ensure it doesn't interfere
    async with manager.run_scan("flaky-config", scan_context) as summary:
        summary = await summary  # Await the context manager to get the summary
        scanner.calls = 0  # Reset the call count for the next scan
    
    summary = await manager.run_scan("flaky-config", scan_context)

    assert scanner.calls == 2
    assert summary.attempts == 2
    assert summary.status == "succeeded"


@pytest.mark.asyncio
async def test_scanner_manager_reports_health():
    manager = ScannerManager()
    manager.register(ExampleScanner())

    health = await manager.health()

    assert health[0].scanner_name == "example-config"
    assert health[0].status == "healthy"
