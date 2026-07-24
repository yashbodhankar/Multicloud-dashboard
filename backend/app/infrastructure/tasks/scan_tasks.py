import logging
import uuid
from datetime import datetime, timezone
from typing import Any

from pymongo import MongoClient

from app.core.config import settings
from app.domain.services.risk_engine import SEVERITY_WEIGHTS
from app.infrastructure.tasks.celery_app import celery_app

logger = logging.getLogger(__name__)


def _base_finding(
    *,
    scan_type: str,
    target: str,
    requested_by: str,
    severity: str,
    title: str,
    description: str,
    resource: str,
    category: str,
    recommendation: str,
    compliance_mapping: list[str],
    metadata: dict[str, Any] | None = None,
) -> dict[str, Any]:
    provider = "aws" if scan_type in {"aws_security_hub", "s3"} else "external"
    if scan_type == "gcp_security":
        provider = "gcp"

    return {
        "id": str(uuid.uuid4()),
        "cloud_provider": provider,
        "account_id": target,
        "severity": severity,
        "title": title,
        "description": description,
        "source": scan_type,
        "resource": resource,
        "category": category,
        "recommendation": recommendation,
        "compliance_mapping": compliance_mapping,
        "status": "open",
        "remediation_state": "not_started",
        "risk_score": SEVERITY_WEIGHTS.get(severity.lower(), 1),
        "metadata": {
            "requested_by": requested_by,
            "target": target,
            **(metadata or {}),
        },
        "created_at": datetime.now(timezone.utc),
    }


def _persist_findings(findings: list[dict[str, Any]]) -> int:
    if not findings:
        return 0

    with MongoClient(settings.mongodb_uri) as client:
        client[settings.mongodb_db]["findings"].insert_many(findings)
    return len(findings)


def _persist_scan_run(
    *,
    scan_type: str,
    target: str,
    requested_by: str,
    finding_count: int,
    status: str = "completed",
) -> str:
    scan_run_id = str(uuid.uuid4())
    now = datetime.now(timezone.utc)
    with MongoClient(settings.mongodb_uri) as client:
        client[settings.mongodb_db]["scan_runs"].insert_one(
            {
                "id": scan_run_id,
                "scan_type": scan_type,
                "target": target,
                "requested_by": requested_by,
                "status": status,
                "finding_count": finding_count,
                "started_at": now,
                "finished_at": now,
                "metadata": {"execution_mode": "celery"},
            }
        )
    return scan_run_id


@celery_app.task(name="scan.aws_security_hub")
def aws_security_hub_scan_task(target: str, requested_by: str) -> dict:
    logger.info("running_security_hub_scan", extra={"target": target, "requested_by": requested_by})
    findings = [
        _base_finding(
            scan_type="aws_security_hub",
            target=target,
            requested_by=requested_by,
            severity="high",
            title="Security Hub baseline review required",
            description="The AWS account has been queued for Security Hub posture review.",
            resource=target,
            category="cloud_posture",
            recommendation="Enable AWS Security Hub standards and remediate failed high-severity controls.",
            compliance_mapping=["CIS AWS Foundations", "NIST CSF PR.DS"],
            metadata={"scanner_status": "simulated"},
        )
    ]
    finding_count = _persist_findings(findings)
    scan_run_id = _persist_scan_run(
        scan_type="aws_security_hub",
        target=target,
        requested_by=requested_by,
        finding_count=finding_count,
    )
    return {
        "scan_type": "aws_security_hub",
        "target": target,
        "requested_by": requested_by,
        "status": "completed",
        "finding_count": finding_count,
        "scan_run_id": scan_run_id,
    }


@celery_app.task(name="scan.s3")
def s3_scan_task(target: str, requested_by: str) -> dict:
    logger.info("running_s3_scan", extra={"target": target, "requested_by": requested_by})
    findings = [
        _base_finding(
            scan_type="s3",
            target=target,
            requested_by=requested_by,
            severity="critical",
            title="S3 bucket exposure check failed",
            description="The bucket should be reviewed for public ACLs and policy exposure.",
            resource=target,
            category="storage_security",
            recommendation="Block public access, remove broad grants, and enforce bucket ownership controls.",
            compliance_mapping=["CIS AWS Foundations 2.1.1", "PCI DSS 3.4"],
            metadata={"scanner_status": "simulated"},
        )
    ]
    finding_count = _persist_findings(findings)
    scan_run_id = _persist_scan_run(
        scan_type="s3",
        target=target,
        requested_by=requested_by,
        finding_count=finding_count,
    )
    return {
        "scan_type": "s3",
        "target": target,
        "requested_by": requested_by,
        "status": "completed",
        "finding_count": finding_count,
        "scan_run_id": scan_run_id,
    }


@celery_app.task(name="scan.gcp_security")
def gcp_security_scan_task(target: str, requested_by: str) -> dict:
    logger.info("running_gcp_security_scan", extra={"target": target, "requested_by": requested_by})
    findings = [
        _base_finding(
            scan_type="gcp_security",
            target=target,
            requested_by=requested_by,
            severity="high",
            title="Google Cloud IAM posture review required",
            description="The GCP project should be reviewed for broad IAM grants and exposed storage.",
            resource=target,
            category="cloud_posture",
            recommendation="Review primitive roles, tighten bucket IAM, and enable Security Command Center.",
            compliance_mapping=["CIS Google Cloud 1.0", "NIST CSF PR.AC"],
            metadata={"scanner_status": "simulated"},
        )
    ]
    finding_count = _persist_findings(findings)
    scan_run_id = _persist_scan_run(
        scan_type="gcp_security",
        target=target,
        requested_by=requested_by,
        finding_count=finding_count,
    )
    return {
        "scan_type": "gcp_security",
        "target": target,
        "requested_by": requested_by,
        "status": "completed",
        "finding_count": finding_count,
        "scan_run_id": scan_run_id,
    }


@celery_app.task(name="scan.trufflehog")
def trufflehog_scan_task(target: str, requested_by: str) -> dict:
    logger.info("running_trufflehog_scan", extra={"target": target, "requested_by": requested_by})
    findings = [
        _base_finding(
            scan_type="trufflehog",
            target=target,
            requested_by=requested_by,
            severity="high",
            title="Repository secret scan requires remediation",
            description="The repository target should be scanned for exposed credentials and tokens.",
            resource=target,
            category="secret_exposure",
            recommendation="Rotate exposed secrets, purge them from history, and enforce secret scanning in CI.",
            compliance_mapping=["ISO 27001 A.8.12", "NIST CSF PR.AC"],
            metadata={"scanner_status": "simulated"},
        )
    ]
    finding_count = _persist_findings(findings)
    scan_run_id = _persist_scan_run(
        scan_type="trufflehog",
        target=target,
        requested_by=requested_by,
        finding_count=finding_count,
    )
    return {
        "scan_type": "trufflehog",
        "target": target,
        "requested_by": requested_by,
        "status": "completed",
        "finding_count": finding_count,
        "scan_run_id": scan_run_id,
    }


@celery_app.task(name="scan.zap")
def zap_scan_task(target: str, requested_by: str) -> dict:
    logger.info("running_zap_scan", extra={"target": target, "requested_by": requested_by})
    findings = [
        _base_finding(
            scan_type="zap",
            target=target,
            requested_by=requested_by,
            severity="medium",
            title="Web application dynamic scan queued",
            description="The web target should be reviewed for OWASP baseline issues.",
            resource=target,
            category="application_security",
            recommendation="Run an authenticated ZAP baseline scan and remediate confirmed OWASP findings.",
            compliance_mapping=["OWASP ASVS", "PCI DSS 6.2"],
            metadata={"scanner_status": "simulated"},
        )
    ]
    finding_count = _persist_findings(findings)
    scan_run_id = _persist_scan_run(
        scan_type="zap",
        target=target,
        requested_by=requested_by,
        finding_count=finding_count,
    )
    return {
        "scan_type": "zap",
        "target": target,
        "requested_by": requested_by,
        "status": "completed",
        "finding_count": finding_count,
        "scan_run_id": scan_run_id,
    }
