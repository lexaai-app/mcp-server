from __future__ import annotations

import json
from typing import Any, Mapping
import httpx
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type

from mcp_pje.config import Settings
from mcp_pje.security.auth import build_auth_headers
from mcp_pje.utils.logging import get_logger
from mcp_pje.pje.exceptions import PJeAuthError, PJeNotFound, PJeClientError

log = get_logger(__name__)

class PJeClient:
    """
    Rotas conforme guia:
      - GET /api/v1/processo/{num_processo}
      - GET /api/v1/processo/{num_processo}/capa
      - GET /api/v1/processo/{num_processo}/peticao-inicial
      - GET /api/v1/processo/{num_processo}/documentos/ids
      - GET /api/v1/processo/{num_processo}/documento/{id_doc}
      - (opcional) GET /api/v1/processos?...
    """
    def __init__(self, settings: Settings):
        self.settings = settings
        self.base = str(settings.PJE_BASE_URL).rstrip("/")
        self._client = httpx.AsyncClient(timeout=settings.HTTP_TIMEOUT)

    async def aclose(self) -> None:
        await self._client.aclose()

    def _headers(self) -> dict[str, str]:
        return build_auth_headers(self.settings)

    @retry(
        reraise=True,
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=0.5, min=0.5, max=8),
        retry=retry_if_exception_type(httpx.HTTPError),
    )
    async def _get_json(self, path: str, params: Mapping[str, Any] | None = None) -> Any:
        url = f"{self.base}{path}"
        resp = await self._client.get(url, headers=self._headers(), params=params)
        if resp.status_code == 401:
            raise PJeAuthError("Credenciais inválidas ou ausentes")
        if resp.status_code == 404:
            raise PJeNotFound("Recurso não encontrado")
        try:
            resp.raise_for_status()
            return resp.json()
        except httpx.HTTPStatusError as e:
            raise PJeClientError(f"Erro HTTP {resp.status_code} em {url}") from e
        except json.JSONDecodeError as e:
            raise PJeClientError("Resposta não é JSON válido") from e

    async def _get_bytes(self, path: str) -> tuple[bytes, str | None, str | None]:
        url = f"{self.base}{path}"
        resp = await self._client.get(url, headers=self._headers())
        if resp.status_code == 401:
            raise PJeAuthError("Credenciais inválidas ou ausentes")
        if resp.status_code == 404:
            raise PJeNotFound("Recurso não encontrado")
        resp.raise_for_status()
        return resp.content, resp.headers.get("Content-Disposition"), resp.headers.get("Content-Type")

    async def consultar_processo(self, cnj: str) -> Any:
        return await self._get_json(f"/api/v1/processo/{cnj}")

    async def consultar_capa(self, cnj: str) -> Any:
        return await self._get_json(f"/api/v1/processo/{cnj}/capa")

    async def consultar_peticao_inicial(self, cnj: str) -> Any:
        return await self._get_json(f"/api/v1/processo/{cnj}/peticao-inicial")

    async def lista_ids_documentos(self, cnj: str) -> Any:
        return await self._get_json(f"/api/v1/processo/{cnj}/documentos/ids")

    async def baixar_documento(self, cnj: str, id_doc: str) -> tuple[bytes, str | None, str | None]:
        return await self._get_bytes(f"/api/v1/processo/{cnj}/documento/{id_doc}")

    async def buscar_processos(self, **filtros: Any) -> Any:
        return await self._get_json("/api/v1/processos", params=filtros)
