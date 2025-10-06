from __future__ import annotations
from typing import Any, Callable, Awaitable
from mcp_pje.config import Settings

try:
    import redis.asyncio as redis
except Exception:  # pragma: no cover
    redis = None  # type: ignore

from diskcache import Cache  # type: ignore

class AsyncCache:
    def __init__(self, settings: Settings):
        self.settings = settings
        self.kind = settings.CACHE_BACKEND.lower()
        self._redis = None
        self._disk = None

    async def startup(self) -> None:
        if self.kind == "redis":
            assert redis is not None, "redis package not available"
            self._redis = redis.from_url(self.settings.REDIS_URL, decode_responses=True)
        else:
            self._disk = Cache(".cache")

    async def get(self, key: str) -> Any | None:
        if self._redis:
            return await self._redis.get(key)
        return self._disk.get(key) if self._disk else None

    async def set(self, key: str, value: Any, ttl: int | None = None) -> None:
        ttl = ttl or self.settings.CACHE_TTL_SECONDS
        if self._redis:
            await self._redis.set(key, value, ex=ttl)
        elif self._disk:
            self._disk.set(key, value, expire=ttl)

    async def cached(self, key: str, func: Callable[[], Awaitable[Any]], ttl: int | None = None):
        val = await self.get(key)
        if val is not None:
            return val
        val = await func()
        await self.set(key, val, ttl=ttl)
        return val
