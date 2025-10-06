from __future__ import annotations
from typing import Any
from pydantic import BaseModel, Field
from mcp.server.fastmcp import FastMCP
from mcp_pje.pje.client import PJeClient
from mcp_pje.pje.cache import AsyncCache
from mcp_pje.utils.cnj import normalize_cnj, is_valid_cnj

class ConsultaProcessoInput(BaseModel):
    cnj: str = Field(..., description="Número CNJ")

class ConsultaProcessoOutput(BaseModel):
    sucesso: bool
    processo: dict | None = None
    mensagem: str | None = None

def register_tools(app: FastMCP, state) -> None:
    client: PJeClient = state.client
    cache: AsyncCache = state.cache

    @app.tool(
        name="consultar_processo_por_cnj",
        description="Consulta completa do processo pelo CNJ",
        input_schema=ConsultaProcessoInput,
        output_schema=ConsultaProcessoOutput,
    )
    async def consultar_processo_por_cnj(params: ConsultaProcessoInput) -> ConsultaProcessoOutput:
        if not is_valid_cnj(params.cnj):
            return ConsultaProcessoOutput(sucesso=False, mensagem="CNJ inválido")
        cnj = normalize_cnj(params.cnj)
        data = await cache.cached(f"proc:{cnj}", lambda: client.consultar_processo(cnj))
        return ConsultaProcessoOutput(sucesso=True, processo=data)

    @app.tool(
        name="consultar_capa_por_cnj",
        description="Consulta apenas a capa/metadados principais do processo",
        input_schema=ConsultaProcessoInput,
        output_schema=ConsultaProcessoOutput,
    )
    async def consultar_capa_por_cnj(params: ConsultaProcessoInput) -> ConsultaProcessoOutput:
        if not is_valid_cnj(params.cnj):
            return ConsultaProcessoOutput(sucesso=False, mensagem="CNJ inválido")
        cnj = normalize_cnj(params.cnj)
        data = await cache.cached(f"capa:{cnj}", lambda: client.consultar_capa(cnj))
        return ConsultaProcessoOutput(sucesso=True, processo=data)

    @app.tool(
        name="consultar_peticao_inicial_por_cnj",
        description="Retorna a petição inicial e anexos (quando exposto pela API)",
        input_schema=ConsultaProcessoInput,
        output_schema=ConsultaProcessoOutput,
    )
    async def consultar_peticao_inicial_por_cnj(params: ConsultaProcessoInput) -> ConsultaProcessoOutput:
        if not is_valid_cnj(params.cnj):
            return ConsultaProcessoOutput(sucesso=False, mensagem="CNJ inválido")
        cnj = normalize_cnj(params.cnj)
        data = await cache.cached(f"peticao:{cnj}", lambda: client.consultar_peticao_inicial(cnj))
        return ConsultaProcessoOutput(sucesso=True, processo=data)
