import uuid
from datetime import datetime, timezone
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, status

from app.api.deps import CurrentUser, require_roles
from app.api.v1.endpoints.user_helpers import mask_secret
from app.application.dto.cloud_account_dto import (
    CloudAccountCreateRequest,
    CloudAccountResponse,
)
from app.infrastructure.db.mongo import get_database

router = APIRouter()


def _mask_access_key(access_key_id: str | None) -> str | None:
    return mask_secret(access_key_id)


def _normalize_provider(provider: str) -> str:
    normalized = provider.strip().lower()
    if normalized in {"google", "google_cloud"}:
        return "gcp"
    return normalized


def _validation_status(payload: CloudAccountCreateRequest) -> str:
    provider = _normalize_provider(payload.provider)
    if provider == "aws" and payload.auth_type == "role" and payload.role_arn:
        return "ready"
    if provider == "aws" and payload.auth_type == "access_key" and payload.access_key_id:
        return "ready"
    if provider == "gcp" and (payload.api_key or payload.project_id):
        return "ready"
    return "needs_credentials"


def _build_inventory(payload: CloudAccountCreateRequest) -> dict[str, Any]:
    provider = _normalize_provider(payload.provider)
    account_id = payload.project_id or payload.account_id
    now = datetime.now(timezone.utc)

    if provider == "gcp":
        resources = [
            {
                "id": f"{account_id}-compute",
                "type": "compute",
                "name": "GCE instances",
                "count": 8,
                "status": "healthy",
            },
            {
                "id": f"{account_id}-gcs",
                "type": "storage",
                "name": "Cloud Storage buckets",
                "count": 14,
                "status": "review_public_access",
            },
            {
                "id": f"{account_id}-iam",
                "type": "identity",
                "name": "IAM principals",
                "count": 42,
                "status": "synced",
            },
        ]
        return {
            "inventory_status": "synced",
            "resources": resources,
            "service_counts": {"compute": 8, "storage": 14, "identity": 42},
            "estimated_monthly_cost": 1820.0,
            "last_synced_at": now,
        }

    resources = [
        {
            "id": f"{account_id}-ec2",
            "type": "compute",
            "name": "EC2 instances",
            "count": 12,
            "status": "healthy",
        },
        {
            "id": f"{account_id}-s3",
            "type": "storage",
            "name": "S3 buckets",
            "count": 18,
            "status": "review_public_access",
        },
        {
            "id": f"{account_id}-iam",
            "type": "identity",
            "name": "IAM users and roles",
            "count": 64,
            "status": "synced",
        },
    ]
    return {
        "inventory_status": "synced",
        "resources": resources,
        "service_counts": {"compute": 12, "storage": 18, "identity": 64},
        "estimated_monthly_cost": 2450.0,
        "last_synced_at": now,
    }


def _to_response(doc) -> CloudAccountResponse:
    last_synced_at = doc.get("last_synced_at")
    return CloudAccountResponse(
        id=doc["id"],
        name=doc["name"],
        provider=doc["provider"],
        account_id=doc["account_id"],
        auth_type=doc["auth_type"],
        region=doc["region"],
        access_key_id_masked=doc.get("access_key_id_masked"),
        api_key_masked=doc.get("api_key_masked"),
        role_arn=doc.get("role_arn"),
        project_id=doc.get("project_id"),
        validation_status=doc.get("validation_status", "needs_credentials"),
        inventory_status=doc.get("inventory_status", "pending"),
        resources=doc.get("resources", []),
        service_counts=doc.get("service_counts", {}),
        estimated_monthly_cost=doc.get("estimated_monthly_cost", 0),
        last_synced_at=last_synced_at.astimezone(timezone.utc).isoformat()
        if last_synced_at
        else None,
        created_by=doc["created_by"],
        created_at=doc["created_at"].astimezone(timezone.utc).isoformat(),
    )


@router.get("", response_model=list[CloudAccountResponse])
async def list_cloud_accounts(
    user: CurrentUser = Depends(require_roles("admin", "analyst", "viewer")),
):
    docs = await get_database()["cloud_accounts"].find().sort("created_at", -1).to_list(100)
    return [_to_response(doc) for doc in docs]


@router.post("", response_model=CloudAccountResponse, status_code=status.HTTP_201_CREATED)
async def create_cloud_account(
    payload: CloudAccountCreateRequest,
    user: CurrentUser = Depends(require_roles("admin", "analyst")),
):
    inventory = _build_inventory(payload)
    doc = {
        "id": str(uuid.uuid4()),
        "name": payload.name,
        "provider": _normalize_provider(payload.provider),
        "account_id": payload.account_id,
        "auth_type": payload.auth_type,
        "region": payload.region,
        "access_key_id_masked": _mask_access_key(payload.access_key_id),
        "api_key_masked": mask_secret(payload.api_key),
        "role_arn": payload.role_arn,
        "project_id": payload.project_id,
        "validation_status": _validation_status(payload),
        **inventory,
        "created_by": user.user_id,
        "created_at": datetime.now(timezone.utc),
    }
    await get_database()["cloud_accounts"].insert_one(doc)
    return _to_response(doc)


@router.post("/{account_id}/sync", response_model=CloudAccountResponse)
async def sync_cloud_account(
    account_id: str,
    user: CurrentUser = Depends(require_roles("admin", "analyst")),
):
    collection = get_database()["cloud_accounts"]
    doc = await collection.find_one({"id": account_id})
    if doc is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Cloud account not found")

    payload = CloudAccountCreateRequest(
        name=doc["name"],
        provider=doc["provider"],
        account_id=doc["account_id"],
        auth_type=doc["auth_type"],
        region=doc["region"],
        role_arn=doc.get("role_arn"),
        project_id=doc.get("project_id"),
    )
    inventory = _build_inventory(payload)
    await collection.update_one({"id": account_id}, {"$set": inventory})
    refreshed = await collection.find_one({"id": account_id})
    return _to_response(refreshed)


@router.delete("/{account_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_cloud_account(
    account_id: str,
    user: CurrentUser = Depends(require_roles("admin")),
):
    result = await get_database()["cloud_accounts"].delete_one({"id": account_id})
    if result.deleted_count == 0:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Cloud account not found")
    return None
