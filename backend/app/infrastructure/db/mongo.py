from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from pymongo import ASCENDING, DESCENDING

from app.core.config import settings

_client: AsyncIOMotorClient | None = None


def get_mongo_client() -> AsyncIOMotorClient:
    global _client
    if _client is None:
        _client = AsyncIOMotorClient(settings.mongodb_uri)
    return _client


def get_database() -> AsyncIOMotorDatabase:
    return get_mongo_client()[settings.mongodb_db]


async def create_indexes() -> None:
    db = get_database()
    await db["users"].create_index([("username", ASCENDING)], unique=True)
    await db["users"].create_index([("email", ASCENDING)], unique=True, sparse=True)
    await db["users"].create_index([("role", ASCENDING)])

    await db["cloud_accounts"].create_index([("id", ASCENDING)], unique=True)
    await db["cloud_accounts"].create_index([("provider", ASCENDING), ("account_id", ASCENDING)])
    await db["cloud_accounts"].create_index([("created_by", ASCENDING), ("created_at", DESCENDING)])

    await db["findings"].create_index([("id", ASCENDING)], unique=True)
    await db["findings"].create_index([("account_id", ASCENDING), ("created_at", DESCENDING)])
    await db["findings"].create_index(
        [("severity", ASCENDING), ("status", ASCENDING), ("created_at", DESCENDING)]
    )
    await db["findings"].create_index([("cloud_provider", ASCENDING), ("source", ASCENDING)])

    await db["scan_runs"].create_index([("id", ASCENDING)], unique=True)
    await db["scan_runs"].create_index([("status", ASCENDING), ("started_at", DESCENDING)])
    await db["scan_runs"].create_index([("requested_by", ASCENDING), ("started_at", DESCENDING)])


def close_mongo_client() -> None:
    global _client
    if _client is not None:
        _client.close()
        _client = None
