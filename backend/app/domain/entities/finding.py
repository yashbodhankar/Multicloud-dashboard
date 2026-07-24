from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any


@dataclass
class Finding:
    id: str
    cloud_provider: str
    account_id: str
    severity: str
    title: str
    description: str
    source: str
    resource: str
    category: str
    recommendation: str
    compliance_mapping: list[str] = field(default_factory=list)
    status: str = "open"
    remediation_state: str = "not_started"
    risk_score: int = 0
    metadata: dict[str, Any] = field(default_factory=dict)
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
