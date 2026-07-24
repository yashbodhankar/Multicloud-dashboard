import uuid
from datetime import datetime, timezone
from typing import Any

from pymongo import MongoClient

from app.api.v1.endpoints.cloud_accounts import _build_inventory
from app.api.v1.endpoints.user_helpers import demo_profile
from app.application.dto.cloud_account_dto import CloudAccountCreateRequest
from app.core.config import settings
from app.domain.services.risk_engine import SEVERITY_WEIGHTS


def _finding(
    *,
    finding_id: str,
    cloud_provider: str,
    account_id: str,
    severity: str,
    title: str,
    description: str,
    source: str,
    resource: str,
    category: str,
    recommendation: str,
    compliance_mapping: list[str],
) -> dict[str, Any]:
    return {
        "id": finding_id,
        "cloud_provider": cloud_provider,
        "account_id": account_id,
        "severity": severity,
        "title": title,
        "description": description,
        "source": source,
        "resource": resource,
        "category": category,
        "recommendation": recommendation,
        "compliance_mapping": compliance_mapping,
        "status": "open",
        "remediation_state": "not_started",
        "risk_score": SEVERITY_WEIGHTS.get(severity, 1),
        "metadata": {"fixture": True},
        "created_at": datetime.now(timezone.utc),
    }


def _account(payload: CloudAccountCreateRequest, account_id: str) -> dict[str, Any]:
    inventory = _build_inventory(payload)
    return {
        "id": account_id,
        "name": payload.name,
        "provider": payload.provider,
        "account_id": payload.account_id,
        "auth_type": payload.auth_type,
        "region": payload.region,
        "access_key_id_masked": "AKIA****DEMO" if payload.provider == "aws" else None,
        "api_key_masked": "AIza****DEMO" if payload.provider == "gcp" else None,
        "role_arn": payload.role_arn,
        "project_id": payload.project_id,
        "validation_status": "ready",
        **inventory,
        "created_by": "admin",
        "created_at": datetime.now(timezone.utc),
    }


def seed_demo_data() -> dict[str, int]:
    aws_payload = CloudAccountCreateRequest(
        name="AWS Production",
        provider="aws",
        account_id="123456789012",
        auth_type="access_key",
        region="us-east-1",
        access_key_id="AKIADEMO",
    )
    gcp_payload = CloudAccountCreateRequest(
        name="Google Cloud Production",
        provider="gcp",
        account_id="gcp-billing-001",
        auth_type="api_key",
        region="us-central1",
        api_key="AIzaDemo",
        project_id="cloudshield-prod",
    )
    account_docs = [
        _account(aws_payload, "fixture-aws-prod"),
        _account(gcp_payload, "fixture-gcp-prod"),
    ]
    finding_docs = [
        _finding(
            finding_id="fixture-aws-s3-public",
            cloud_provider="aws",
            account_id="123456789012",
            severity="critical",
            title="S3 bucket allows public access",
            description="A production storage bucket should be reviewed for public ACL exposure.",
            source="s3",
            resource="prod-customer-exports",
            category="storage_security",
            recommendation="Block public access, remove public grants, and review bucket policy.",
            compliance_mapping=["CIS AWS Foundations 2.1.1", "PCI DSS 3.4"],
        ),
        _finding(
            finding_id="fixture-gcp-iam-broad",
            cloud_provider="gcp",
            account_id="cloudshield-prod",
            severity="high",
            title="Broad Google Cloud IAM primitive role assignment",
            description="A principal has broad primitive access in the production project.",
            source="gcp_security",
            resource="project/cloudshield-prod",
            category="cloud_posture",
            recommendation="Replace primitive roles with least-privilege predefined or custom roles.",
            compliance_mapping=["CIS Google Cloud 1.0", "NIST CSF PR.AC"],
        ),
    ]
    now = datetime.now(timezone.utc)
    scan_docs = [
        {
            "id": "fixture-scan-aws",
            "scan_type": "s3",
            "target": "123456789012",
            "requested_by": "admin",
            "status": "completed",
            "finding_count": 1,
            "started_at": now,
            "finished_at": now,
            "metadata": {"fixture": True},
        },
        {
            "id": "fixture-scan-gcp",
            "scan_type": "gcp_security",
            "target": "cloudshield-prod",
            "requested_by": "admin",
            "status": "completed",
            "finding_count": 1,
            "started_at": now,
            "finished_at": now,
            "metadata": {"fixture": True},
        },
    ]

    with MongoClient(settings.mongodb_uri) as client:
        db = client[settings.mongodb_db]
        profile = demo_profile("admin", "admin")
        db["users"].update_one({"username": "admin"}, {"$setOnInsert": profile}, upsert=True)
        for doc in account_docs:
            db["cloud_accounts"].update_one({"id": doc["id"]}, {"$set": doc}, upsert=True)
        for doc in finding_docs:
            db["findings"].update_one({"id": doc["id"]}, {"$set": doc}, upsert=True)
        for doc in scan_docs:
            db["scan_runs"].update_one({"id": doc["id"]}, {"$set": doc}, upsert=True)

    return {
        "users": 1,
        "cloud_accounts": len(account_docs),
        "findings": len(finding_docs),
        "scan_runs": len(scan_docs),
    }


def main() -> None:
    result = seed_demo_data()
    print(f"Seeded demo data: {result}")


if __name__ == "__main__":
    main()
