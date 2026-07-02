import redis.asyncio as redis

from app.config.settings import settings

_redis_client: redis.Redis | None = None


def get_redis_client() -> redis.Redis:
    global _redis_client
    if _redis_client is None:
        _redis_client = redis.from_url(settings.redis_url, decode_responses=True)
    return _redis_client


async def ping_redis() -> bool:
    try:
        await get_redis_client().ping()
        return True
    except Exception:
        return False
