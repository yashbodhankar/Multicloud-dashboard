from datetime import datetime, timezone
from typing import Any

from app.application.dto.user_dto import Subscription, UserPreferences, UserProfileResponse

SUPPORTED_CLOUDS = {"aws", "gcp", "google_cloud"}
SUPPORTED_PLANS = {"starter", "team", "business", "enterprise"}


def mask_secret(value: str | None) -> str | None:
    if not value:
        return None
    if len(value) <= 8:
        return "****"
    return f"{value[:4]}****{value[-4:]}"


def normalize_clouds(values: list[str] | None) -> list[str]:
    clouds = []
    for value in values or ["aws"]:
        normalized = value.strip().lower()
        if normalized == "google":
            normalized = "gcp"
        if normalized in SUPPORTED_CLOUDS:
            clouds.append("gcp" if normalized == "google_cloud" else normalized)
    return sorted(set(clouds)) or ["aws"]


def normalize_subscription_plan(value: str | None) -> str:
    plan = (value or "starter").strip().lower()
    return plan if plan in SUPPORTED_PLANS else "starter"


def profile_from_doc(doc: dict[str, Any]) -> UserProfileResponse:
    created_at = doc.get("created_at") or datetime.now(timezone.utc)
    if isinstance(created_at, datetime):
        created_at_value = created_at.astimezone(timezone.utc).isoformat()
    else:
        created_at_value = str(created_at)

    preferences = doc.get("preferences", {})
    subscription = doc.get("subscription", {})
    return UserProfileResponse(
        username=doc["username"],
        email=doc.get("email", f"{doc['username']}@cloudshield.local"),
        full_name=doc.get("full_name", doc["username"].title()),
        role=doc.get("role", "viewer"),
        preferences=UserPreferences(
            preferred_clouds=normalize_clouds(preferences.get("preferred_clouds")),
            cloud_api_key_masked=preferences.get("cloud_api_key_masked"),
        ),
        subscription=Subscription(
            plan=normalize_subscription_plan(subscription.get("plan")),
            status=subscription.get("status", "active"),
            seats=subscription.get("seats", 1),
            billing_cycle=subscription.get("billing_cycle", "monthly"),
        ),
        created_at=created_at_value,
    )


def demo_profile(username: str, role: str) -> dict[str, Any]:
    return {
        "username": username,
        "email": f"{username}@cloudshield.local",
        "full_name": username.title(),
        "role": role,
        "preferences": {
            "preferred_clouds": ["aws", "gcp"],
            "cloud_api_key_masked": None,
        },
        "subscription": {
            "plan": "enterprise" if role == "admin" else "starter",
            "status": "active",
            "seats": 3 if role == "admin" else 1,
            "billing_cycle": "monthly",
        },
        "created_at": datetime.now(timezone.utc),
    }
