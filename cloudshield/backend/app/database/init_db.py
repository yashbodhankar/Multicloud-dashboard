from motor.motor_asyncio import AsyncIOMotorDatabase

from app.database.collections import COLLECTION_INDEXES, COLLECTION_VALIDATORS


async def ensure_collections(database: AsyncIOMotorDatabase) -> None:
    existing = set(await database.list_collection_names())
    for collection_name, validator in COLLECTION_VALIDATORS.items():
        if collection_name not in existing:
            await database.create_collection(collection_name, validator=validator)
        else:
            await database.command(
                {
                    "collMod": collection_name,
                    "validator": validator,
                    "validationLevel": "moderate",
                }
            )

    for collection_name, indexes in COLLECTION_INDEXES.items():
        if indexes:
            await database[collection_name].create_indexes(indexes)
