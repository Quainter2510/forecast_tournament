import redis.asyncio as aioredis
from app.config import settings

_redis: aioredis.Redis | None = None


def get_redis() -> aioredis.Redis:
    global _redis
    if _redis is None:
        _redis = aioredis.from_url(settings.redis_url, decode_responses=True)
    return _redis


async def set_oauth_state(state: str, provider: str, ttl: int = 600) -> None:
    r = get_redis()
    await r.setex(f"oauth_state:{state}", ttl, provider)


async def consume_oauth_state(state: str) -> str | None:
    """Returns provider name and deletes the state (one-time use)."""
    r = get_redis()
    key = f"oauth_state:{state}"
    provider = await r.get(key)
    if provider:
        await r.delete(key)
    return provider


async def blacklist_refresh_token(token: str, ttl_seconds: int) -> None:
    r = get_redis()
    await r.setex(f"refresh_blacklist:{token}", ttl_seconds, "1")


async def is_refresh_token_blacklisted(token: str) -> bool:
    r = get_redis()
    return bool(await r.exists(f"refresh_blacklist:{token}"))


async def cache_leaderboard(data: str, ttl: int = 60) -> None:
    r = get_redis()
    await r.setex("leaderboard:main", ttl, data)


async def get_cached_leaderboard() -> str | None:
    r = get_redis()
    return await r.get("leaderboard:main")


async def invalidate_leaderboard() -> None:
    r = get_redis()
    await r.delete("leaderboard:main")
