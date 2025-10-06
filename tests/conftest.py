import asyncio
import pytest
from src.mcp_pje.config import Settings
from src.mcp_pje.pje.client import PJeClient
@pytest.fixture
def settings() -> Settings:
    return Settings(
        PJE_CPF="00000000000",
        PJE_SENHA="senha",
        PJE_BASE_URL="https://example.com",
        CACHE_BACKEND="disk",
    )

@pytest.fixture
async def client(settings: Settings):
    c = PJeClient(settings)
    try:
        yield c
    finally:
        await c.aclose()
