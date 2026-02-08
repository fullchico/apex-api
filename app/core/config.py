"""
Configurações da aplicação usando Pydantic Settings.
Carrega variáveis de ambiente do arquivo .env
"""

import logging
from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict

logger = logging.getLogger(__name__)


class Settings(BaseSettings):
    """Configurações da aplicação carregadas do ambiente."""

    # Configurações da API
    PROJECT_NAME: str = "Oficina OS API"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api/v1"
    DEBUG: bool = False
    HOST: str = "0.0.0.0"
    PORT: int = 8000

    # Configurações do Banco de Dados
    DB_HOST: str = "localhost"
    DB_PORT: int = 5432
    DB_NAME: str = "oficina_os"
    DB_USER: str = "postgres"
    DB_PASSWORD: str = "postgres123"
    DB_SCHEMA: str = "os_schema"

    # Pool de Conexões
    DB_POOL_MIN: int = 2
    DB_POOL_MAX: int = 10

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
    )

    @property
    def database_url(self) -> str:
        """Retorna a URL de conexão do SQLAlchemy."""
        return (
            f"postgresql://{self.DB_USER}:{self.DB_PASSWORD}"
            f"@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"
        )

    @property
    def database_url_psycopg2(self) -> dict:
        """Retorna os parâmetros de conexão para psycopg2."""
        return {
            "host": self.DB_HOST,
            "port": self.DB_PORT,
            "database": self.DB_NAME,
            "user": self.DB_USER,
            "password": self.DB_PASSWORD,
        }


@lru_cache
def get_settings() -> Settings:
    """Retorna instância cacheada das configurações."""
    logger.info("Carregando configurações do ambiente")
    return Settings()


settings = get_settings()
