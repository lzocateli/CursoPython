"""Configuração centralizada — carregada de env vars e Azure Key Vault."""

from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Settings da aplicação. Valores carregados de .env + Key Vault (no startup)."""

    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )

    # ── App ──
    app_name: str = "Order API"
    app_version: str = "0.1.0"
    environment: str = "development"
    debug: bool = False

    # ── SQL Server ──
    sqlserver_url: str = Field(
        default="mssql+aioodbc://order_api_user:OrderApi!Str0ng@localhost:1433/ORDER_DB?driver=FreeTDS&TDS_Version=8.0",
        description="Connection string async para SQL Server",
    )

    # ── Oracle ──
    oracle_url: str = Field(
        default="oracle+oracledb_async://order_api:OrderApiStr0ng@localhost:1521/?service_name=XEPDB1",
        description="Connection string async para Oracle",
    )

    # ── Database pool ──
    db_pool_size: int = 5
    db_max_overflow: int = 10
    db_pool_recycle: int = 3600
    db_echo: bool = False

    # ── Redis ──
    redis_host: str = "localhost"
    redis_port: int = 6379
    redis_password: str = "redis123"
    redis_db: int = 0

    # ── Auth (JWT) ──
    jwt_secret_key: str = "CHANGE-ME-IN-KEYVAULT"
    jwt_algorithm: str = "HS256"
    jwt_access_token_expire_minutes: int = 30
    jwt_refresh_token_expire_minutes: int = 10080  # 7 dias

    # ── Azure ──
    azure_keyvault_url: str = ""
    appinsights_connection_string: str = ""


@lru_cache
def get_settings() -> Settings:
    """Singleton cacheado das settings."""
    return Settings()
