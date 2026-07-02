from dataclasses import dataclass, field
from datetime import datetime, timezone


@dataclass
class ScanRequest:
    scan_type: str
    target: str
    requested_by: str
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
