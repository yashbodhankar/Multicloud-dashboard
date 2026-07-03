from app.database.collections import AUTH_EVENTS
from app.repositories.base_repository import BaseMongoRepository


class AuthEventsRepository(BaseMongoRepository):
    collection_name = AUTH_EVENTS

    async def list_by_email(self, email: str, limit: int = 100) -> list[dict]:
        return await self.list(filters={"email": email.lower()}, limit=limit)
