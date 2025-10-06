import respx
import httpx
import pytest
from src.mcp_pje.pje.client import PJeClient
from src.mcp_pje.config import Settings
from src.mcp_pje.pje.exceptions import PJeAuthError, PJeRateLimited

@pytest.fixture
def settings():
    return Settings(PJE_BASE_URL="https://example.com", PJE_CPF="1", PJE_SENHA="2", CACHE_BACKEND="disk")

@respx.mock
@pytest.mark.asyncio
async def test_http_401_maps_to_auth_error(settings):
    c = PJeClient(settings)
    try:
        respx.get("https://example.com/api/v1/processo/123").mock(
            return_value=httpx.Response(401, json={"sucesso": False, "erro": "AUTENTICACAO_INVALIDA"})
        )
        with pytest.raises(PJeAuthError):
            await c.consultar_processo("123")
    finally:
        await c.aclose()

@respx.mock
@pytest.mark.asyncio
async def test_http_429_maps_to_rate_limited(settings):
    c = PJeClient(settings)
    try:
        respx.get("https://example.com/api/v1/processo/123").mock(
            return_value=httpx.Response(429, json={"sucesso": False, "erro": "RATE_LIMIT"})
        )
        with pytest.raises(PJeRateLimited):
            await c.consultar_processo("123")
    finally:
        await c.aclose()
