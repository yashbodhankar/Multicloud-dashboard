from datetime import datetime, timezone

from app.scanners.base import ScanContext, ScannerResult
from app.scanners.errors import ScannerValidationError
from app.utils.mongo import parse_object_id

ALLOWED_SEVERITIES = {"critical", "high", "medium", "low", "info"}
ALLOWED_STATUSES = {"open", "acknowledged", "resolved", "suppressed"}


class ResultNormalizer:
    def normalize(self, result: ScannerResult, context: ScanContext) -> list[dict]:
        now = datetime.now(timezone.utc)
        documents: list[dict] = []

        for finding in result.findings:
            severity = finding.severity.lower()
            status = finding.status.lower()
            if severity not in ALLOWED_SEVERITIES:
                raise ScannerValidationError(f"Unsupported finding severity: {finding.severity}")
            if status not in ALLOWED_STATUSES:
                raise ScannerValidationError(f"Unsupported finding status: {finding.status}")

            documents.append(
                {
                    "project_id": parse_object_id(context.project_id),
                    "cloud_account_id": parse_object_id(context.cloud_account_id),
                    "scan_job_id": parse_object_id(context.scan_job_id),
                    "resource_id": finding.resource_id,
                    "title": finding.title,
                    "description": finding.description,
                    "severity": severity,
                    "status": status,
                    "source": finding.source or result.scanner_name,
                    "first_seen_at": finding.first_seen_at or now,
                    "last_seen_at": finding.last_seen_at or now,
                    "metadata": {
                        **finding.metadata,
                        "scanner_name": result.scanner_name,
                        "scanner_scan_type": result.scan_type,
                        "scanner_metadata": result.metadata,
                    },
                }
            )

        return documents
