from __future__ import annotations
import json
from pathlib import Path
from typing import Any, Callable, Awaitable
from mcp_pje.config import Settings
from mcp_pje.utils.logging import get_logger

try:
    import redis.asyncio as redis
except Exception:  # pragma: no cover
    redis = None  # type: ignore

from diskcache import Cache  # type: ignore

log = get_logger(__name__)

class AsyncCache:
    """Cache opcional: se o backend falhar, a consulta segue direto para o PJe."""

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
            # caminho absoluto: o cliente MCP pode iniciar o servidor num diretório sem escrita
            self._disk = Cache(str(Path(self.settings.CACHE_DIR).expanduser()))

    async def get(self, key: str) -> Any | None:
        try:
            if self._redis is not None:
                raw = await self._redis.get(key)
                return json.loads(raw) if raw is not None else None
            # Cache vazio do diskcache é falsy (tem __len__): comparar com None
            return self._disk.get(key) if self._disk is not None else None
        except Exception as e:
            log.warning("cache.get_failed", backend=self.kind, error=str(e))
            return None

    async def set(self, key: str, value: Any, ttl: int | None = None) -> None:
        ttl = ttl or self.settings.CACHE_TTL_SECONDS
        try:
            if self._redis is not None:
                # o Redis só guarda texto/bytes: o JSON da API é serializado
                await self._redis.set(key, json.dumps(value, ensure_ascii=False), ex=ttl)
            elif self._disk is not None:
                self._disk.set(key, value, expire=ttl)
        except Exception as e:
            log.warning("cache.set_failed", backend=self.kind, error=str(e))

    async def cached(self, key: str, func: Callable[[], Awaitable[Any]], ttl: int | None = None):
        val = await self.get(key)
        if val is not None:
            return val
        val = await func()
        await self.set(key, val, ttl=ttl)
        return val
