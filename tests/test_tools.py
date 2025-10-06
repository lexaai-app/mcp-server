import respx
import httpx
import pytest

from src.mcp_pje.config import Settings
from src.mcp_pje.server import build_app

@pytest.mark.asyncio
@respx.mock
async def test_tool_consultar_processo_smoke():
    # mock endpoint
    respx.get("https://ex.com/api/v1/processos/00000000000000000000").mock(
        return_value=httpx.Response(200, json={"sucesso": True, "processo": {"numero": "..."}})
    )
    # configura env em runtime
    s = Settings(PJE_BASE_URL="https://ex.com", PJE_CPF="1", PJE_SENHA="2", CACHE_BACKEND="disk")
    # sob demanda: reconstruímos o app com esse Settings via monkeypatch simples
    # para manter simples no exemplo, chamamos build_app() e assumimos .env já setado.
    # em produção, prefira injetar settings por factory.

    app = await build_app()  # usa Settings() padrão; em projeto real, parametrizar build_app.
    # chama a tool via API do FastMCP
    tool = app.get_tool("consultar_processo_por_cnj")
    assert tool is not None
