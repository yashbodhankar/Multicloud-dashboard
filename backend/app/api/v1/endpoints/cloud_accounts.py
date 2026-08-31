import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, status
from fastapi.concurrency import run_in_threadpool

from app.api.deps import CurrentUser, require_roles
from app.api.v1.endpoints.user_helpers import mask_secret
from app.application.dto.cloud_account_dto import (
    CloudAccountCreateRequest,
    CloudAccountResponse,
    CloudAccountStatusSummary,
    CloudStatusDashboard,
)
from app.core.security import encrypt_secret
from app.infrastructure.db.mongo import get_database
from app.infrastructure.services.cloud_inventory import (
    CloudInventoryError,
    sync_cloud_inventory,
    validate_cloud_credentials,
)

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
    if (
        provider == "aws"
        and payload.auth_type == "access_key"
        and payload.access_key_id
        and payload.secret_access_key
    ):
        return "ready"
    if provider == "gcp" and payload.auth_type == "service_account" and payload.project_id and payload.service_account_json:
        return "ready"
    return "needs_credentials"


def _validate_provider_auth(payload: CloudAccountCreateRequest) -> None:
    provider = _normalize_provider(payload.provider)
    if provider == "aws" and payload.auth_type not in {"access_key", "role"}:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="AWS accounts require access_key or role authentication",
        )
    if provider == "gcp" and payload.auth_type != "service_account":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Google Cloud accounts require service_account authentication",
        )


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
        validation_error=doc.get("validation_error"),
        inventory_status=doc.get("inventory_status", "pending"),
        inventory_error=doc.get("inventory_error"),
        resources=doc.get("resources", []),
        service_counts=doc.get("service_counts", {}),
        estimated_monthly_cost=doc.get("estimated_monthly_cost", 0),
        last_synced_at=last_synced_at.astimezone(timezone.utc).isoformat()
        if last_synced_at
        else None,
        created_by=doc["created_by"],
        created_at=doc["created_at"].astimezone(timezone.utc).isoformat(),
    )


def _encrypted_credentials(payload: CloudAccountCreateRequest) -> dict[str, str | None]:
    return {
        "access_key_id_encrypted": encrypt_secret(payload.access_key_id),
        "secret_access_key_encrypted": encrypt_secret(payload.secret_access_key),
        "api_key_encrypted": encrypt_secret(payload.api_key),
        "service_account_json_encrypted": encrypt_secret(payload.service_account_json),
    }


def _to_status_summary(doc) -> CloudAccountStatusSummary:
    """Convert a cloud account document to a status summary."""
    resources = doc.get("resources", [])
    resource_count = len(resources)
    service_counts = doc.get("service_counts", {})
    
    validation_status = doc.get("validation_status", "needs_credentials")
    inventory_status = doc.get("inventory_status", "pending")
    validation_error = doc.get("validation_error")
    inventory_error = doc.get("inventory_error")
    
    # Determine health status
    is_healthy = validation_status == "validated" and inventory_status == "synced" and not inventory_error
    
    # Create health message
    if validation_status == "needs_credentials":
        health_message = "Missing credentials"
    elif validation_status != "validated":
        health_message = f"Validation: {validation_status}"
    elif inventory_status == "syncing":
        health_message = "Syncing resources..."
    elif inventory_status == "failed":
        health_message = f"Sync failed: {inventory_error or 'Unknown error'}"
    elif is_healthy:
        health_message = "Operational"
    else:
        health_message = f"Status: {inventory_status}"
    
    last_synced_at = doc.get("last_synced_at")
    return CloudAccountStatusSummary(
        id=doc["id"],
        name=doc["name"],
        provider=doc["provider"],
        account_id=doc["account_id"],
        validation_status=validation_status,
        validation_error=validation_error,
        inventory_status=inventory_status,
        inventory_error=inventory_error,
        service_counts=service_counts,
        resource_count=resource_count,
        last_synced_at=last_synced_at.astimezone(timezone.utc).isoformat() if last_synced_at else None,
        is_healthy=is_healthy,
        health_message=health_message,
    )


@router.get("/status/dashboard", response_model=CloudStatusDashboard)
async def get_cloud_status_dashboard(
    user: CurrentUser = Depends(require_roles("admin", "analyst", "viewer")),
):
    """Get a dashboard summary of all cloud account statuses."""
    collection = get_database()["cloud_accounts"]
    docs = await collection.find().sort("created_at", -1).to_list(100)
    
    # Initialize counters
    total_accounts = len(docs)
    healthy_accounts = 0
    syncing_accounts = 0
    failed_accounts = 0
    needs_validation = 0
    total_resources = 0
    providers_summary: dict[str, dict[str, int]] = {}
    accounts_summary: list[CloudAccountStatusSummary] = []
    
    # Process each account
    for doc in docs:
        status_summary = _to_status_summary(doc)
        accounts_summary.append(status_summary)
        
        # Update counters based on status
        validation_status = doc.get("validation_status", "needs_credentials")
        inventory_status = doc.get("inventory_status", "pending")
        
        if validation_status == "needs_credentials":
            needs_validation += 1
        elif status_summary.is_healthy:
            healthy_accounts += 1
        elif inventory_status == "syncing":
            syncing_accounts += 1
        elif inventory_status == "failed":
            failed_accounts += 1
        
        # Count resources
        total_resources += status_summary.resource_count
        
        # Update provider summary
        provider = doc.get("provider", "unknown")
        if provider not in providers_summary:
            providers_summary[provider] = {"count": 0, "healthy": 0, "resources": 0}
        
        providers_summary[provider]["count"] += 1
        if status_summary.is_healthy:
            providers_summary[provider]["healthy"] += 1
        providers_summary[provider]["resources"] += status_summary.resource_count
    
    return CloudStatusDashboard(
        total_accounts=total_accounts,
        healthy_accounts=healthy_accounts,
        syncing_accounts=syncing_accounts,
        failed_accounts=failed_accounts,
        needs_validation=needs_validation,
        total_resources=total_resources,
        providers_summary=providers_summary,
        accounts=accounts_summary,
    )



async def _sync_cloud_inventory_background(account_id: str) -> None:
    collection = get_database()["cloud_accounts"]
    doc = await collection.find_one({"id": account_id})
    if doc is None:
        return

    await collection.update_one(
        {"id": account_id},
        {
            "$set": {
                "inventory_status": "syncing",
                "inventory_error": None,
                "last_synced_at": datetime.now(timezone.utc),
            }
        },
    )

    try:
        inventory = await run_in_threadpool(sync_cloud_inventory, doc)
    except CloudInventoryError as exc:
        await collection.update_one(
            {"id": account_id},
            {
                "$set": {
                    "inventory_status": "failed",
                    "inventory_error": str(exc),
                    "last_synced_at": datetime.now(timezone.utc),
                }
            },
        )
        return

    await collection.update_one({"id": account_id}, {"$set": inventory})


@router.get("", response_model=list[CloudAccountResponse])
async def list_cloud_accounts(
    user: CurrentUser = Depends(require_roles("admin", "analyst", "viewer")),
):
    docs = await get_database()["cloud_accounts"].find().sort("created_at", -1).to_list(100)
    return [_to_response(doc) for doc in docs]


@router.post("", response_model=CloudAccountResponse, status_code=status.HTTP_201_CREATED)
async def create_cloud_account(
    payload: CloudAccountCreateRequest,
    background_tasks: BackgroundTasks,
    user: CurrentUser = Depends(require_roles("admin", "analyst")),
):
    _validate_provider_auth(payload)
    if _validation_status(payload) != "ready":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Complete cloud credentials are required before connecting an account",
        )

    doc = {
        "id": str(uuid.uuid4()),
        "name": payload.name,
        "provider": _normalize_provider(payload.provider),
        "account_id": payload.account_id,
        "auth_type": payload.auth_type,
        "region": payload.region,
        "access_key_id_masked": _mask_access_key(payload.access_key_id),
        "api_key_masked": mask_secret(payload.api_key),
        **_encrypted_credentials(payload),
        "role_arn": payload.role_arn,
        "project_id": payload.project_id,
        "validation_status": _validation_status(payload),
        "inventory_status": "syncing",
        "resources": [],
        "service_counts": {},
        "estimated_monthly_cost": 0,
        "last_synced_at": None,
        "created_by": user.user_id,
        "created_at": datetime.now(timezone.utc),
    }
    try:
        doc.update(await run_in_threadpool(validate_cloud_credentials, doc))
    except CloudInventoryError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc

    await get_database()["cloud_accounts"].insert_one(doc)
    background_tasks.add_task(_sync_cloud_inventory_background, doc["id"])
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

    await collection.update_one(
        {"id": account_id},
        {
            "$set": {
                "inventory_status": "syncing",
                "inventory_error": None,
                "last_synced_at": datetime.now(timezone.utc),
            }
        },
    )
    try:
        inventory = await run_in_threadpool(sync_cloud_inventory, doc)
    except CloudInventoryError as exc:
        await collection.update_one(
            {"id": account_id},
            {
                "$set": {
                    "inventory_status": "failed",
                    "inventory_error": str(exc),
                    "last_synced_at": datetime.now(timezone.utc),
                }
            },
        )
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc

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
