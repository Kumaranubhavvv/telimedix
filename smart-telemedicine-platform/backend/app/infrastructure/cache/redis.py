# app/infrastructure/cache/redis.py
from collections.abc import AsyncGenerator

import redis.asyncio as aioredis

from app.core.config import settings

# Global async Redis pool/client created from REDIS_URL in config.py
redis_client = aioredis.from_url(
    settings.REDIS_URL,
    encoding="utf-8",
    decode_responses=True,
)


# FastAPI dependency that yields the shared async Redis client
async def get_redis() -> AsyncGenerator[aioredis.Redis, None]:
    yield redis_client


# Optional helper for closing Redis connection on app shutdown (in main.py lifespan)
async def close_redis() -> None:
    await redis_client.aclose()