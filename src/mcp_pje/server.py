from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator
from contextlib import AsyncExitStack, asynccontextmanager

from mcp.server.fastmcp import FastMCP
from mcp_pje.config import Settings
from mcp_pje.utils.logging import get_logger
from mcp_pje.pje.client import PJeClient
from mcp_pje.pje.cache import AsyncCache

# tools
from mcp_pje.tools.processos import register_tools as register_processos_tools
from mcp_pje.tools.documentos import register_tools as register_documentos_tools
from mcp_pje.tools.busca_avancada import register_tools as register_busca_tools

log = get_logger(__name__)

class AppState:
    def __init__(self, settings: Settings, client: PJeClient, cache: AsyncCache):
        self.settings = settings
        self.client = client
        self.cache = cache
        self.lifespan = AsyncExitStack()

async def build_app(settings: Settings | None = None) -> FastMCP:
    settings = settings or Settings()
    log.info("server.start", base_url=str(settings.PJE_BASE_URL), cache_backend=settings.CACHE_BACKEND)

    state = AppState(settings=settings, client=PJeClient(settings), cache=AsyncCache(settings))
    await state.cache.startup()

    # FastMCP não tem on_shutdown: o encerramento fica no lifespan do servidor
    @asynccontextmanager
    async def lifespan(_: FastMCP) -> AsyncIterator[None]:
        try:
            yield
        finally:
            try:
                await state.client.aclose()
            finally:
                await state.lifespan.aclose()
            log.info("server.stop")

    app = FastMCP(name="mcp-pje", lifespan=lifespan)

    # registra tools com DI
    register_processos_tools(app, state)
    register_documentos_tools(app, state)
    register_busca_tools(app, state)

    return app

async def _run_stdio() -> None:
    app = await build_app()
    await app.run_stdio_async()

def main() -> None:
    asyncio.run(_run_stdio())

if __name__ == "__main__":
    main()
