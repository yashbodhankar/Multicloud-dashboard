from bson import ObjectId
import pytest

from app.repositories.auth_events_repository import AuthEventsRepository
from app.repositories.auth_tokens_repository import AuthTokensRepository
from app.repositories.users_repository import UsersRepository
from app.services.auth_service import AuthService
from app.services.password_service import PasswordService


class FakeUsersRepository(UsersRepository):
    def __init__(self) -> None:
        self.users: dict[str, dict] = {}

    async def get_by_email(self, email: str) -> dict | None:
        for user in self.users.values():
            if user["email"] == email.lower():
                return user
        return None

    async def get_by_verification_token_hash(self, token_hash: str) -> dict | None:
        for user in self.users.values():
            if user.get("email_verification_token_hash") == token_hash:
                return user
        return None

    async def get_by_password_reset_token_hash(self, token_hash: str) -> dict | None:
        for user in self.users.values():
            if user.get("password_reset_token_hash") == token_hash:
                return user
        return None

    async def create(self, payload: dict) -> dict:
        user_id = str(ObjectId())
        document = {"id": user_id, **payload}
        self.users[user_id] = document
        return document

    async def update_by_id(self, document_id: str, updates: dict) -> dict | None:
        if document_id not in self.users:
            return None
        self.users[document_id].update(updates)
        return self.users[document_id]

    async def get_by_id(self, document_id: str) -> dict | None:
        return self.users.get(document_id)


class FakeAuthTokensRepository(AuthTokensRepository):
    def __init__(self) -> None:
        self.tokens: dict[str, dict] = {}

    async def create(self, payload: dict) -> dict:
        token_id = str(ObjectId())
        document = {"id": token_id, **payload}
        self.tokens[payload["token_hash"]] = document
        return document

    async def get_by_hash(self, token_hash: str) -> dict | None:
        return self.tokens.get(token_hash)

    async def revoke_token(self, token_hash: str) -> dict | None:
        token = self.tokens.get(token_hash)
        if token is not None:
            token["revoked"] = True
        return token

    async def revoke_by_user(self, user_id: str) -> int:
        modified = 0
        for token in self.tokens.values():
            if str(token.get("user_id")) == user_id and not token.get("revoked"):
                token["revoked"] = True
                modified += 1
        return modified


class FakeAuthEventsRepository(AuthEventsRepository):
    def __init__(self) -> None:
        self.events: list[dict] = []

    async def create(self, payload: dict) -> dict:
        document = {"id": str(ObjectId()), **payload}
        self.events.append(document)
        return document


@pytest.fixture()
def auth_service() -> tuple[AuthService, FakeUsersRepository, FakeAuthTokensRepository, FakeAuthEventsRepository]:
    users = FakeUsersRepository()
    tokens = FakeAuthTokensRepository()
    events = FakeAuthEventsRepository()
    service = AuthService(
        users_repository=users,
        auth_tokens_repository=tokens,
        auth_events_repository=events,
        password_service=PasswordService(),
    )
    return service, users, tokens, events


@pytest.mark.asyncio
async def test_register_creates_verification_token(auth_service):
    service, users, _, events = auth_service
    result = await service.register("user@cloudshield.io", "User", "SuperSecurePassword123!")

    assert result["user"]["email"] == "user@cloudshield.io"
    assert result["verification_token"]
    assert users.users[result["user"]["id"]]["email_verified"] is False
    assert events.events[-1]["event_type"] == "register"


@pytest.mark.asyncio
async def test_login_and_refresh_rotate_refresh_token(auth_service):
    service, users, tokens, events = auth_service
    password_hash = service.password_service.hash_password("SuperSecurePassword123!")
    user_id = str(ObjectId())
    users.users[user_id] = {
        "id": user_id,
        "email": "analyst@cloudshield.io",
        "name": "Analyst",
        "role": "security_analyst",
        "status": "active",
        "password_hash": password_hash,
        "email_verified": True,
    }

    login_response = await service.login("analyst@cloudshield.io", "SuperSecurePassword123!")
    assert login_response.role == "security_analyst"
    old_refresh_token = login_response.refresh_token

    refreshed = await service.refresh(old_refresh_token)
    assert refreshed.role == "security_analyst"
    assert refreshed.refresh_token != old_refresh_token
    assert tokens.tokens[service.token_service.hash_token(old_refresh_token)]["revoked"] is True
    assert events.events[-1]["event_type"] == "refresh"


@pytest.mark.asyncio
async def test_email_verification_and_password_reset_flow(auth_service):
    service, users, _, _ = auth_service
    registration = await service.register("viewer@cloudshield.io", "Viewer", "SuperSecurePassword123!")
    await service.verify_email(registration["verification_token"])
    user = await users.get_by_email("viewer@cloudshield.io")
    assert user["email_verified"] is True

    reset_token = await service.request_password_reset("viewer@cloudshield.io")
    assert reset_token
    await service.confirm_password_reset(reset_token, "AnotherSecurePassword456!")
    login_response = await service.login("viewer@cloudshield.io", "AnotherSecurePassword456!")
    assert login_response.role == "viewer"


@pytest.mark.asyncio
async def test_refresh_token_reuse_revokes_user_tokens(auth_service):
    service, users, tokens, events = auth_service
    password_hash = service.password_service.hash_password("SuperSecurePassword123!")
    user_id = str(ObjectId())
    users.users[user_id] = {
        "id": user_id,
        "email": "admin@cloudshield.io",
        "name": "Admin",
        "role": "admin",
        "status": "active",
        "password_hash": password_hash,
        "email_verified": True,
    }

    login_response = await service.login("admin@cloudshield.io", "SuperSecurePassword123!")
    old_refresh_token = login_response.refresh_token
    refreshed = await service.refresh(old_refresh_token)

    with pytest.raises(ValueError, match="Invalid refresh token"):
        await service.refresh(old_refresh_token)

    assert tokens.tokens[service.token_service.hash_token(refreshed.refresh_token)]["revoked"] is True
    assert events.events[-1]["event_type"] == "refresh_reuse_detected"


def test_password_hashing_enforces_strength(auth_service):
    service, _, _, _ = auth_service

    with pytest.raises(ValueError, match="Password must be at least 12 characters"):
        service.password_service.hash_password("weak-password")
