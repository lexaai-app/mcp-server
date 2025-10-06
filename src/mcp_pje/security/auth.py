from __future__ import annotations
from mcp_pje.config import Settings

HEADER_CPF = "X-MNI-CPF"
HEADER_SENHA = "X-MNI-SENHA"

def build_auth_headers(settings: Settings) -> dict[str, str]:
    return {
        HEADER_CPF: settings.PJE_CPF.strip(),
        HEADER_SENHA: settings.PJE_SENHA,
        "Accept": "application/json",
    }
