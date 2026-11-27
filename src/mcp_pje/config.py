from __future__ import annotations
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field, AnyUrl

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", case_sensitive=False)

    PJE_CPF: str = Field(default="")
    PJE_SENHA: str = Field(default="")
    PJE_BASE_URL: AnyUrl | str = Field(default="https://exemplo.api.mni")
    HTTP_TIMEOUT: int = Field(default=30, ge=5, le=120)

    # cache
    CACHE_BACKEND: str = Field(default="redis")  # redis|disk
    REDIS_URL: str = Field(default="redis://localhost:6379/0")
    CACHE_DIR: str = Field(default="~/.cache/mcp-pje")  # usado com CACHE_BACKEND=disk
    CACHE_TTL_SECONDS: int = Field(default=600)

    # logs
    LOG_LEVEL: str = Field(default="INFO")
