from __future__ import annotations
from mcp_pje.utils.cnj import normalize_cnj

def infer_tribunal_from_cnj(cnj: str) -> dict:
    """
    Retorna hints de roteamento a partir do CNJ.
    (Implementaremos regras melhores depois; aqui devolvemos estrutura base.)
    """
    raw = normalize_cnj(cnj)
    return {
        "cnj": raw,
        "uf_hint": raw[15:17],   # aproximação: campo 'TR' no CNJ
        "orgao_hint": raw[17:],  # aproximação: 'OOOO'
    }
