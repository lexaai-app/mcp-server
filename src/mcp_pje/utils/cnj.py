from __future__ import annotations
import re

_CNJ_PLAIN = re.compile(r"\D+")
# formato CNJ: NNNNNNN-DD.AAAA.J.TR.OOOO
def normalize_cnj(cnj: str) -> str:
    """Remove pontuação e retorna apenas dígitos."""
    return _CNJ_PLAIN.sub("", cnj)

def is_valid_cnj(cnj: str) -> bool:
    s = normalize_cnj(cnj)
    if len(s) != 20:
        return False
    # regra rápida: dígitos e DV no meio. Validação completa pode ser adicionada depois.
    return s.isdigit()
