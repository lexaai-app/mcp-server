from __future__ import annotations

from typing import Any
from pydantic import BaseModel, Field
from mcp.server.fastmcp import FastMCP

from mcp_pje.pje.client import PJeClient
from mcp_pje.pje.cache import AsyncCache

class BuscaAvancadaInput(BaseModel):
    texto_livre: str | None = Field(None, description="Termo livre de busca")
    nome_parte: str | None = None
    cpf_cnpj_parte: str | None = None
    classe_processual: str | None = None
    tribunal: str | None = Field(None, description="Sigla do tribunal alvo (quando aplicável)")
    grau: int | None = Field(None, ge=1, le=2)
    data_distribuicao_ini: str | None = Field(None, description="YYYY-MM-DD")
    data_distribuicao_fim: str | None = Field(None, description="YYYY-MM-DD")
    pagina: int | None = Field(1, ge=1)
    tamanho: int | None = Field(20, ge=1, le=200)

class BuscaAvancadaOutput(BaseModel):
    sucesso: bool
    resultados: list[dict] = Field(default_factory=list)
    total: int | None = None
    mensagem: str | None = None

def register_tools(app: FastMCP, state) -> None:
    client: PJeClient = state.client
    cache: AsyncCache = state.cache

    @app.tool(
        name="buscar_processos_avancado",
        description="Busca processos por filtros (parte, classe, data, tribunal, etc.)",
        input_schema=BuscaAvancadaInput,
        output_schema=BuscaAvancadaOutput,
    )
    async def buscar_processos_avancado(params: BuscaAvancadaInput) -> BuscaAvancadaOutput:
        key_parts = [
            params.texto_livre or "",
            params.nome_parte or "",
            params.cpf_cnpj_parte or "",
            params.classe_processual or "",
            params.tribunal or "",
            str(params.grau or ""),
            params.data_distribuicao_ini or "",
            params.data_distribuicao_fim or "",
            str(params.pagina or 1),
            str(params.tamanho or 20),
        ]
        key = "busca:" + "|".join(key_parts)

        async def _fetch() -> Any:
            q = {
                "q": params.texto_livre,
                "nomeParte": params.nome_parte,
                "cpfCnpjParte": params.cpf_cnpj_parte,
                "classeProcessual": params.classe_processual,
                "tribunal": params.tribunal,
                "grau": params.grau,
                "dataDistribuicaoInicio": params.data_distribuicao_ini,
                "dataDistribuicaoFim": params.data_distribuicao_fim,
                "pagina": params.pagina or 1,
                "tamanho": params.tamanho or 20,
            }
            q = {k: v for k, v in q.items() if v is not None}
            return await client.buscar_processos(**q)

        data = await cache.cached(key, _fetch)
        resultados = data.get("resultados") if isinstance(data, dict) else None
        total = data.get("total") if isinstance(data, dict) else None
        if resultados is None and isinstance(data, list):
            resultados = data
        return BuscaAvancadaOutput(sucesso=True, resultados=resultados or [], total=total)
