from __future__ import annotations
import os
import sys
import structlog

SENSITIVE_KEYS = {"X-MNI-CPF", "X-MNI-SENHA", "senha", "cpf"}

def mask_value(value: str) -> str:
    if not value:
        return value
    return value[:2] + "***" + value[-2:]

def redactor(_, __, event_dict):
    for k in list(event_dict.keys()):
        if k in SENSITIVE_KEYS:
            v = str(event_dict.get(k, ""))
            event_dict[k] = mask_value(v)
    return event_dict

def get_logger(name: str):
    structlog.configure(
        processors=[
            redactor,
            structlog.processors.add_log_level,
            structlog.processors.TimeStamper(fmt="iso"),
            structlog.processors.dict_tracebacks,
            structlog.processors.JSONRenderer(),
        ],
        wrapper_class=structlog.make_filtering_bound_logger(
            getattr(__import__("logging"), os.getenv("LOG_LEVEL", "INFO").upper(), 20)
        ),
        # no transporte stdio, o stdout é o canal JSON-RPC do MCP: log só no stderr
        logger_factory=structlog.PrintLoggerFactory(file=sys.stderr),
    )
    return structlog.get_logger(name)
