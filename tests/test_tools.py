import json
import os
import subprocess
import sys

import respx
import httpx
import pytest
from mcp.shared.memory import create_connected_server_and_client_session

from mcp_pje.config import Settings
from mcp_pje.server import build_app

CNJ = "0000000-00.0000.0.00.0000"
CNJ_DIGITOS = "00000000000000000000"

FERRAMENTAS = {
    "consultar_processo_por_cnj",
    "consultar_capa_por_cnj",
    "consultar_peticao_inicial_por_cnj",
    "listar_documentos",
    "baixar_documento",
    "buscar_processos_avancado",
}

@pytest.fixture
def settings(tmp_path) -> Settings:
    return Settings(
        PJE_BASE_URL="https://ex.com",
        PJE_CPF="1",
        PJE_SENHA="2",
        CACHE_BACKEND="disk",
        CACHE_DIR=str(tmp_path / "cache"),
    )

@pytest.mark.asyncio
@respx.mock
async def test_tool_consultar_processo_via_mcp(settings: Settings):
    route = respx.get(f"https://ex.com/api/v1/processo/{CNJ_DIGITOS}").mock(
        return_value=httpx.Response(200, json={"dadosBasicos": {"numero": CNJ_DIGITOS}})
    )
    app = await build_app(settings)

    async with create_connected_server_and_client_session(app._mcp_server) as session:
        tools = await session.list_tools()
        assert {t.name for t in tools.tools} == FERRAMENTAS

        result = await session.call_tool("consultar_processo_por_cnj", {"params": {"cnj": CNJ}})

    assert route.called
    assert result.isError is False
    assert result.structuredContent["sucesso"] is True
    assert result.structuredContent["processo"] == {"dadosBasicos": {"numero": CNJ_DIGITOS}}

@pytest.mark.asyncio
async def test_tool_cnj_invalido_nao_chama_api(settings: Settings):
    app = await build_app(settings)

    async with create_connected_server_and_client_session(app._mcp_server) as session:
        result = await session.call_tool("consultar_capa_por_cnj", {"params": {"cnj": "123"}})

    assert result.structuredContent == {"sucesso": False, "processo": None, "mensagem": "CNJ inválido"}

def test_servidor_stdio_responde_initialize(tmp_path):
    # mesmo caminho do Claude Desktop: processo novo e JSON-RPC puro no stdout
    env = {
        **os.environ,
        "PJE_BASE_URL": "https://ex.com",
        "CACHE_BACKEND": "disk",
        "CACHE_DIR": str(tmp_path / "cache"),
    }
    initialize = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "initialize",
        "params": {
            "protocolVersion": "2025-06-18",
            "capabilities": {},
            "clientInfo": {"name": "teste", "version": "1"},
        },
    }
    proc = subprocess.run(
        [sys.executable, "-m", "mcp_pje.server"],
        input=json.dumps(initialize) + "\n",
        capture_output=True,
        text=True,
        env=env,
        cwd=tmp_path,
        timeout=30,
    )

    primeira_linha = proc.stdout.splitlines()[0]
    resposta = json.loads(primeira_linha)
    assert resposta["id"] == 1
    assert resposta["result"]["serverInfo"]["name"] == "mcp-pje"
    assert "server.start" in proc.stderr
