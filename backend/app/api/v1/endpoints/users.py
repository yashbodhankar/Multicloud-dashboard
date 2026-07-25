from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status

from app.api.deps import CurrentUser, require_roles
from app.api.v1.endpoints.user_helpers import (
    mask_secret,
    normalize_clouds,
    normalize_subscription_plan,
    profile_from_doc,
)
from app.application.dto.user_dto import (
    SubscriptionUpdateRequest,
    UserProfileResponse,
    UserProfileUpdateRequest,
)
from app.core.security import encrypt_secret
from app.infrastructure.db.mongo import get_database

router = APIRouter()


async def _get_or_create_user_doc(user: CurrentUser) -> dict:
    users = get_database()["users"]
    doc = await users.find_one({"username": user.user_id})
    if doc is not None:
        return doc

    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User profile not found")


@router.get("/me", response_model=UserProfileResponse)
async def get_profile(
    user: CurrentUser = Depends(require_roles("admin", "analyst", "viewer")),
):
    doc = await _get_or_create_user_doc(user)
    return profile_from_doc(doc)


@router.patch("/me", response_model=UserProfileResponse)
async def update_profile(
    payload: UserProfileUpdateRequest,
    user: CurrentUser = Depends(require_roles("admin", "analyst", "viewer")),
):
    await _get_or_create_user_doc(user)
    update: dict = {"updated_at": datetime.now(timezone.utc)}
    if payload.email is not None:
        update["email"] = payload.email.strip().lower()
    if payload.full_name is not None:
        update["full_name"] = payload.full_name.strip()
    if payload.preferred_clouds is not None:
        update["preferences.preferred_clouds"] = normalize_clouds(payload.preferred_clouds)
    if payload.cloud_api_key is not None and payload.cloud_api_key.strip():
        update["preferences.cloud_api_key_masked"] = mask_secret(payload.cloud_api_key)
        update["preferences.cloud_api_key_encrypted"] = encrypt_secret(payload.cloud_api_key)

    users = get_database()["users"]
    await users.update_one({"username": user.user_id}, {"$set": update})
    doc = await users.find_one({"username": user.user_id})
    return profile_from_doc(doc)


@router.patch("/me/subscription", response_model=UserProfileResponse)
async def update_subscription(
    payload: SubscriptionUpdateRequest,
    user: CurrentUser = Depends(require_roles("admin", "analyst")),
):
    await _get_or_create_user_doc(user)
    users = get_database()["users"]
    await users.update_one(
        {"username": user.user_id},
        {
            "$set": {
                "subscription.plan": normalize_subscription_plan(payload.plan),
                "subscription.status": "active",
                "subscription.seats": payload.seats,
                "subscription.billing_cycle": payload.billing_cycle,
                "updated_at": datetime.now(timezone.utc),
            }
        },
    )
    doc = await users.find_one({"username": user.user_id})
    return profile_from_doc(doc)
