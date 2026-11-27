import pytest

from mcp_pje.config import Settings
from mcp_pje.pje.cache import AsyncCache

@pytest.mark.asyncio
async def test_disk_cache_guarda_e_devolve(tmp_path):
    cache = AsyncCache(Settings(CACHE_BACKEND="disk", CACHE_DIR=str(tmp_path / "cache")))
    await cache.startup()
    chamadas = []

    async def _fetch():
        chamadas.append(1)
        return {"numero": "123"}

    assert await cache.cached("k", _fetch) == {"numero": "123"}
    assert await cache.cached("k", _fetch) == {"numero": "123"}
    assert len(chamadas) == 1

@pytest.mark.asyncio
async def test_redis_fora_do_ar_nao_derruba_a_consulta():
    # porta sem servidor: o cache falha e a consulta segue direto para a API
    cache = AsyncCache(Settings(CACHE_BACKEND="redis", REDIS_URL="redis://127.0.0.1:1/0"))
    await cache.startup()

    async def _fetch():
        return {"numero": "123"}

    assert await cache.cached("k", _fetch) == {"numero": "123"}
