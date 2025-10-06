import respx
import httpx
import pytest
from src.mcp_pje.pje.client import PJeClient
from src.mcp_pje.config import Settings

@pytest.fixture
def settings() -> Settings:
    return Settings(PJE_BASE_URL="https://example.com", PJE_CPF="1", PJE_SENHA="2", CACHE_BACKEND="disk")

@respx.mock
@pytest.mark.asyncio
async def test_consultar_processo_ok(settings: Settings):
    c = PJeClient(settings)
    try:
        route = respx.get("https://example.com/api/v1/processo/123").mock(
            return_value=httpx.Response(200, json={"sucesso": True, "processo": {"dadosBasicos": {"numero": "123"}}})
        )
        data = await c.consultar_processo("123")
        assert route.called
        assert data["sucesso"] is True
    finally:
        await c.aclose()

@respx.mock
@pytest.mark.asyncio
async def test_listar_documentos_ids_ok(settings: Settings):
    c = PJeClient(settings)
    try:
        route = respx.get("https://example.com/api/v1/processo/123/documentos/ids").mock(
            return_value=httpx.Response(200, json={"documentos": [{"idDocumento": "abc"}]})
        )
        data = await c.lista_ids_documentos("123")
        assert route.called
        assert "documentos" in data
    finally:
        await c.aclose()
