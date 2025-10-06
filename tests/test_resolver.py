from src.mcp_pje.pje.tribunal_resolver import infer_tribunal_from_cnj

def test_infer_basic():
    r = infer_tribunal_from_cnj("0123456-78.2023.8.06.0001")
    assert "cnj" in r
    assert len(r["cnj"]) == 20