from datetime import datetime, timezone

from motor.motor_asyncio import AsyncIOMotorCollection

from app.database.mongo import get_mongo_client
from app.utils.mongo import parse_object_id, serialize_document


class BaseMongoRepository:
    collection_name: str

    @property
    def collection(self) -> AsyncIOMotorCollection:
        database = get_mongo_client().get_default_database()
        return database[self.collection_name]

    async def create(self, payload: dict) -> dict:
        now = datetime.now(timezone.utc)
        payload.setdefault("created_at", now)
        payload.setdefault("updated_at", now)
        result = await self.collection.insert_one(payload)
        document = await self.collection.find_one({"_id": result.inserted_id})
        return serialize_document(document) or {}

    async def get_by_id(self, document_id: str) -> dict | None:
        document = await self.collection.find_one({"_id": parse_object_id(document_id)})
        return serialize_document(document)

    async def list(self, filters: dict | None = None, limit: int = 100, skip: int = 0) -> list[dict]:
        cursor = self.collection.find(filters or {}).skip(skip).limit(limit)
        documents = await cursor.to_list(length=limit)
        return [serialize_document(item) for item in documents if item]

    async def update_by_id(self, document_id: str, updates: dict) -> dict | None:
        updates["updated_at"] = datetime.now(timezone.utc)
        await self.collection.update_one(
            {"_id": parse_object_id(document_id)},
            {"$set": updates},
        )
        return await self.get_by_id(document_id)

    async def delete_by_id(self, document_id: str) -> bool:
        result = await self.collection.delete_one({"_id": parse_object_id(document_id)})
        return result.deleted_count == 1
