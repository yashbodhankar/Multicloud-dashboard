import json
from datetime import datetime, timezone
from typing import Any

import boto3
from botocore.config import Config
from botocore.exceptions import BotoCoreError, ClientError
from google.auth.exceptions import GoogleAuthError
from google.auth.transport.requests import Request
from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

from app.core.security import decrypt_secret

AWS_CLIENT_CONFIG = Config(
    connect_timeout=5,
    read_timeout=10,
    retries={"max_attempts": 2, "mode": "standard"},
)


class CloudInventoryError(RuntimeError):
    pass


def _aws_client(session: boto3.Session, service_name: str):
    return session.client(service_name, config=AWS_CLIENT_CONFIG)


def _client_error_message(provider: str, action: str, exc: Exception) -> str:
    if isinstance(exc, ClientError):
        error = exc.response.get("Error", {})
        code = error.get("Code", "ClientError")
        message = error.get("Message", str(exc))
        return f"{provider} {action} failed ({code}): {message}"
    return f"{provider} {action} failed: {exc}"


def _aws_session(doc: dict[str, Any]) -> boto3.Session:
    region = doc.get("region") or "us-east-1"
    auth_type = doc.get("auth_type")

    if auth_type == "access_key":
        access_key_id = decrypt_secret(doc.get("access_key_id_encrypted"))
        secret_access_key = decrypt_secret(doc.get("secret_access_key_encrypted"))
        if not access_key_id or not secret_access_key:
            raise CloudInventoryError("AWS access key credentials are incomplete")
        return boto3.Session(
            aws_access_key_id=access_key_id,
            aws_secret_access_key=secret_access_key,
            region_name=region,
        )

    if auth_type == "role":
        role_arn = doc.get("role_arn")
        if not role_arn:
            raise CloudInventoryError("AWS role ARN is required")
        base_session = boto3.Session(region_name=region)
        sts = _aws_client(base_session, "sts")
        assumed = sts.assume_role(
            RoleArn=role_arn,
            RoleSessionName="CloudShieldInventory",
        )
        credentials = assumed["Credentials"]
        return boto3.Session(
            aws_access_key_id=credentials["AccessKeyId"],
            aws_secret_access_key=credentials["SecretAccessKey"],
            aws_session_token=credentials["SessionToken"],
            region_name=region,
        )

    raise CloudInventoryError("Unsupported AWS authentication type")


def _count_aws_ec2_instances(session: boto3.Session) -> int:
    ec2 = _aws_client(session, "ec2")
    count = 0
    for page in ec2.get_paginator("describe_instances").paginate():
        for reservation in page.get("Reservations", []):
            count += len(reservation.get("Instances", []))
    return count


def _count_aws_s3_buckets(session: boto3.Session) -> int:
    s3 = _aws_client(session, "s3")
    return len(s3.list_buckets().get("Buckets", []))


def _count_aws_identity_resources(session: boto3.Session) -> int:
    iam = _aws_client(session, "iam")
    users = sum(len(page.get("Users", [])) for page in iam.get_paginator("list_users").paginate())
    roles = sum(len(page.get("Roles", [])) for page in iam.get_paginator("list_roles").paginate())
    return users + roles


def sync_aws_inventory(doc: dict[str, Any]) -> dict[str, Any]:
    try:
        session = _aws_session(doc)
        sts = _aws_client(session, "sts")
        identity = sts.get_caller_identity()
        account_id = identity.get("Account", doc["account_id"])
        compute_count = _count_aws_ec2_instances(session)
        storage_count = _count_aws_s3_buckets(session)
        identity_count = _count_aws_identity_resources(session)
    except (BotoCoreError, ClientError) as exc:
        raise CloudInventoryError(_client_error_message("AWS", "inventory sync", exc)) from exc

    resources = [
        {
            "id": f"{account_id}-ec2",
            "type": "compute",
            "name": "EC2 instances",
            "count": compute_count,
            "status": "synced",
        },
        {
            "id": f"{account_id}-s3",
            "type": "storage",
            "name": "S3 buckets",
            "count": storage_count,
            "status": "synced",
        },
        {
            "id": f"{account_id}-iam",
            "type": "identity",
            "name": "IAM users and roles",
            "count": identity_count,
            "status": "synced",
        },
    ]
    return {
        "account_id": account_id,
        "inventory_status": "synced",
        "resources": resources,
        "service_counts": {
            "compute": compute_count,
            "storage": storage_count,
            "identity": identity_count,
        },
        "estimated_monthly_cost": 0,
        "last_synced_at": datetime.now(timezone.utc),
        "inventory_error": None,
    }


def _gcp_credentials(doc: dict[str, Any]):
    raw_json = decrypt_secret(doc.get("service_account_json_encrypted"))
    if not raw_json:
        raise CloudInventoryError("Google Cloud service account JSON is required")
    try:
        info = json.loads(raw_json)
    except json.JSONDecodeError as exc:
        raise CloudInventoryError("Google Cloud credentials must be service account JSON") from exc

    return service_account.Credentials.from_service_account_info(
        info,
        scopes=["https://www.googleapis.com/auth/cloud-platform.read-only"],
    )


def validate_cloud_credentials(doc: dict[str, Any]) -> dict[str, Any]:
    provider = doc.get("provider")
    if provider == "aws":
        try:
            session = _aws_session(doc)
            identity = _aws_client(session, "sts").get_caller_identity()
        except (BotoCoreError, ClientError) as exc:
            raise CloudInventoryError(_client_error_message("AWS", "credential validation", exc)) from exc

        account_id = identity.get("Account")
        requested_account_id = doc.get("account_id")
        if account_id and requested_account_id and account_id != requested_account_id:
            raise CloudInventoryError(
                f"AWS credentials belong to account {account_id}, not {requested_account_id}"
            )
        return {
            "account_id": account_id or requested_account_id,
            "validation_status": "validated",
            "validated_at": datetime.now(timezone.utc),
            "validation_error": None,
        }

    if provider == "gcp":
        project_id = doc.get("project_id") or doc.get("account_id")
        try:
            credentials = _gcp_credentials(doc)
            if credentials.project_id and credentials.project_id != project_id:
                raise CloudInventoryError(
                    f"Google Cloud service account belongs to project {credentials.project_id}, not {project_id}"
                )
            credentials.refresh(Request())
        except CloudInventoryError:
            raise
        except (GoogleAuthError, ValueError) as exc:
            raise CloudInventoryError(f"Google Cloud credential validation failed: {exc}") from exc

        return {
            "validation_status": "validated",
            "validated_at": datetime.now(timezone.utc),
            "validation_error": None,
        }

    raise CloudInventoryError(f"Unsupported cloud provider: {provider}")


def _count_gcp_compute_instances(credentials, project_id: str) -> int:
    compute = build("compute", "v1", credentials=credentials, cache_discovery=False)
    response = compute.instances().aggregatedList(project=project_id).execute()
    return sum(len(zone.get("instances", [])) for zone in response.get("items", {}).values())


def _count_gcp_storage_buckets(credentials, project_id: str) -> int:
    storage = build("storage", "v1", credentials=credentials, cache_discovery=False)
    response = storage.buckets().list(project=project_id).execute()
    return len(response.get("items", []))


def _count_gcp_iam_members(credentials, project_id: str) -> int:
    crm = build("cloudresourcemanager", "v1", credentials=credentials, cache_discovery=False)
    policy = crm.projects().getIamPolicy(resource=project_id, body={}).execute()
    members: set[str] = set()
    for binding in policy.get("bindings", []):
        members.update(binding.get("members", []))
    return len(members)


def sync_gcp_inventory(doc: dict[str, Any]) -> dict[str, Any]:
    project_id = doc.get("project_id") or doc.get("account_id")
    if not project_id:
        raise CloudInventoryError("Google Cloud project ID is required")

    try:
        credentials = _gcp_credentials(doc)
        compute_count = _count_gcp_compute_instances(credentials, project_id)
        storage_count = _count_gcp_storage_buckets(credentials, project_id)
        identity_count = _count_gcp_iam_members(credentials, project_id)
    except (HttpError, ValueError) as exc:
        raise CloudInventoryError(f"Google Cloud inventory sync failed: {exc}") from exc

    resources = [
        {
            "id": f"{project_id}-compute",
            "type": "compute",
            "name": "Compute Engine instances",
            "count": compute_count,
            "status": "synced",
        },
        {
            "id": f"{project_id}-storage",
            "type": "storage",
            "name": "Cloud Storage buckets",
            "count": storage_count,
            "status": "synced",
        },
        {
            "id": f"{project_id}-iam",
            "type": "identity",
            "name": "IAM members",
            "count": identity_count,
            "status": "synced",
        },
    ]
    return {
        "inventory_status": "synced",
        "resources": resources,
        "service_counts": {
            "compute": compute_count,
            "storage": storage_count,
            "identity": identity_count,
        },
        "estimated_monthly_cost": 0,
        "last_synced_at": datetime.now(timezone.utc),
        "inventory_error": None,
    }


def sync_cloud_inventory(doc: dict[str, Any]) -> dict[str, Any]:
    provider = doc.get("provider")
    if provider == "aws":
        return sync_aws_inventory(doc)
    if provider == "gcp":
        return sync_gcp_inventory(doc)
    raise CloudInventoryError(f"Unsupported cloud provider: {provider}")
