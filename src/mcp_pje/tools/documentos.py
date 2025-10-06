from __future__ import annotations

import base64
from typing import Any
from pydantic import BaseModel, Field
from mcp.server.fastmcp import FastMCP

from mcp_pje.pje.client import PJeClient
from mcp_pje.pje.cache import AsyncCache
from mcp_pje.utils.cnj import normalize_cnj, is_valid_cnj

class ListarDocsInput(BaseModel):
    cnj: str = Field(..., description="Número CNJ do processo")

class ListarDocsOutput(BaseModel):
    sucesso: bool
    documentos: list[dict] = Field(default_factory=list)
    mensagem: str | None = None

class BaixarDocInput(BaseModel):
    cnj: str = Field(..., description="Número CNJ do processo")
    id_documento: str = Field(..., description="Identificador do documento")

class BaixarDocOutput(BaseModel):
    sucesso: bool
    id_documento: str | None = None
    filename: str | None = None
    mimetype: str | None = None
    content_base64: str | None = None
    mensagem: str | None = None

def register_tools(app: FastMCP, state) -> None:
    client: PJeClient = state.client
    cache: AsyncCache = state.cache

    @app.tool(
        name="listar_documentos",
        description="Lista os documentos (metadados/IDs) disponíveis para um processo",
        input_schema=ListarDocsInput,
        output_schema=ListarDocsOutput,
    )
    async def listar_documentos(params: ListarDocsInput) -> ListarDocsOutput:
        if not is_valid_cnj(params.cnj):
            return ListarDocsOutput(sucesso=False, mensagem="CNJ inválido")
        cnj = normalize_cnj(params.cnj)
        key = f"docs:{cnj}"

        async def _fetch() -> Any:
            return await client.lista_ids_documentos(cnj)

        data = await cache.cached(key, _fetch)
        documentos = data.get("documentos") if isinstance(data, dict) else data
        if not isinstance(documentos, list):
            documentos = [documentos] if documentos else []
        # por padrão, mostra somente nível de sigilo 0
        publicos = [d for d in documentos if (d or {}).get("nivelSigilo", 0) == 0]
        return ListarDocsOutput(sucesso=True, documentos=publicos)

    @app.tool(
        name="baixar_documento",
        description="Baixa o conteúdo binário de um documento por ID",
        input_schema=BaixarDocInput,
        output_schema=BaixarDocOutput,
    )
    async def baixar_documento(params: BaixarDocInput) -> BaixarDocOutput:
        if not is_valid_cnj(params.cnj):
            return BaixarDocOutput(sucesso=False, mensagem="CNJ inválido")
        cnj = normalize_cnj(params.cnj)
        content, filename, mimetype = await client.baixar_documento(cnj, params.id_documento)
        b64 = base64.b64encode(content).decode("ascii")
        return BaixarDocOutput(
            sucesso=True,
            id_documento=params.id_documento,
            filename=filename,
            mimetype=mimetype,
            content_base64=b64,
        )
