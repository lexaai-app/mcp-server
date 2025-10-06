from src.mcp_pje.pje.models import ConsultaProcessoEnvelope

def test_parse_envelope_exemplo():
    sample = {
        "sucesso": True,
        "mensagem": "Processo consultado com sucesso.",
        "processo": {
            "dadosBasicos": {
                "numero": "07108025520188020001",
                "classeProcessualNome": "PROCEDIMENTO COMUM CÍVEL",
                "codigoClasseProcessual": "7",
                "nivelSigilo": 0,
            },
            "documentos": [
                {"idDocumento": "1", "mimetype": "application/pdf", "nivelSigilo": 0},
                {"idDocumento": "2", "mimetype": "application/pdf", "nivelSigilo": 1},
            ],
            "polos": [],
        },
    }
    env = ConsultaProcessoEnvelope.model_validate(sample)
    assert env.sucesso is True
    assert env.processo and env.processo.dadosBasicos.numero.endswith("0001")
    assert env.processo.documentos and env.processo.documentos[0].idDocumento == "1"
