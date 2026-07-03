from app.database.collections import AUTH_TOKENS
from app.repositories.base_repository import BaseMongoRepository


class AuthTokensRepository(BaseMongoRepository):
    collection_name = AUTH_TOKENS

    async def get_by_hash(self, token_hash: str) -> dict | None:
        from app.utils.mongo import serialize_document

        document = await self.collection.find_one({"token_hash": token_hash})
        return serialize_document(document)

    async def revoke_token(self, token_hash: str) -> dict | None:
        return await self.update_first({"token_hash": token_hash}, {"revoked": True})

    async def revoke_by_user(self, user_id: str) -> int:
        from app.utils.mongo import parse_object_id

        result = await self.collection.update_many(
            {"user_id": parse_object_id(user_id), "revoked": False},
            {"$set": {"revoked": True}},
        )
        return result.modified_count

    async def update_first(self, filters: dict, updates: dict) -> dict | None:
        from datetime import datetime, timezone

        updates["updated_at"] = datetime.now(timezone.utc)
        await self.collection.update_one(filters, {"$set": updates})
        document = await self.collection.find_one(filters)
        from app.utils.mongo import serialize_document

        return serialize_document(document)
