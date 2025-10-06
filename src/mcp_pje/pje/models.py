from __future__ import annotations
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any

class OrgaoJulgador(BaseModel):
    codigoOrgao: Optional[str] = None
    nomeOrgao: Optional[str] = None
    instancia: Optional[str] = None

class Assunto(BaseModel):
    codigoNacional: Optional[str] = None
    descricao: Optional[str] = None

class DadosBasicos(BaseModel):
    numero: str
    classeProcessualNome: Optional[str] = None
    codigoClasseProcessual: Optional[str] = None
    dataAjuizamento: Optional[str] = None
    nivelSigilo: Optional[int] = Field(default=0)
    orgaoJulgador: Optional[OrgaoJulgador] = None
    assuntos: Optional[List[Assunto]] = None

class Documento(BaseModel):
    idDocumento: str
    tipoDocumentoNome: Optional[str] = None
    tipoDocumentoCodigo: Optional[str] = None
    descricao: Optional[str] = None
    dataHoraInclusao: Optional[str] = None
    mimetype: Optional[str] = None
    nivelSigilo: Optional[int] = Field(default=0)
    documentosVinculados: Optional[List[Dict[str, Any]]] = None

class Parte(BaseModel):
    nome: Optional[str] = None
    tipoPessoa: Optional[str] = None
    numeroDocumentoPrincipal: Optional[str] = None

class Polo(BaseModel):
    polo: Optional[str] = None  # "poloAtivo"/"poloPassivo"
    parte: Optional[List[Parte]] = None

class Processo(BaseModel):
    dadosBasicos: DadosBasicos
    documentos: Optional[List[Documento]] = None
    polos: Optional[List[Polo]] = None
    # ... campos adicionais (movimentos, etc.) podem ser adicionados depois

class ConsultaProcessoEnvelope(BaseModel):
    sucesso: bool
    mensagem: Optional[str] = None
    processo: Optional[Processo] = None
