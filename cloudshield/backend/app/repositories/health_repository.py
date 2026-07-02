from app.database.mongo import ping_mongo
from app.database.redis import ping_redis


class HealthRepository:
    async def probe_dependencies(self) -> dict[str, bool]:
        mongo_ok = await ping_mongo()
        redis_ok = await ping_redis()
        return {
            "api": True,
            "mongo": mongo_ok,
            "redis": redis_ok,
        }
