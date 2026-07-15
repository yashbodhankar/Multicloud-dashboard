from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, ClassVar


@dataclass(slots=True)
class ScanContext:
    scan_job_id: str
    project_id: str
    cloud_account_id: str
    provider: str
    account_identifier: str
    region_scope: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(slots=True)
class RawFinding:
    resource_id: str
    title: str
    severity: str
    description: str | None = None
    status: str = "open"
    source: str | None = None
    metadata: dict[str, Any] = field(default_factory=dict)
    first_seen_at: datetime | None = None
    last_seen_at: datetime | None = None


@dataclass(slots=True)
class ScannerResult:
    scanner_name: str
    scan_type: str
    findings: list[RawFinding] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)
    started_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    completed_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


@dataclass(slots=True)
class ScannerHealth:
    scanner_name: str
    status: str
    message: str | None = None
    checked_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


class BaseScanner(ABC):
    name: ClassVar[str]
    provider: ClassVar[str]
    scan_type: ClassVar[str]
    version: ClassVar[str] = "1.0.0"

    async def validate(self, context: ScanContext) -> None:
        if context.provider != self.provider:
            raise ValueError(f"Scanner {self.name} does not support provider {context.provider}")

    @abstractmethod
    async def scan(self, context: ScanContext, progress) -> ScannerResult:
        raise NotImplementedError

    async def health(self) -> ScannerHealth:
        return ScannerHealth(scanner_name=self.name, status="healthy")
